from flask import Flask, abort, render_template, request, url_for

import db
from queries import QUERIES


APP = Flask(__name__)
APP.teardown_appcontext(db.close)
VINTAGES_PER_PAGE = 150
SQLITE_MAX_INTEGER = 2**63 - 1


@APP.route("/")
def index():
    return render_template("index.html", queries=enumerate(QUERIES, start=1))


@APP.route("/wines")
def list_wines():
    wines = db.execute("""
        SELECT WineID, WineName, Type, ABV,
               WINE.WineryID, WineryName, WINE.RegionID, RegionName
        FROM WINE
        JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        JOIN REGION ON REGION.RegionID = WINE.RegionID
        ORDER BY WineName COLLATE NOCASE, WineID
    """).fetchall()
    return render_template("wine-list.html", wines=wines)


@APP.route(f"/wines/<int(max={SQLITE_MAX_INTEGER}):wine_id>")
def get_wine(wine_id):
    wine = db.execute("""
        SELECT WINE.*, WineryName, RegionName
        FROM WINE
        LEFT JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        LEFT JOIN REGION ON REGION.RegionID = WINE.RegionID
        WHERE WineID = ?
    """, (wine_id,)).fetchone()
    if wine is None:
        abort(404)

    grapes = db.execute("""
        SELECT Grapes FROM "WINE-GRAPE" WHERE WineID = ? ORDER BY Grapes
    """, (wine_id,)).fetchall()
    dishes = db.execute("""
        SELECT Harmonize FROM "WINE-HARMONIZATION"
        WHERE WineID = ? ORDER BY Harmonize
    """, (wine_id,)).fetchall()
    vintages = db.execute("""
        SELECT Vintages FROM VINTAGE WHERE WineID = ? ORDER BY Vintages DESC
    """, (wine_id,)).fetchall()
    return render_template(
        "wine.html", wine=wine, grapes=grapes, dishes=dishes, vintages=vintages
    )


@APP.route("/wineries")
def list_wineries():
    wineries = db.execute("""
        SELECT WineryID, WineryName FROM WINERY ORDER BY WineryName COLLATE NOCASE, WineryID
    """).fetchall()
    return render_template("winery-list.html", wineries=wineries)


@APP.route(f"/wineries/<int(max={SQLITE_MAX_INTEGER}):winery_id>")
def get_winery(winery_id):
    winery = db.execute("""
        SELECT WineryID, WineryName, Website FROM WINERY WHERE WineryID = ?
    """, (winery_id,)).fetchone()
    if winery is None:
        abort(404)

    wines = db.execute("""
        SELECT WineID, WineName FROM WINE
        WHERE WineryID = ? ORDER BY WineName COLLATE NOCASE, WineID
    """, (winery_id,)).fetchall()
    return render_template("winery.html", winery=winery, wines=wines)


@APP.route("/regions")
def list_regions():
    regions = db.execute("""
        SELECT RegionID, RegionName, COUNTRY.Code, Country
        FROM REGION JOIN COUNTRY ON COUNTRY.Code = REGION.Code
        ORDER BY RegionName COLLATE NOCASE, RegionID
    """).fetchall()
    return render_template("region-list.html", regions=regions)


@APP.route(f"/regions/<int(max={SQLITE_MAX_INTEGER}):region_id>")
def get_region(region_id):
    region = db.execute("""
        SELECT RegionID, RegionName, COUNTRY.Code, Country
        FROM REGION JOIN COUNTRY ON COUNTRY.Code = REGION.Code
        WHERE RegionID = ?
    """, (region_id,)).fetchone()
    if region is None:
        abort(404)

    wines = db.execute("""
        SELECT WineID, WineName FROM WINE
        WHERE RegionID = ? ORDER BY WineName COLLATE NOCASE, WineID
    """, (region_id,)).fetchall()
    return render_template("region.html", region=region, wines=wines)


@APP.route("/countries")
def list_countries():
    countries = db.execute("""
        SELECT Code, Country FROM COUNTRY ORDER BY Country COLLATE NOCASE, Code
    """).fetchall()
    return render_template("country-list.html", countries=countries)


@APP.route("/countries/<code>")
def get_country(code):
    country = db.execute("""
        SELECT Code, Country FROM COUNTRY WHERE Code = ?
    """, (code,)).fetchone()
    if country is None:
        abort(404)

    regions = db.execute("""
        SELECT RegionID, RegionName FROM REGION
        WHERE Code = ? ORDER BY RegionName COLLATE NOCASE, RegionID
    """, (code,)).fetchall()
    return render_template("country.html", country=country, regions=regions)


