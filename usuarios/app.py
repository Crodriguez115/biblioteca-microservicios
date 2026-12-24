"""Microservicio de Usuarios (puerto 5001)."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
import sqlite3
from flask import jsonify
from comun import crear_app, sql, campos

app = crear_app(__name__)
DB = os.path.join(os.path.dirname(__file__), "usuarios.db")
# Tabla propia del servicio
sql(DB, """CREATE TABLE IF NOT EXISTS usuarios(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL, correo TEXT NOT NULL UNIQUE)""")

@app.get("/usuarios")
def listar():
    """Consulta los usuarios registrados."""
    return jsonify(sql(DB, "SELECT * FROM usuarios ORDER BY id")[0])

@app.get("/usuarios/<int:uid>")
def obtener(uid):
    """Consulta un usuario; lo usa Préstamos para validar."""
    filas = sql(DB, "SELECT * FROM usuarios WHERE id=?", (uid,))[0]
    return (jsonify(filas[0]), 200) if filas else (jsonify(error="El usuario no existe"), 404)

@app.post("/usuarios")
def registrar():
    """Registra un usuario con correo único."""
    d = campos("nombre", "correo")
    if not d:
        return jsonify(error="Nombre y correo son obligatorios"), 400
    try:
        nuevo = sql(DB, "INSERT INTO usuarios(nombre, correo) VALUES(?,?)", d)[1]
    except sqlite3.IntegrityError:
        return jsonify(error="El correo ya está registrado"), 409
    return jsonify(id=nuevo), 201

if __name__ == "__main__":
    app.run(port=5001)
