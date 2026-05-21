"""
test_auth.py  –  Pruebas unitarias para auth.py
Ejecutar:  python -m pytest test_auth.py -v
"""

import os
import json
import tempfile
import shutil
import pytest

# ── Fixture: redirige USERS_FILE a un directorio temporal ──────────────────

@pytest.fixture(autouse=True)
def tmp_persistencia(monkeypatch, tmp_path):
    """Redirige auth.USERS_FILE a un directorio temporal para cada test."""
    import auth
    fake_file = str(tmp_path / "users.json")
    monkeypatch.setattr(auth, "USERS_FILE", fake_file)
    monkeypatch.setattr(auth, "_PERSISTENCIA", str(tmp_path))
    yield tmp_path


# ════════════════════════════════════════════════════════════════════════════
#  _valid_role
# ════════════════════════════════════════════════════════════════════════════

class TestValidRole:
    def test_admin_es_valido(self):
        import auth
        assert auth._valid_role("admin") is True

    def test_supervisor_es_valido(self):
        import auth
        assert auth._valid_role("supervisor") is True

    def test_viewer_es_valido(self):
        import auth
        assert auth._valid_role("viewer") is True

    def test_rol_desconocido_es_invalido(self):
        import auth
        assert auth._valid_role("superadmin") is False

    def test_cadena_vacia_es_invalida(self):
        import auth
        assert auth._valid_role("") is False

    def test_mayusculas_son_invalidas(self):
        import auth
        assert auth._valid_role("Admin") is False


# ════════════════════════════════════════════════════════════════════════════
#  _load  y  _ensure_users_file
# ════════════════════════════════════════════════════════════════════════════

class TestLoad:
    def test_crea_archivo_si_no_existe(self, tmp_path):
        import auth
        data = auth._load()
        assert os.path.exists(auth.USERS_FILE)
        assert data == {"users": []}

    def test_carga_datos_existentes(self, tmp_path):
        import auth
        payload = {"users": [{"user": "x", "password": "y", "role": "viewer", "session": False}]}
        with open(auth.USERS_FILE, "w") as f:
            json.dump(payload, f)
        data = auth._load()
        assert len(data["users"]) == 1

    def test_retorna_vacio_si_json_corrupto(self, tmp_path):
        import auth
        with open(auth.USERS_FILE, "w") as f:
            f.write("NO ES JSON {{{{")
        data = auth._load()
        assert data == {"users": []}

    def test_retorna_vacio_si_estructura_invalida(self, tmp_path):
        import auth
        with open(auth.USERS_FILE, "w") as f:
            json.dump({"otra_clave": []}, f)
        data = auth._load()
        assert data == {"users": []}


# ════════════════════════════════════════════════════════════════════════════
#  registerUser
# ════════════════════════════════════════════════════════════════════════════

class TestRegisterUser:
    def test_registro_exitoso(self):
        import auth
        resultado = auth.registerUser("juan", "1234", "viewer")
        assert resultado == "ok"

    def test_usuario_guardado_en_archivo(self):
        import auth
        auth.registerUser("maria", "pass", "admin")
        data = auth._load()
        users = [u["user"] for u in data["users"]]
        assert "maria" in users

    def test_usuario_duplicado(self):
        import auth
        auth.registerUser("pedro", "abc", "supervisor")
        resultado = auth.registerUser("pedro", "xyz", "viewer")
        assert resultado == "user exists"

    def test_usuario_vacio(self):
        import auth
        assert auth.registerUser("", "pass", "viewer") == "invalid data"

    def test_password_vacio(self):
        import auth
        assert auth.registerUser("ana", "", "viewer") == "invalid data"

    def test_rol_invalido(self):
        import auth
        assert auth.registerUser("luis", "pass", "superadmin") == "invalid data"

    def test_session_comienza_en_false(self):
        import auth
        auth.registerUser("eva", "1234", "admin")
        u = auth.findUser("eva")
        assert u["session"] is False

    def test_multiples_usuarios(self):
        import auth
        auth.registerUser("u1", "p1", "admin")
        auth.registerUser("u2", "p2", "supervisor")
        auth.registerUser("u3", "p3", "viewer")
        data = auth._load()
        assert len(data["users"]) == 3


