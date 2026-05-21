"""
test_supervision.py  –  Pruebas unitarias para supervision.py
Ejecutar:  python -m pytest test_supervision.py -v
"""

import os
import json
import pytest


# ── Fixture: redirige DB_FILE a directorio temporal ────────────────────────

@pytest.fixture(autouse=True)
def tmp_db(monkeypatch, tmp_path):
    """Redirige supervision.DB_FILE (y CSVs) a un directorio temporal."""
    import supervision
    monkeypatch.setattr(supervision, "_PERSISTENCIA", str(tmp_path))
    monkeypatch.setattr(supervision, "DB_FILE",       str(tmp_path / "db.json"))
    monkeypatch.setattr(supervision, "CONTRACTS_CSV", str(tmp_path / "contracts.csv"))
    monkeypatch.setattr(supervision, "TRACKINGS_CSV", str(tmp_path / "trackings.csv"))
    yield tmp_path


# ── Helpers de test ────────────────────────────────────────────────────────

def _reg(number="C-001", contractor="Ana López", obj="Mantenimiento",
         start="01/01/2026", end="31/12/2026", value="1000000",
         supervisor="Carlos Ruiz", status="ACTIVO", email="a@b.com"):
    import supervision
    return supervision.registerContract(
        number, contractor, obj, start, end, value, supervisor, status, email
    )


def _track(number="C-001", date="15/01/2026", desc="Avance inicial",
           progress="20", obs="Sin novedad"):
    import supervision
    return supervision.addTracking(number, date, desc, progress, obs)


# ════════════════════════════════════════════════════════════════════════════
#  Validaciones auxiliares
# ════════════════════════════════════════════════════════════════════════════

class TestParseDate:
    def test_fecha_valida(self):
        import supervision
        from datetime import date
        assert supervision._parse_date_ddmmyyyy("15/02/2026") == date(2026, 2, 15)

    def test_fecha_invalida_lanza_excepcion(self):
        import supervision
        with pytest.raises(Exception):
            supervision._parse_date_ddmmyyyy("2026-02-15")

    def test_dia_inexistente_lanza_excepcion(self):
        import supervision
        with pytest.raises(Exception):
            supervision._parse_date_ddmmyyyy("31/02/2026")


class TestValidEmail:
    def test_email_valido(self):
        import supervision
        assert supervision._valid_email("user@domain.com") is True

    def test_sin_arroba(self):
        import supervision
        assert supervision._valid_email("userdomain.com") is False

    def test_sin_punto_en_dominio(self):
        import supervision
        assert supervision._valid_email("user@dominio") is False

    def test_con_espacios(self):
        import supervision
        assert supervision._valid_email("user @domain.com") is False

    def test_doble_arroba(self):
        import supervision
        assert supervision._valid_email("a@@b.com") is False

    def test_local_vacio(self):
        import supervision
        assert supervision._valid_email("@domain.com") is False


class TestValidStatus:
    def test_activo(self):
        import supervision
        assert supervision._valid_status("ACTIVO") is True

    def test_suspendido(self):
        import supervision
        assert supervision._valid_status("SUSPENDIDO") is True

    def test_terminado(self):
        import supervision
        assert supervision._valid_status("TERMINADO") is True

    def test_minusculas_invalido(self):
        import supervision
        assert supervision._valid_status("activo") is False

    def test_otro_valor(self):
        import supervision
        assert supervision._valid_status("PENDIENTE") is False


class TestOnlyLetters:
    def test_solo_letras(self):
        import supervision
        assert supervision._only_letters("Carlos Ruiz") is True

    def test_letras_con_tildes(self):
        import supervision
        assert supervision._only_letters("María José Ñoño") is True

    def test_con_numeros(self):
        import supervision
        assert supervision._only_letters("Carlos2") is False

    def test_cadena_vacia(self):
        import supervision
        assert supervision._only_letters("") is False


