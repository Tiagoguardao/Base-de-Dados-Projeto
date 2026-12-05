import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
from flask import render_template, Flask, abort
from pathlib import Path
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
        'columns': ('Grape',),
        'primary_key': 'Grape',
    },
    'harmonization': {
        'name': 'HARMONIZATION',
        'title': 'Harmonizações',
        'columns': ('Harmonization',),
        'primary_key': 'Harmonization',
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

QUESTIONS = (
    'Apresente o código e o nome de todos os países, '
    'ordenados alfabeticamente pelo nome do país.',
    'Quais são os vinhos tintos com ABV entre 14% e 15%, '
    'inclusive? Apresente nome e ABV, ordenados por ABV decrescente e depois '
    'por nome.',
    'Quais são os vinhos produzidos em Portugal? Apresente vinho, '
    'adega, região e ABV, ordenados por região e vinho.',
    'Quais são os vinhos feitos com Cabernet '
    'Sauvignon e recomendados para acompanhar Beef? Apresente, sem repetições, '
    'vinho e adega.',
    'Para cada país com pelo menos 20 vinhos, apresente o '
    'país, o número de vinhos (NUM_VINHOS) e o ABV médio (ABV_MEDIO).',
    'Quais são as castas utilizadas em pelo menos 20 '
    'vinhos? Apresente a casta, o número de vinhos distintos e o respetivo ABV '
    'médio.',
    'Quais são os países que não têm nenhum vinho do tipo Sparkling?',
    'Quais são as adegas cujo número de vinhos é '
    'superior à média do número de vinhos por adega?',
    'Quais são os vinhos recomendados para acompanhar '
    'simultaneamente Beef, Lamb e Poultry? Apresente o vinho e a adega.',
    'Encontre pares de vinhos diferentes, de '
    'adegas diferentes mas do mesmo país, que tenham os mesmos atributos de '
    'perfil, exatamente o mesmo conjunto de castas e exatamente o mesmo '
    'conjunto de harmonizações. Cada par deve aparecer apenas uma vez.',
)

QUERIES_FILE = Path(__file__).with_name('queries')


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
            f'O ficheiro queries deve conter {len(QUESTIONS)} queries; '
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
    cursor = db.execute(query)
    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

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
        SELECT GRAPE.Grape, COUNT(WINE_GRAPE.WineID) AS n
        FROM GRAPE LEFT JOIN WINE_GRAPE ON GRAPE.Grape = WINE_GRAPE.Grape
        GROUP BY GRAPE.Grape
        ORDER BY GRAPE.Grape
        ''').fetchall()
    return render_template('grape-list.html', grapes=grapes)


# Página de uma casta: os vinhos feitos com ela e os pratos que combinam
@APP.route('/GRAPE/<path:name>')
def get_grape(name):
    grape = db.execute(
        'SELECT Grape FROM GRAPE WHERE Grape = ?', (name,)).fetchone()
    if grape is None:
        abort(404)

    wines = db.execute(
        '''
        SELECT WINE.WineID, WINE.WineName, WINE.Type, WINE.ABV,
               REGION.RegionID, REGION.RegionName,
               WINERY.WineryID, WINERY.WineryName
        FROM WINE_GRAPE
          JOIN WINE ON WINE.WineID = WINE_GRAPE.WineID
          JOIN REGION ON REGION.RegionID = WINE.RegionID
          JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        WHERE WINE_GRAPE.Grape = ?
        ORDER BY WINE.WineName
        ''', (name,)).fetchall()

    dishes = db.execute(
        '''
        SELECT DISTINCT WINE_HARMONIZATION.Harmonization
        FROM WINE_GRAPE
          JOIN WINE_HARMONIZATION ON WINE_HARMONIZATION.WineID = WINE_GRAPE.WineID
        WHERE WINE_GRAPE.Grape = ?
        ORDER BY WINE_HARMONIZATION.Harmonization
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
        SELECT HARMONIZATION.Harmonization, COUNT(WINE_HARMONIZATION.WineID) AS n
        FROM HARMONIZATION
          LEFT JOIN WINE_HARMONIZATION
            ON HARMONIZATION.Harmonization = WINE_HARMONIZATION.Harmonization
        GROUP BY HARMONIZATION.Harmonization
        ORDER BY HARMONIZATION.Harmonization
        ''').fetchall()
    return render_template('harmonization-list.html', dishes=dishes)


# Página de um prato: os vinhos que combinam e as castas desses vinhos
@APP.route('/HARMONIZATION/<path:name>')
def get_dish(name):
    dish = db.execute(
        'SELECT Harmonization FROM HARMONIZATION WHERE Harmonization = ?',
        (name,)).fetchone()
    if dish is None:
        abort(404)

    wines = db.execute(
        '''
        SELECT WINE.WineID, WINE.WineName, WINE.Type, WINE.ABV,
               REGION.RegionID, REGION.RegionName,
               WINERY.WineryID, WINERY.WineryName
        FROM WINE_HARMONIZATION
          JOIN WINE ON WINE.WineID = WINE_HARMONIZATION.WineID
          JOIN REGION ON REGION.RegionID = WINE.RegionID
          JOIN WINERY ON WINERY.WineryID = WINE.WineryID
        WHERE WINE_HARMONIZATION.Harmonization = ?
        ORDER BY WINE.WineName
        ''', (name,)).fetchall()

    grapes = db.execute(
        '''
        SELECT DISTINCT WINE_GRAPE.Grape
        FROM WINE_HARMONIZATION
          JOIN WINE_GRAPE ON WINE_GRAPE.WineID = WINE_HARMONIZATION.WineID
        WHERE WINE_HARMONIZATION.Harmonization = ?
        ORDER BY WINE_GRAPE.Grape
        ''', (name,)).fetchall()

    return render_template('harmonization.html', dish=dish, wines=wines, grapes=grapes)