# ════════════════════════════════════════════════════════════════════════════
#  findUser
# ════════════════════════════════════════════════════════════════════════════

class TestFindUser:
    def test_encuentra_usuario_existente(self):
        import auth
        auth.registerUser("carlos", "clave", "viewer")
        u = auth.findUser("carlos")
        assert u is not None
        assert u["user"] == "carlos"

    def test_retorna_none_si_no_existe(self):
        import auth
        assert auth.findUser("fantasma") is None

    def test_busqueda_es_case_sensitive(self):
        import auth
        auth.registerUser("Rosa", "1234", "viewer")
        assert auth.findUser("rosa") is None
        assert auth.findUser("Rosa") is not None


# ════════════════════════════════════════════════════════════════════════════
#  openCloseSession
# ════════════════════════════════════════════════════════════════════════════

class TestOpenCloseSession:
    def setup_method(self):
        """Registra un usuario base antes de cada test de esta clase."""
        import auth
        auth.registerUser("test_user", "test_pass", "admin")

    def test_abrir_sesion_exitoso(self):
        import auth
        resultado = auth.openCloseSession("test_user", "test_pass", True)
        assert resultado == "ok"

    def test_sesion_queda_en_true(self):
        import auth
        auth.openCloseSession("test_user", "test_pass", True)
        u = auth.findUser("test_user")
        assert u["session"] is True

    def test_cerrar_sesion_exitoso(self):
        import auth
        auth.openCloseSession("test_user", "test_pass", True)
        resultado = auth.openCloseSession("test_user", "test_pass", False)
        assert resultado == "ok"

    def test_sesion_queda_en_false_al_cerrar(self):
        import auth
        auth.openCloseSession("test_user", "test_pass", True)
        auth.openCloseSession("test_user", "test_pass", False)
        u = auth.findUser("test_user")
        assert u["session"] is False

    def test_password_incorrecta(self):
        import auth
        resultado = auth.openCloseSession("test_user", "MAL", True)
        assert resultado == "wrong credentials"

    def test_usuario_inexistente(self):
        import auth
        resultado = auth.openCloseSession("nadie", "pass", True)
        assert resultado == "wrong credentials"

    def test_user_vacio(self):
        import auth
        assert auth.openCloseSession("", "pass", True) == "invalid data"

    def test_password_vacio(self):
        import auth
        assert auth.openCloseSession("test_user", "", True) == "invalid data"


# ════════════════════════════════════════════════════════════════════════════
#  hasRole
# ════════════════════════════════════════════════════════════════════════════

class TestHasRole:
    def test_admin_tiene_rol_admin(self):
        import auth
        auth.registerUser("jefe", "jefe", "admin")
        assert auth.hasRole("jefe", ("admin",)) is True

    def test_supervisor_no_tiene_rol_admin(self):
        import auth
        auth.registerUser("sup", "sup", "supervisor")
        assert auth.hasRole("sup", ("admin",)) is False

    def test_viewer_tiene_rol_viewer(self):
        import auth
        auth.registerUser("vis", "vis", "viewer")
        assert auth.hasRole("vis", ("viewer",)) is True

    def test_permite_multiples_roles(self):
        import auth
        auth.registerUser("sup2", "sup2", "supervisor")
        assert auth.hasRole("sup2", ("supervisor", "admin")) is True

    def test_usuario_inexistente_retorna_false(self):
        import auth
        assert auth.hasRole("fantasma", ("admin",)) is False

    def test_lista_vacia_de_roles(self):
        import auth
        auth.registerUser("alguien", "1234", "viewer")
        assert auth.hasRole("alguien", []) is False
