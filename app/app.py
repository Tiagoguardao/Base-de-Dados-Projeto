import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
from flask import render_template, Flask, abort, request
from pathlib import Path
import json
import sqlite3
import logging
import db

APP = Flask(__name__)

TABLES = {
    'country': {
        'name': 'COUNTRY',
        'title': 'Países',
        'columns': ('Code', 'Country'),
        'primary_key': 'Code',
    },
    'grape': {
        'name': 'GRAPE',
        'title': 'Castas',
        'columns': ('Grapes',),
        'primary_key': 'Grapes',
    },
    'harmonization': {
        'name': 'HARMONIZATION',
        'title': 'Pratos',
        'columns': ('Harmonizes',),
        'primary_key': 'Harmonizes',
    },
    'region': {
        'name': 'REGION',
        'title': 'Regiões',
        'columns': ('RegionID', 'Code', 'RegionName'),
        'primary_key': 'RegionID',
        'foreign_keys': {
            'Code': 'country',
        },
    },
    'wine': {
        'name': 'WINE',
        'title': 'Vinhos',
        'columns': (
            'WineID', 'RegionID', 'WineryID', 'ABV', 'Body', 'Type',
            'Elaborate', 'WineName', 'Acidity',
        ),
        'primary_key': 'WineID',
        'foreign_keys': {
            'RegionID': 'region',
            'WineryID': 'winery',
        },
    },
    'winery': {
        'name': 'WINERY',
        'title': 'Produtores',
        'columns': ('WineryID', 'Website', 'WineryName'),
        'primary_key': 'WineryID',
    },
}

# Colunas de chave nos resultados das queries e a tabela para onde ligam
QUERY_KEYS = {
    'code': 'country',
    'grapes': 'grape',
    'regionid': 'region',
    'wineid': 'wine',
    'wine1id': 'wine',
    'wine2id': 'wine',
    'wineryid': 'winery',
}

# Chaves acrescentadas aos resultados, sem alterar o ficheiro SQL do Diogo
QUERY_LINK_COLUMNS = {
    2: 'wineid',
    3: 'a.wineid, b.wineryid, c.regionid',
    4: 'a.wineid, b.wineryid',
    5: 'c.code',
    7: 'code',
    9: 'a.wineid, b.wineryid',
}

VINTAGES_PER_PAGE = 150

PROJECT_ROOT = Path(__file__).resolve().parent.parent
QUERIES_DIRECTORY = PROJECT_ROOT / 'queries'
QUERIES_FILE = QUERIES_DIRECTORY / 'queries.sql'
QUESTIONS_FILE = QUERIES_DIRECTORY / 'perguntas.json'


def load_questions():
    """Lê as perguntas apresentadas nas páginas das dez queries."""
    questions = json.loads(QUESTIONS_FILE.read_text(encoding='utf-8'))
    if not isinstance(questions, list) or len(questions) != 10:
        raise RuntimeError('O ficheiro perguntas.json deve conter dez perguntas.')
    if not all(isinstance(question, str) for question in questions):
        raise RuntimeError('Todas as perguntas devem ser texto.')
    return tuple(questions)


QUESTIONS = load_questions()


def load_queries():
    """Lê as dez queries do ficheiro criado para o projeto."""
    queries = []
    statement = ''

    for line in QUERIES_FILE.read_text(encoding='utf-8').splitlines(keepends=True):
        statement += line
        if sqlite3.complete_statement(statement):
            queries.append(statement.strip().removesuffix(';').strip())
            statement = ''

    if statement.strip():
        raise RuntimeError('A última query do ficheiro não termina com ponto e vírgula.')
    if len(queries) != len(QUESTIONS):
        raise RuntimeError(
            f'O ficheiro queries.sql deve conter {len(QUESTIONS)} queries; '
            f'foram encontradas {len(queries)}.'
        )

    return queries

# Start page
@APP.route('/')
def index():
    return render_template('index.html', tables=TABLES)


def get_url_key(table_name, key):
    """Formata uma chave para o URL da respetiva tabela."""
    if table_name == 'country':
        return str(key).lower()
    return key


