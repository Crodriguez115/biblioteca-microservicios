"""Utilidades compartidas: conexión a SQLite, CORS y manejo de datos."""
import sqlite3
from contextlib import closing
from flask import Flask, request

def crear_app(nombre):
    """Crea una app Flask que permite peticiones desde el frontend (CORS)."""
    app = Flask(nombre)

    @app.after_request
    def cors(resp):
        resp.headers["Access-Control-Allow-Origin"] = "http://localhost:5000"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
        return resp
    return app

def sql(db, consulta, params=()):
    """Ejecuta una consulta; devuelve (filas, último id, filas afectadas)."""
    with closing(sqlite3.connect(db)) as con, con:
        con.row_factory = sqlite3.Row
        cur = con.execute(consulta, params)
        return [dict(f) for f in cur.fetchall()], cur.lastrowid, cur.rowcount

def campos(*nombres):
    """Lee campos de texto del JSON; devuelve None si falta alguno."""
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        return None
    v = [str(d.get(n) or "").strip() for n in nombres]
    return v if all(v) else None
