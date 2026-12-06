"""SQLite қосылымы және деректер базасын автоматты құру."""
import os
import sqlite3

from flask import current_app, g

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def connect(path):
    conn = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, args=(), one=False):
    cur = get_db().execute(sql, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id


def create_schema(conn):
    with open(SCHEMA_PATH, encoding="utf-8") as fh:
        conn.executescript(fh.read())


def init_db(path, reset=False):
    """Базаны құрады. Файл жоқ болса немесе reset=True болса — DEMO деректермен толтырады."""
    from database.seed import seed  # циклдік импорттан сақтану

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if reset and os.path.exists(path):
        os.remove(path)
    is_new = not os.path.exists(path)
    conn = connect(path)
    try:
        create_schema(conn)
        empty = conn.execute("SELECT COUNT(*) FROM classes").fetchone()[0] == 0
        if is_new or empty:
            seed(conn)
            conn.commit()
            return True
        return False
    finally:
        conn.close()


def init_app(app):
    app.teardown_appcontext(close_db)
    created = init_db(app.config["DATABASE"])
    if created:
        app.logger.info("SQLite базасы құрылды: %s", app.config["DATABASE"])
