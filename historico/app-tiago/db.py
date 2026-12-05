"""SQLite access for the Flask request that is currently running."""

from pathlib import Path
import sqlite3

from flask import g


DB_FILE = Path(__file__).with_name("xwines.db")


def connect():
    if "db" not in g:
        g.db = sqlite3.connect(DB_FILE.as_uri() + "?mode=ro", uri=True)
        g.db.row_factory = sqlite3.Row
    return g.db


def execute(sql, parameters=()):
    return connect().execute(sql, parameters)


def close(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()