@APP.route("/vintages")
def list_vintages():
    page_value = request.args.get("page", "1")
    try:
        page = int(page_value)
    except ValueError:
        abort(404)

    total = db.execute("SELECT COUNT(*) FROM VINTAGE").fetchone()[0]
    last_page = max(1, (total + VINTAGES_PER_PAGE - 1) // VINTAGES_PER_PAGE)
    if not 1 <= page <= last_page:
        abort(404)

    vintages = db.execute("""
        SELECT VINTAGE.WineID, Vintages, WineName
        FROM VINTAGE JOIN WINE USING (WineID)
        ORDER BY VINTAGE.WineID, Vintages DESC
        LIMIT ? OFFSET ?
    """, (VINTAGES_PER_PAGE, (page - 1) * VINTAGES_PER_PAGE)).fetchall()
    return render_template(
        "vintage-list.html", vintages=vintages, page=page, last_page=last_page, total=total
    )


@APP.route(f"/vintages/<int(max={SQLITE_MAX_INTEGER}):wine_id>/<year>")
def get_vintage(wine_id, year):
    vintage = db.execute("""
        SELECT VINTAGE.WineID, Vintages, WineName
        FROM VINTAGE JOIN WINE USING (WineID)
        WHERE VINTAGE.WineID = ? AND Vintages = ?
    """, (wine_id, year)).fetchone()
    if vintage is None:
        abort(404)
    return render_template("vintage.html", vintage=vintage)


@APP.route("/queries/<int:number>")
def show_query(number):
    if not 1 <= number <= len(QUERIES):
        abort(404)

    query = QUERIES[number - 1]
    result = db.execute(query.sql, query.parameters)
    headings = [column[0] for column in result.description]
    links = {
        column: (key_column, endpoint, parameter)
        for column, key_column, endpoint, parameter in query.links
    }
    rows = [
        [
            (row[column], query_link(links[column], row))
            if column in links and row[column] is not None
            else (row[column], None)
            for column in headings
        ]
        for row in result.fetchall()
    ]
    return render_template(
        "query.html", number=number, query=query, headings=headings, rows=rows
    )


def query_link(target, row):
    key_column, endpoint, parameter = target
    return url_for(endpoint, **{parameter: row[key_column]})


@APP.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


# Daniel’s grape and dish views, integrated with the shared layout and URLs.
# Castas (tabela GRAPE)

# Lista de todas as castas, com o número de vinhos de cada uma
@APP.route("/GRAPE")
@APP.route("/grapes")
def list_grapes():
    grapes = db.execute(
        '''
        SELECT GRAPE.Grapes, COUNT("WINE-GRAPE".WineID) AS n
        FROM GRAPE LEFT JOIN "WINE-GRAPE" ON GRAPE.Grapes = "WINE-GRAPE".Grapes
        GROUP BY GRAPE.Grapes
        ORDER BY GRAPE.Grapes
        ''').fetchall()
    return render_template('grape-list.html', grapes=grapes)


# Página de uma casta: os vinhos feitos com ela e os pratos que combinam
@APP.route("/GRAPE/<path:name>")
@APP.route("/grapes/<path:name>")
def get_grape(name):
    grape = db.execute(
        'SELECT Grapes FROM GRAPE WHERE Grapes = ?', (name,)).fetchone()
    if grape is None:
        abort(404)

    wines = db.execute(
        '''
        SELECT WINE.WineID, WINE.WineName, WINE.Type, WINE.ABV,
               REGION.RegionID, REGION.RegionName,
               WINERY.WineryID, WINERY.WineryName
        FROM "WINE-GRAPE"
          JOIN WINE ON WINE.WineID = "WINE-GRAPE".WineID
          LEFT JOIN REGION ON REGION.RegionID = WINE.RegionID
          LEFT JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        WHERE "WINE-GRAPE".Grapes = ?
        ORDER BY WINE.WineName, WINE.WineID
        ''', (name,)).fetchall()

    dishes = db.execute(
        '''
        SELECT DISTINCT "WINE-HARMONIZATION".Harmonize
        FROM "WINE-GRAPE"
          JOIN "WINE-HARMONIZATION" ON "WINE-HARMONIZATION".WineID = "WINE-GRAPE".WineID
        WHERE "WINE-GRAPE".Grapes = ?
        ORDER BY "WINE-HARMONIZATION".Harmonize
        ''', (name,)).fetchall()

    return render_template('grape.html', grape=grape, wines=wines, dishes=dishes)


# Pratos (tabela HARMONIZATION)

# Lista de todos os pratos, com o número de vinhos de cada um
@APP.route("/HARMONIZATION")
@APP.route("/dishes")
def list_dishes():
    dishes = db.execute(
        '''
        SELECT HARMONIZATION.Harmonizes, COUNT("WINE-HARMONIZATION".WineID) AS n
        FROM HARMONIZATION
          LEFT JOIN "WINE-HARMONIZATION"
            ON HARMONIZATION.Harmonizes = "WINE-HARMONIZATION".Harmonize
        GROUP BY HARMONIZATION.Harmonizes
        ORDER BY HARMONIZATION.Harmonizes
        ''').fetchall()
    return render_template('harmonization-list.html', dishes=dishes)


# Página de um prato: os vinhos que combinam e as castas desses vinhos
@APP.route("/HARMONIZATION/<path:name>")
@APP.route("/dishes/<path:name>")
def get_dish(name):
    dish = db.execute(
        'SELECT Harmonizes FROM HARMONIZATION WHERE Harmonizes = ?',
        (name,)).fetchone()
    if dish is None:
        abort(404)

    wines = db.execute(
        '''
        SELECT WINE.WineID, WINE.WineName, WINE.Type, WINE.ABV,
               REGION.RegionID, REGION.RegionName,
               WINERY.WineryID, WINERY.WineryName
        FROM "WINE-HARMONIZATION"
          JOIN WINE ON WINE.WineID = "WINE-HARMONIZATION".WineID
          LEFT JOIN REGION ON REGION.RegionID = WINE.RegionID
          LEFT JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        WHERE "WINE-HARMONIZATION".Harmonize = ?
        ORDER BY WINE.WineName, WINE.WineID
        ''', (name,)).fetchall()

    grapes = db.execute(
        '''
        SELECT DISTINCT "WINE-GRAPE".Grapes
        FROM "WINE-HARMONIZATION"
          JOIN "WINE-GRAPE" ON "WINE-GRAPE".WineID = "WINE-HARMONIZATION".WineID
        WHERE "WINE-HARMONIZATION".Harmonize = ?
        ORDER BY "WINE-GRAPE".Grapes
        ''', (name,)).fetchall()

    return render_template('harmonization.html', dish=dish, wines=wines, grapes=grapes)
