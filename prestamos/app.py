"""Microservicio de Préstamos (puerto 5003)."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
import json
from datetime import datetime
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from flask import jsonify, request
from comun import crear_app, sql

app = crear_app(__name__)
DB = os.path.join(os.path.dirname(__file__), "prestamos.db")
USUARIOS, LIBROS = "http://127.0.0.1:5001", "http://127.0.0.1:5002"
# Tabla propia: solo guarda los ids de usuario y libro
sql(DB, """CREATE TABLE IF NOT EXISTS prestamos(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL, libro_id INTEGER NOT NULL, fecha TEXT NOT NULL)""")

def llamar(url, metodo="GET"):
    """Llama por HTTP a otro microservicio y devuelve (código, datos)."""
    try:
        with urlopen(Request(url, method=metodo), timeout=5) as r:
            return r.status, json.load(r)
    except HTTPError as e:
        return e.code, json.load(e)
    except (URLError, TimeoutError):
        return 503, {"error": "Un servicio necesario no está disponible"}

@app.get("/prestamos")
def historial():
    """Consulta el historial de préstamos."""
    return jsonify(sql(DB, "SELECT * FROM prestamos ORDER BY id DESC")[0])

@app.post("/prestamos")
def registrar():
    """Valida usuario y libro antes de registrar el préstamo."""
    d = request.get_json(silent=True)
    try:
        uid, lid = int(d["usuario_id"]), int(d["libro_id"])
    except (TypeError, KeyError, ValueError):
        return jsonify(error="Seleccione un usuario y un libro"), 400
    # 1. El usuario debe existir
    codigo, datos = llamar(f"{USUARIOS}/usuarios/{uid}")
    if codigo != 200:
        return jsonify(datos), codigo
    # 2. El libro debe existir
    codigo, datos = llamar(f"{LIBROS}/libros/{lid}")
    if codigo != 200:
        return jsonify(datos), codigo
    # 3. El libro debe estar disponible: se reserva
    codigo, datos = llamar(f"{LIBROS}/libros/{lid}/reservar", "PUT")
    if codigo != 200:
        return jsonify(datos), codigo
    # 4. Se guarda el préstamo; si falla, se libera el libro
    try:
        nuevo = sql(DB, "INSERT INTO prestamos(usuario_id, libro_id, fecha) VALUES(?,?,?)",
                    (uid, lid, datetime.now().strftime("%Y-%m-%d %H:%M")))[1]
    except Exception:
        llamar(f"{LIBROS}/libros/{lid}/liberar", "PUT")
        raise
    return jsonify(id=nuevo), 201

if __name__ == "__main__":
    app.run(port=5003)
