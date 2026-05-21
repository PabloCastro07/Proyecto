"""
auth.py  –  Autenticación simple con JSON (users.json)
Estructura esperada:
{
  "users": [
    {"user":"admin1","password":"adm","role":"admin","session":false}
  ]
}
"""
import os
import json
import sys


def _get_persistencia() -> str:
    """
    Devuelve la ruta a la carpeta persistencia/ correctamente
    tanto en desarrollo (correr desde VS Code) como empaquetado (.exe).

    - En .exe:        junto al ejecutable (sys.executable)
    - En desarrollo:  dos niveles arriba de este archivo (raíz del proyecto)
    """
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "persistencia")


_PERSISTENCIA = _get_persistencia()
USERS_FILE    = os.path.join(_PERSISTENCIA, "users.json")


# ── Persistencia ─────────────────────────────────────────────────────────────

def _ensure_users_file():
    """Crea la carpeta persistencia/ y users.json si no existen."""
    os.makedirs(_PERSISTENCIA, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump({"users": []}, f, indent=2)


def _load():
    _ensure_users_file()
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "users" not in data:
            return {"users": []}
        return data
    except Exception:
        return {"users": []}


def _save(data):
    os.makedirs(_PERSISTENCIA, exist_ok=True)
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Validaciones ─────────────────────────────────────────────────────────────

def _valid_role(role):
    return role in ("admin", "supervisor", "viewer")


# ── API ───────────────────────────────────────────────────────────────────────

def findUser(user):
    data = _load()
    for usuario in data["users"]:
        if usuario.get("user") == user:
            return usuario
    return None


def registerUser(user, password, role):
    if not user or not password or not _valid_role(role):
        return "invalid data"
    data = _load()
    for usuario in data["users"]:
        if usuario.get("user") == user:
            return "user exists"
    data["users"].append({
        "user": user,
        "password": password,
        "role": role,
        "session": False
    })
    _save(data)
    return "ok"


def openCloseSession(user, password, flag):
    if not user or not password:
        return "invalid data"
    data = _load()
    for usuario in data["users"]:
        if usuario.get("user") == user:
            if usuario.get("password") != password:
                return "wrong credentials"
            usuario["session"] = flag
            _save(data)
            return "ok"
    return "wrong credentials"


def hasRole(user, allowed_roles):
    usuario = findUser(user)
    if usuario is None:
        return False
    return usuario.get("role") in allowed_roles