class TestToPositiveFloat:
    def test_entero_positivo(self):
        import supervision
        assert supervision._to_positive_float("1000") == 1000.0

    def test_float_positivo(self):
        import supervision
        assert supervision._to_positive_float("3500000.5") == 3500000.5

    def test_cero_retorna_none(self):
        import supervision
        assert supervision._to_positive_float("0") is None

    def test_negativo_retorna_none(self):
        import supervision
        assert supervision._to_positive_float("-500") is None

    def test_no_numerico_retorna_none(self):
        import supervision
        assert supervision._to_positive_float("abc") is None


# ════════════════════════════════════════════════════════════════════════════
#  registerContract
# ════════════════════════════════════════════════════════════════════════════

class TestRegisterContract:
    def test_registro_exitoso(self):
        assert _reg() == "ok"

    def test_numero_duplicado(self):
        _reg()
        assert _reg() == "number already exists"

    def test_contratista_con_numeros(self):
        import supervision
        r = supervision.registerContract(
            "C-002", "Juan123", "Obj", "01/01/2026", "31/12/2026",
            "1000", "Carlos Ruiz", "ACTIVO", "a@b.com"
        )
        assert r == "invalid data: contractor must contain only letters"

    def test_supervisor_con_numeros(self):
        import supervision
        r = supervision.registerContract(
            "C-002", "Juan López", "Obj", "01/01/2026", "31/12/2026",
            "1000", "Sup3rvisor", "ACTIVO", "a@b.com"
        )
        assert r == "invalid data: supervisor must contain only letters"

    def test_fecha_invalida(self):
        import supervision
        r = supervision.registerContract(
            "C-003", "Ana López", "Obj", "2026/01/01", "31/12/2026",
            "1000", "Carlos Ruiz", "ACTIVO", "a@b.com"
        )
        assert r == "invalid date format"

    def test_rango_fechas_invalido(self):
        import supervision
        r = supervision.registerContract(
            "C-004", "Ana López", "Obj", "31/12/2026", "01/01/2026",
            "1000", "Carlos Ruiz", "ACTIVO", "a@b.com"
        )
        assert r == "invalid date range"

    def test_valor_negativo(self):
        import supervision
        r = supervision.registerContract(
            "C-005", "Ana López", "Obj", "01/01/2026", "31/12/2026",
            "-500", "Carlos Ruiz", "ACTIVO", "a@b.com"
        )
        assert r == "invalid data: value must be a positive number"

    def test_email_invalido(self):
        import supervision
        r = supervision.registerContract(
            "C-006", "Ana López", "Obj", "01/01/2026", "31/12/2026",
            "1000", "Carlos Ruiz", "ACTIVO", "no-es-email"
        )
        assert r == "invalid data"

    def test_estado_invalido(self):
        import supervision
        r = supervision.registerContract(
            "C-007", "Ana López", "Obj", "01/01/2026", "31/12/2026",
            "1000", "Carlos Ruiz", "PENDIENTE", "a@b.com"
        )
        assert r == "invalid data"

    def test_campo_vacio(self):
        import supervision
        r = supervision.registerContract(
            "", "Ana López", "Obj", "01/01/2026", "31/12/2026",
            "1000", "Carlos Ruiz", "ACTIVO", "a@b.com"
        )
        assert r == "invalid data"

    def test_tracking_inicial_vacio(self):
        _reg()
        import supervision
        c = supervision.searchContract("C-001")
        assert c["trackings"] == []


# ════════════════════════════════════════════════════════════════════════════
#  listContracts
# ════════════════════════════════════════════════════════════════════════════