def get_table_cells(record, table_name, table, link_primary_key=False):
    """Prepara os valores e os links das chaves de uma linha."""
    cells = []
    foreign_keys = table.get('foreign_keys', {})

    for column in table['columns']:
        value = record[column]
        target_table = foreign_keys.get(column)

        if link_primary_key and column == table['primary_key']:
            target_table = table_name

        cells.append({
            'value': value,
            'target_table': target_table,
            'target_key': (
                get_url_key(target_table, value)
                if target_table is not None else None
            ),
        })

    return cells


# ---------------------------------------------------------------
# Conteúdo das tabelas e detalhe por chave primária
# ---------------------------------------------------------------

@APP.route('/<table_name>')
def list_table(table_name):
    table = TABLES.get(table_name)
    if table is None:
        abort(404)

    columns = table['columns']
    primary_key = table['primary_key']
    sql = (
        f"SELECT {', '.join(columns)} "
        f"FROM {table['name']} "
        f"ORDER BY {primary_key}"
    )
    records = db.execute(sql).fetchall()
    rows = [
        get_table_cells(record, table_name, table, link_primary_key=True)
        for record in records
    ]

    return render_template(
        'table-list.html',
        table_name=table_name,
        database_table=table['name'],
        title=table['title'],
        columns=columns,
        rows=rows,
    )


@APP.route('/<table_name>/<path:primary_key>')
def get_table_row(table_name, primary_key):
    table = TABLES.get(table_name)
    if table is None:
        abort(404)

    if table_name == 'country':
        primary_key = primary_key.upper()

    columns = table['columns']
    sql = (
        f"SELECT {', '.join(columns)} "
        f"FROM {table['name']} "
        f"WHERE {table['primary_key']} = ?"
    )
    record = db.execute(sql, (primary_key,)).fetchone()
    if record is None:
        abort(404)

    return render_template(
        'table-row.html',
        table_name=table_name,
        database_table=table['name'],
        title=table['title'],
        primary_key=record[table['primary_key']],
        columns=columns,
        row=get_table_cells(record, table_name, table),
    )


# ---------------------------------------------------------------
# Dez queries do projeto
# ---------------------------------------------------------------

@APP.route('/10queries')
def list_queries():
    return render_template('query-list.html', questions=QUESTIONS)


@APP.route('/querie<int:number>')
def get_query(number):
    if number < 1 or number > len(QUESTIONS):
        abort(404)

    query = load_queries()[number - 1]
    if number in QUERY_LINK_COLUMNS:
        before, columns = query.rsplit('select ', 1)
        query = before + 'select ' + QUERY_LINK_COLUMNS[number] + ', ' + columns
    cursor = db.execute(query)
    columns = [column[0] for column in cursor.description]
    targets = [QUERY_KEYS.get(column.lower()) for column in columns]
    rows = [
        [
            {
                'value': value,
                'target_table': target,
                'target_key': (
                    get_url_key(target, value) if target is not None else None
                ),
            }
            for value, target in zip(record, targets)
        ]
        for record in cursor.fetchall()
    ]

    return render_template(
        'query.html',
        number=number,
        question=QUESTIONS[number - 1],
        query=query,
        columns=columns,
        rows=rows,
    )


# ---------------------------------------------------------------
# Castas (tabela GRAPE)
# ---------------------------------------------------------------

# Lista de todas as castas, com o número de vinhos de cada uma
@APP.route('/GRAPE')
def list_grapes():
    grapes = db.execute(
        '''
        SELECT GRAPE.Grapes AS Grape, COUNT("WINE-GRAPE".WineID) AS n
        FROM GRAPE LEFT JOIN "WINE-GRAPE" ON GRAPE.Grapes = "WINE-GRAPE".Grapes
        GROUP BY GRAPE.Grapes
        ORDER BY GRAPE.Grapes
        ''').fetchall()
    return render_template('grape-list.html', grapes=grapes)


