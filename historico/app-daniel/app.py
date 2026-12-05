import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
from flask import render_template, Flask, abort
import logging
import db

APP = Flask(__name__)

# Start page
@APP.route('/')
def index():
    return render_template('index.html')


# ---------------------------------------------------------------
# Castas (tabela GRAPE)
# ---------------------------------------------------------------

# Lista de todas as castas, com o número de vinhos de cada uma
@APP.route('/GRAPE')
def list_grapes():
    grapes = db.execute(
        '''
        SELECT GRAPE.Grapes, COUNT(WINE_GRAPE.WineID) AS n
        FROM GRAPE LEFT JOIN WINE_GRAPE ON GRAPE.Grapes = WINE_GRAPE.Grapes
        GROUP BY GRAPE.Grapes
        ORDER BY GRAPE.Grapes
        ''').fetchall()
    return render_template('grape-list.html', grapes=grapes)


# Página de uma casta: os vinhos feitos com ela e os pratos que combinam
@APP.route('/GRAPE/<path:name>')
def get_grape(name):
    grape = db.execute(
        'SELECT Grapes FROM GRAPE WHERE Grapes = ?', (name,)).fetchone()
    if grape is None:
        abort(404)

    wines = db.execute(
        '''
        SELECT WINE.WineID, WINE.WineName, WINE.Type, WINE.ABV,
               REGION.RegionID, REGION.RegionName,
               WINERY.Winery, WINERY.WineryName
        FROM WINE_GRAPE
          JOIN WINE ON WINE.WineID = WINE_GRAPE.WineID
          JOIN REGION ON REGION.RegionID = WINE.RegionID
          JOIN WINERY ON WINERY.Winery = WINE.WineryID
        WHERE WINE_GRAPE.Grapes = ?
        ORDER BY WINE.WineName
        ''', (name,)).fetchall()

    dishes = db.execute(
        '''
        SELECT DISTINCT WINE_HARMONIZATION.Harmonizes
        FROM WINE_GRAPE
          JOIN WINE_HARMONIZATION ON WINE_HARMONIZATION.WineID = WINE_GRAPE.WineID
        WHERE WINE_GRAPE.Grapes = ?
        ORDER BY WINE_HARMONIZATION.Harmonizes
        ''', (name,)).fetchall()

    return render_template('grape.html', grape=grape, wines=wines, dishes=dishes)


# ---------------------------------------------------------------
# Pratos (tabela HARMONIZATION)
# ---------------------------------------------------------------

# Lista de todos os pratos, com o número de vinhos de cada um
@APP.route('/HARMONIZATION')
def list_dishes():
    dishes = db.execute(
        '''
        SELECT HARMONIZATION.Harmonizes, COUNT(WINE_HARMONIZATION.WineID) AS n
        FROM HARMONIZATION
          LEFT JOIN WINE_HARMONIZATION
            ON HARMONIZATION.Harmonizes = WINE_HARMONIZATION.Harmonizes
        GROUP BY HARMONIZATION.Harmonizes
        ORDER BY HARMONIZATION.Harmonizes
        ''').fetchall()
    return render_template('harmonization-list.html', dishes=dishes)


# Página de um prato: os vinhos que combinam e as castas desses vinhos
@APP.route('/HARMONIZATION/<path:name>')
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
               WINERY.Winery, WINERY.WineryName
        FROM WINE_HARMONIZATION
          JOIN WINE ON WINE.WineID = WINE_HARMONIZATION.WineID
          JOIN REGION ON REGION.RegionID = WINE.RegionID
          JOIN WINERY ON WINERY.Winery = WINE.WineryID
        WHERE WINE_HARMONIZATION.Harmonizes = ?
        ORDER BY WINE.WineName
        ''', (name,)).fetchall()

    grapes = db.execute(
        '''
        SELECT DISTINCT WINE_GRAPE.Grapes
        FROM WINE_HARMONIZATION
          JOIN WINE_GRAPE ON WINE_GRAPE.WineID = WINE_HARMONIZATION.WineID
        WHERE WINE_HARMONIZATION.Harmonizes = ?
        ORDER BY WINE_GRAPE.Grapes
        ''', (name,)).fetchall()

    return render_template('harmonization.html', dish=dish, wines=wines, grapes=grapes)
