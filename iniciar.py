"""Levanta los tres microservicios y el frontend con un solo comando."""
import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ordenes = [[f"{s}/app.py"] for s in ("usuarios", "libros", "prestamos")]
ordenes.append(["-m", "http.server", "5000", "--bind", "127.0.0.1", "-d", "frontend"])
procesos = [subprocess.Popen([sys.executable, *o]) for o in ordenes]
print("Abra http://localhost:5000  (Ctrl+C para salir)")
try:
    for p in procesos:
        p.wait()
except KeyboardInterrupt:
    for p in procesos:
        p.terminate()