# Página de uma casta: os vinhos feitos com ela e os pratos que combinam
@APP.route('/GRAPE/<path:name>')
def get_grape(name):
    grape = db.execute(
        'SELECT Grapes AS Grape FROM GRAPE WHERE Grapes = ?', (name,)).fetchone()
    if grape is None:
        abort(404)

    wines = db.execute(
        '''
        SELECT WINE.WineID, WINE.WineName, WINE.Type, WINE.ABV,
               REGION.RegionID, REGION.RegionName,
               WINERY.WineryID, WINERY.WineryName
        FROM "WINE-GRAPE"
          JOIN WINE ON WINE.WineID = "WINE-GRAPE".WineID
          JOIN REGION ON REGION.RegionID = WINE.RegionID
          JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        WHERE "WINE-GRAPE".Grapes = ?
        ORDER BY WINE.WineName
        ''', (name,)).fetchall()

    dishes = db.execute(
        '''
        SELECT DISTINCT "WINE-HARMONIZATION".Harmonize AS Harmonization
        FROM "WINE-GRAPE"
          JOIN "WINE-HARMONIZATION" ON "WINE-HARMONIZATION".WineID = "WINE-GRAPE".WineID
        WHERE "WINE-GRAPE".Grapes = ?
        ORDER BY "WINE-HARMONIZATION".Harmonize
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
        SELECT HARMONIZATION.Harmonizes AS Harmonization, COUNT("WINE-HARMONIZATION".WineID) AS n
        FROM HARMONIZATION
          LEFT JOIN "WINE-HARMONIZATION"
            ON HARMONIZATION.Harmonizes = "WINE-HARMONIZATION".Harmonize
        GROUP BY HARMONIZATION.Harmonizes
        ORDER BY HARMONIZATION.Harmonizes
        ''').fetchall()
    return render_template('harmonization-list.html', dishes=dishes)


# Página de um prato: os vinhos que combinam e as castas desses vinhos
@APP.route('/HARMONIZATION/<path:name>')
def get_dish(name):
    dish = db.execute(
        'SELECT Harmonizes AS Harmonization FROM HARMONIZATION WHERE Harmonizes = ?',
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
          JOIN REGION ON REGION.RegionID = WINE.RegionID
          JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        WHERE "WINE-HARMONIZATION".Harmonize = ?
        ORDER BY WINE.WineName
        ''', (name,)).fetchall()

    grapes = db.execute(
        '''
        SELECT DISTINCT "WINE-GRAPE".Grapes AS Grape
        FROM "WINE-HARMONIZATION"
          JOIN "WINE-GRAPE" ON "WINE-GRAPE".WineID = "WINE-HARMONIZATION".WineID
        WHERE "WINE-HARMONIZATION".Harmonize = ?
        ORDER BY "WINE-GRAPE".Grapes
        ''', (name,)).fetchall()

    return render_template('harmonization.html', dish=dish, wines=wines, grapes=grapes)


# ---------------------------------------------------------------
# Colheitas (tabela VINTAGE)
# ---------------------------------------------------------------

# Lista de todas as colheitas; a chave primária é (WineID, Vintages)
@APP.route('/vintage')
def list_vintages():
    try:
        page = int(request.args.get('page', '1'))
    except ValueError:
        abort(404)

    total = db.execute('SELECT COUNT(*) FROM VINTAGE').fetchone()[0]
    last_page = max(1, (total + VINTAGES_PER_PAGE - 1) // VINTAGES_PER_PAGE)
    if not 1 <= page <= last_page:
        abort(404)

    vintages = db.execute(
        '''
        SELECT WineID, Vintages
        FROM VINTAGE
        ORDER BY WineID, Vintages
        LIMIT ? OFFSET ?
        ''', (VINTAGES_PER_PAGE, (page - 1) * VINTAGES_PER_PAGE)).fetchall()
    return render_template(
        'vintage-list.html', vintages=vintages,
        page=page, last_page=last_page, total=total,
    )


# Página de uma colheita, com ligação para o vinho
@APP.route('/vintage/<int:wine_id>/<vintage>')
def get_vintage(wine_id, vintage):
    row = db.execute(
        '''
        SELECT WineID, Vintages
        FROM VINTAGE
        WHERE WineID = ? AND Vintages = ?
        ''', (wine_id, vintage)).fetchone()
    if row is None:
        abort(404)

    return render_template('vintage.html', vintage=row)