class TestListContracts:
    def test_lista_vacia(self):
        import supervision
        assert supervision.listContracts() == []

    def test_lista_con_contratos(self):
        _reg("C-001")
        _reg("C-002", contractor="Bruno Pérez")
        import supervision
        result = supervision.listContracts()
        assert len(result) == 2

    def test_ordenado_alfabeticamente_por_contratista(self):
        _reg("C-001", contractor="Zara Torres")
        _reg("C-002", contractor="Ana López")
        import supervision
        result = supervision.listContracts()
        assert result[0]["contractor"] == "Ana López"
        assert result[1]["contractor"] == "Zara Torres"

    def test_no_incluye_trackings(self):
        _reg()
        _track()
        import supervision
        result = supervision.listContracts()
        assert "trackings" not in result[0]


# ════════════════════════════════════════════════════════════════════════════
#  searchContract
# ════════════════════════════════════════════════════════════════════════════

class TestSearchContract:
    def test_encuentra_contrato(self):
        _reg()
        import supervision
        c = supervision.searchContract("C-001")
        assert c is not None
        assert c["number"] == "C-001"

    def test_incluye_trackings(self):
        _reg()
        _track()
        import supervision
        c = supervision.searchContract("C-001")
        assert len(c["trackings"]) == 1

    def test_retorna_none_si_no_existe(self):
        import supervision
        assert supervision.searchContract("X-999") is None


# ════════════════════════════════════════════════════════════════════════════
#  addTracking
# ════════════════════════════════════════════════════════════════════════════

class TestAddTracking:
    def test_agregar_seguimiento_exitoso(self):
        _reg()
        assert _track() == "ok"

    def test_seguimiento_guardado(self):
        _reg()
        _track()
        import supervision
        c = supervision.searchContract("C-001")
        assert len(c["trackings"]) == 1

    def test_contrato_no_encontrado(self):
        import supervision
        r = supervision.addTracking("X-999", "15/01/2026", "Desc", "10", "")
        assert r == "contract not found"

    def test_progreso_fuera_de_rango(self):
        _reg()
        import supervision
        r = supervision.addTracking("C-001", "15/01/2026", "Desc", "101", "")
        assert r == "invalid data"

    def test_progreso_negativo(self):
        _reg()
        import supervision
        r = supervision.addTracking("C-001", "15/01/2026", "Desc", "-5", "")
        assert r == "invalid data"

    def test_fecha_invalida(self):
        _reg()
        import supervision
        r = supervision.addTracking("C-001", "2026-01-15", "Desc", "10", "")
        assert r == "invalid date format"

    def test_desc_vacio(self):
        _reg()
        import supervision
        r = supervision.addTracking("C-001", "15/01/2026", "", "10", "")
        assert r == "invalid data"

    def test_fecha_fuera_del_contrato(self):
        _reg(start="01/03/2026", end="30/06/2026")
        import supervision
        r = supervision.addTracking("C-001", "15/01/2026", "Desc", "10", "")
        assert r == "out of contract date"

    def test_no_supera_100_porciento(self):
        _reg()
        import supervision
        supervision.addTracking("C-001", "15/01/2026", "D", "60", "")
        supervision.addTracking("C-001", "16/01/2026", "D", "60", "")  # se ajusta a 40
        c = supervision.searchContract("C-001")
        total = sum(t["progress"] for t in c["trackings"])
        assert total == 100

    def test_bloqueo_al_llegar_a_100(self):
        _reg()
        import supervision
        supervision.addTracking("C-001", "15/01/2026", "D", "100", "")
        r = supervision.addTracking("C-001", "16/01/2026", "D", "10", "")
        assert r == "invalid data"

    def test_id_incremental(self):
        _reg()
        _track(progress="10")
        _track(date="16/01/2026", progress="10")
        import supervision
        c = supervision.searchContract("C-001")
        ids = [t["id"] for t in c["trackings"]]
        assert ids == [1, 2]


# ════════════════════════════════════════════════════════════════════════════
#  listTrackings
# ════════════════════════════════════════════════════════════════════════════

