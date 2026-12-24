"""Microservicio de Libros (puerto 5002)."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from flask import jsonify, request
from comun import crear_app, sql, campos

app = crear_app(__name__)
DB = os.path.join(os.path.dirname(__file__), "libros.db")
# Tabla propia del servicio
sql(DB, """CREATE TABLE IF NOT EXISTS libros(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL, autor TEXT NOT NULL,
    disponible INTEGER NOT NULL DEFAULT 1)""")

@app.get("/libros")
def listar():
    """Lista los libros; con ?disponibles=1 solo los disponibles."""
    filtro = "WHERE disponible=1" if request.args.get("disponibles") == "1" else ""
    return jsonify(sql(DB, f"SELECT * FROM libros {filtro} ORDER BY id")[0])

@app.get("/libros/<int:lid>")
def obtener(lid):
    """Consulta un libro por id."""
    filas = sql(DB, "SELECT * FROM libros WHERE id=?", (lid,))[0]
    return (jsonify(filas[0]), 200) if filas else (jsonify(error="El libro no existe"), 404)

@app.post("/libros")
def registrar():
    """Registra un libro nuevo (disponible por defecto)."""
    d = campos("titulo", "autor")
    if not d:
        return jsonify(error="Título y autor son obligatorios"), 400
    return jsonify(id=sql(DB, "INSERT INTO libros(titulo, autor) VALUES(?,?)", d)[1]), 201

@app.put("/libros/<int:lid>/reservar")
def reservar(lid):
    """Marca el libro como prestado en una sola operación (evita préstamos dobles)."""
    ok = sql(DB, "UPDATE libros SET disponible=0 WHERE id=? AND disponible=1", (lid,))[2]
    return (jsonify(ok=True), 200) if ok else (jsonify(error="El libro no está disponible"), 409)

@app.put("/libros/<int:lid>/liberar")
def liberar(lid):
    """Revierte la reserva si el préstamo no se pudo guardar."""
    sql(DB, "UPDATE libros SET disponible=1 WHERE id=?", (lid,))
    return jsonify(ok=True)

if __name__ == "__main__":
    app.run(port=5002)
