"""
run.py  -  Punto de entrada unificado para desarrollo Y para .exe empaquetado.

- En desarrollo (python run.py): lanza server.py y main.py como subprocesos
  separados, igual que antes.
- En .exe (frozen): corre el servidor en un hilo dentro del mismo proceso
  y luego abre la ventana Tkinter. Sin subprocesos, sin bucle infinito.
"""

import os
import sys
import signal
import time
import urllib.request
import urllib.error


# ── Rutas ────────────────────────────────────────────────────────────────────

def resource_path(relative: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)


def data_path(relative: str) -> str:
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative)


BASE_DIR    = resource_path(".")
SERVER_FILE = resource_path(os.path.join("backend", "server.py"))
CLIENT_FILE = resource_path("main.py")
SERVER_URL  = "http://localhost:8080/health"
HEALTH_RETRIES  = 20
HEALTH_INTERVAL = 0.5


# ── Siembra de datos iniciales ────────────────────────────────────────────────

def seed_data():
    import json
    persist_dir = data_path("persistencia")
    os.makedirs(persist_dir, exist_ok=True)

    users_file = os.path.join(persist_dir, "users.json")
    if not os.path.exists(users_file):
        with open(users_file, "w", encoding="utf-8") as f:
            json.dump({"users": [
                {"user": "Administrador Uno", "password": "admin", "role": "admin",      "session": False},
                {"user": "Supervisor Uno",    "password": "super", "role": "supervisor", "session": False},
                {"user": "Viewer Uno",        "password": "view",  "role": "viewer",     "session": False},
            ]}, f, indent=2, ensure_ascii=False)
        print("[run.py] users.json creado con usuarios de ejemplo.")
    else:
        try:
            with open(users_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not data.get("users"):
                data["users"] = [
                    {"user": "Administrador Uno", "password": "admin", "role": "admin",      "session": False},
                    {"user": "Supervisor Uno",    "password": "super", "role": "supervisor", "session": False},
                    {"user": "Viewer Uno",        "password": "view",  "role": "viewer",     "session": False},
                ]
                with open(users_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    db_file = os.path.join(persist_dir, "db.json")
    if not os.path.exists(db_file):
        with open(db_file, "w", encoding="utf-8") as f:
            json.dump({"contracts": [{
                "number": "C-1001", "contractor": "Ana Torres",
                "object": "Mantenimiento de equipos",
                "start": "01/02/2026", "end": "01/05/2026",
                "value": 3500000.0, "supervisor": "Carlos Mejía",
                "status": "ACTIVO", "email": "ana.torres@example.com",
                "trackings": [{"id": 1, "date": "15/02/2026",
                               "desc": "Revisión inicial",
                               "progress": 10, "obs": "Sin novedades"}]
            }]}, f, indent=2, ensure_ascii=False)
        print("[run.py] db.json creado con contrato de ejemplo.")
    else:
        try:
            with open(db_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not data.get("contracts"):
                data["contracts"] = [{"number": "C-1001", "contractor": "Ana Torres",
                    "object": "Mantenimiento de equipos",
                    "start": "01/02/2026", "end": "01/05/2026",
                    "value": 3500000.0, "supervisor": "Carlos Mejía",
                    "status": "ACTIVO", "email": "ana.torres@example.com",
                    "trackings": [{"id": 1, "date": "15/02/2026",
                                   "desc": "Revisión inicial",
                                   "progress": 10, "obs": "Sin novedades"}]}]
                with open(db_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass


def wait_for_server() -> bool:
    print("[run.py] Esperando al servidor", end="", flush=True)
    for _ in range(HEALTH_RETRIES):
        try:
            with urllib.request.urlopen(SERVER_URL, timeout=2) as resp:
                if resp.status == 200:
                    print(" ✓")
                    return True
        except (urllib.error.URLError, OSError):
            pass
        print(".", end="", flush=True)
        time.sleep(HEALTH_INTERVAL)
    print(" ✗")
    return False


# ── Modo .exe: servidor en hilo, GUI en hilo principal ────────────────────────

def run_frozen():
    """
    Dentro del .exe no podemos lanzar subprocesos que apunten al mismo .exe.
    Solución: correr el servidor HTTP en un hilo de fondo y la GUI en el
    hilo principal, todo dentro del mismo proceso.
    """
    import threading

    # Agregar backend/ al path para poder importar server, auth, supervision
    backend_dir = resource_path("backend")
    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)
    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)

    # Arrancar el servidor HTTP en un hilo daemon
    def start_server():
        from http.server import HTTPServer
        import server as srv
        httpd = HTTPServer((srv.HOST, srv.PORT), srv.SupervisionHandler)
        print(f"[server] Corriendo en http://{srv.HOST}:{srv.PORT}")
        httpd.serve_forever()

    t = threading.Thread(target=start_server, daemon=True)
    t.start()

    if not wait_for_server():
        print("[run.py] El servidor no respondió. Cerrando.")
        sys.exit(1)

    # Arrancar la GUI en el hilo principal
    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)

    import main as app_main
    app = app_main.App()
    app.mainloop()


# ── Modo desarrollo: subprocesos separados (igual que antes) ──────────────────

def run_dev():
    import subprocess

    PYTHON = sys.executable

    def terminate(proc, name):
        if proc and proc.poll() is None:
            print(f"[run.py] Deteniendo {name}…")
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()

    server_proc = None
    client_proc = None

    def handle_signal(sig, frame):
        print("\n[run.py] Cerrando…")
        terminate(client_proc, "cliente")
        terminate(server_proc, "servidor")
        sys.exit(0)

    signal.signal(signal.SIGINT,  handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    try:
        print(f"[run.py] Iniciando servidor: {SERVER_FILE}")
        server_proc = subprocess.Popen(
            [PYTHON, SERVER_FILE],
            cwd=BASE_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True, bufsize=1,
        )

        import threading
        def _pipe_logs():
            for line in server_proc.stdout:
                print(f"[server] {line}", end="")
        threading.Thread(target=_pipe_logs, daemon=True).start()

        if not wait_for_server():
            print("[run.py] El servidor no respondió. Abortando.")
            terminate(server_proc, "servidor")
            sys.exit(1)

        print(f"[run.py] Iniciando cliente: {CLIENT_FILE}")
        client_proc = subprocess.Popen([PYTHON, CLIENT_FILE], cwd=BASE_DIR)
        client_proc.wait()
        print("[run.py] Cliente cerrado.")

    finally:
        terminate(server_proc, "servidor")
        print("[run.py] Aplicación finalizada.")


# ── Punto de entrada ──────────────────────────────────────────────────────────

def main():
    seed_data()
    if getattr(sys, "frozen", False):
        run_frozen()   # dentro del .exe
    else:
        run_dev()      # en desarrollo con python run.py


if __name__ == "__main__":
    main()