class TestListTrackings:
    def test_lista_seguimientos(self):
        _reg()
        _track()
        import supervision
        result = supervision.listTrackings("C-001")
        assert isinstance(result, list)
        assert len(result) == 1

    def test_contrato_sin_seguimientos(self):
        _reg()
        import supervision
        assert supervision.listTrackings("C-001") == []

    def test_contrato_no_existe(self):
        import supervision
        assert supervision.listTrackings("X-999") == "contract not found"

    def test_number_vacio(self):
        import supervision
        assert supervision.listTrackings("") == "invalid data"


# ════════════════════════════════════════════════════════════════════════════
#  avgProgress
# ════════════════════════════════════════════════════════════════════════════

class TestAvgProgress:
    def test_sin_seguimientos_retorna_cero(self):
        _reg()
        import supervision
        r = supervision.avgProgress("C-001")
        assert r["avg_progress"] == 0.0
        assert r["count"] == 0

    def test_promedio_correcto(self):
        _reg()
        _track(progress="20")
        import supervision
        supervision.addTracking("C-001", "16/01/2026", "D2", "40", "")
        r = supervision.avgProgress("C-001")
        assert r["avg_progress"] == 30.0
        assert r["count"] == 2

    def test_contrato_no_existe(self):
        import supervision
        assert supervision.avgProgress("X-999") == "contract not found"

    def test_number_vacio(self):
        import supervision
        assert supervision.avgProgress("") == "invalid data"


# ════════════════════════════════════════════════════════════════════════════
#  stats
# ════════════════════════════════════════════════════════════════════════════

class TestStats:
    def test_sin_contratos(self):
        import supervision
        r = supervision.stats()
        assert r["total_contracts"] == 0
        assert r["total_value"] == 0.0
        assert r["avg_value"] == 0.0

    def test_total_correcto(self):
        _reg("C-001", value="1000000")
        _reg("C-002", contractor="Bruno Pérez", value="3000000")
        import supervision
        r = supervision.stats()
        assert r["total_contracts"] == 2
        assert r["total_value"] == 4000000.0

    def test_conteo_por_estado(self):
        _reg("C-001", status="ACTIVO")
        _reg("C-002", contractor="Bruno Pérez", status="ACTIVO")
        _reg("C-003", contractor="Carla Ríos", status="TERMINADO")
        import supervision
        r = supervision.stats()
        assert r["total_by_status"]["ACTIVO"] == 2
        assert r["total_by_status"]["TERMINADO"] == 1

    def test_max_y_min_contract(self):
        _reg("C-001", contractor="Ana López", value="500")
        _reg("C-002", contractor="Bruno Pérez", value="9000000")
        import supervision
        r = supervision.stats()
        assert r["max_contract"] == "C-002"
        assert r["min_contract"] == "C-001"


# ════════════════════════════════════════════════════════════════════════════
#  exportCsv
# ════════════════════════════════════════════════════════════════════════════

class TestExportCsv:
    def test_crea_archivos_csv(self, tmp_path):
        import supervision
        _reg()
        _track()
        supervision.exportCsv()
        assert os.path.exists(supervision.CONTRACTS_CSV)
        assert os.path.exists(supervision.TRACKINGS_CSV)

    def test_contracts_csv_contiene_datos(self, tmp_path):
        import supervision
        _reg()
        supervision.exportCsv()
        with open(supervision.CONTRACTS_CSV, "r", encoding="utf-8") as f:
            contenido = f.read()
        assert "C-001" in contenido
        assert "Ana López" in contenido

    def test_trackings_csv_contiene_datos(self, tmp_path):
        import supervision
        _reg()
        _track()
        supervision.exportCsv()
        with open(supervision.TRACKINGS_CSV, "r", encoding="utf-8") as f:
            contenido = f.read()
        assert "C-001" in contenido
        assert "Avance inicial" in contenido

    def test_csv_vacio_sin_contratos(self, tmp_path):
        import supervision
        supervision.exportCsv()
        with open(supervision.CONTRACTS_CSV, "r", encoding="utf-8") as f:
            lines = f.readlines()
        # Solo la cabecera
        assert len(lines) == 1
