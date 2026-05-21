"""
supervision.py  –  Contratos + Seguimientos con JSON (db.json)
Estructura esperada:
{
  "contracts": [
    {
      "number": "C-1001",
      "contractor": "Ana Torres",
      "object": "Mantenimiento",
      "start": "01/02/2026",
      "end": "01/05/2026",
      "value": 3500000,
      "supervisor": "Carlos Mejía",
      "status": "ACTIVO",
      "email": "ana@example.com",
      "trackings": [
        {"id":1,"date":"15/02/2026","desc":"Revisión inicial","progress":10,"obs":"Sin novedades"}
      ]
    }
  ]
}
"""
import os
import json
import csv
import sys
from datetime import datetime, date, timedelta


def _get_persistencia() -> str:
    """
    Devuelve la ruta a persistencia/ correctamente en dev y en .exe.
    """
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "persistencia")


_PERSISTENCIA = _get_persistencia()
DB_FILE       = os.path.join(_PERSISTENCIA, "db.json")
CONTRACTS_CSV = os.path.join(_PERSISTENCIA, "contracts.csv")
TRACKINGS_CSV = os.path.join(_PERSISTENCIA, "trackings.csv")


# ── Persistencia ─────────────────────────────────────────────────────────────

def _ensure_db():
    """Crea persistencia/ y db.json si no existen."""
    os.makedirs(_PERSISTENCIA, exist_ok=True)          # ← línea que faltaba
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump({"contracts": []}, f, indent=2)


def _load_db():
    _ensure_db()
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "contracts" not in data:
            return {"contracts": []}
        return data
    except Exception:
        return {"contracts": []}


def _save_db(data):
    os.makedirs(_PERSISTENCIA, exist_ok=True)
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Validaciones ─────────────────────────────────────────────────────────────

def _parse_date_ddmmyyyy(s):
    return datetime.strptime(s, "%d/%m/%Y").date()


def _valid_email(e):
    if not isinstance(e, str) or " " in e:
        return False
    partes = e.split("@")
    if len(partes) != 2:
        return False
    local, dominio = partes
    if not local or not dominio or "." not in dominio:
        return False
    return True


def _valid_status(s):
    return s in ("ACTIVO", "SUSPENDIDO", "TERMINADO")


def _only_letters(s):
    if not isinstance(s, str) or not s.strip():
        return False
    for c in s:
        if c.isdigit():
            return False
    return True


def _to_positive_float(x):
    try:
        valor = float(x)
        return valor if valor > 0 else None
    except (ValueError, TypeError):
        return None


def _find_contract(data, number):
    for contrato in data["contracts"]:
        if contrato.get("number") == number:
            return contrato
    return None


# ── API de contratos ──────────────────────────────────────────────────────────

def registerContract(number, contractor, obj, start, end, value, supervisor, status, email):
    if not all([number, contractor, obj, start, end, value, supervisor, status, email]):
        return "invalid data"
    if not _only_letters(contractor):
        return "invalid data: contractor must contain only letters"
    if not _only_letters(supervisor):
        return "invalid data: supervisor must contain only letters"
    if not _valid_status(status):
        return "invalid data"
    if not _valid_email(email):
        return "invalid data"
    val = _to_positive_float(value)
    if val is None:
        return "invalid data: value must be a positive number"
    try:
        start_date = _parse_date_ddmmyyyy(start)
        end_date   = _parse_date_ddmmyyyy(end)
    except Exception:
        return "invalid date format"
    if start_date > end_date:
        return "invalid date range"
    data = _load_db()
    if _find_contract(data, number) is not None:
        return "number already exists"
    data["contracts"].append({
        "number": number, "contractor": contractor, "object": obj,
        "start": start, "end": end, "value": val,
        "supervisor": supervisor, "status": status, "email": email,
        "trackings": []
    })
    _save_db(data)
    return "ok"


def listContracts():
    data = _load_db()
    result = [
        {k: c.get(k) for k in ("number","contractor","object","start","end","value","supervisor","status","email")}
        for c in data["contracts"]
    ]
    result.sort(key=lambda x: x.get("contractor", "").lower())
    return result


def searchContract(number):
    return _find_contract(_load_db(), number)


# ── API de seguimientos ───────────────────────────────────────────────────────

def addTracking(number, date_str, desc, progress, obs):
    if not number or not date_str or not desc:
        return "invalid data"
    try:
        prog = int(progress)
    except (ValueError, TypeError):
        return "invalid data"
    if prog < 0 or prog > 100:
        return "invalid data"
    try:
        tracking_date = _parse_date_ddmmyyyy(date_str)
    except Exception:
        return "invalid date format"
    data = _load_db()
    contract = _find_contract(data, number)
    if contract is None:
        return "contract not found"
    try:
        contract_start = _parse_date_ddmmyyyy(contract.get("start", ""))
        contract_end   = _parse_date_ddmmyyyy(contract.get("end", ""))
    except Exception:
        return "invalid data"
    if not (contract_start <= tracking_date <= contract_end):
        return "out of contract date"
    trackings = contract.get("trackings", [])
    progreso_acumulado = sum(t.get("progress", 0) for t in trackings)
    if progreso_acumulado >= 100:
        return "invalid data"
    restante = 100 - progreso_acumulado
    if prog > restante:
        prog = restante
    trackings.append({
        "id": len(trackings) + 1,
        "date": date_str, "desc": desc,
        "progress": prog, "obs": obs
    })
    contract["trackings"] = trackings
    _save_db(data)
    return "ok"


def listTrackings(number):
    if not number:
        return "invalid data"
    data = _load_db()
    contract = _find_contract(data, number)
    if contract is None:
        return "contract not found"
    return contract.get("trackings", [])


def avgProgress(number):
    if not number:
        return "invalid data"
    data = _load_db()
    contract = _find_contract(data, number)
    if contract is None:
        return "contract not found"
    trackings = contract.get("trackings", [])
    count = len(trackings)
    avg = round(sum(t.get("progress", 0) for t in trackings) / count, 2) if count else 0.0
    return {"number": number, "count": count, "avg_progress": avg}


# ── Estadísticas ──────────────────────────────────────────────────────────────

def stats():
    data = _load_db()
    contracts = data["contracts"]
    total_by_status = {}
    total_value = 0.0
    max_contract = min_contract = None
    contracts_soon_to_end = []
    today = date.today()
    limit = today + timedelta(days=30)

    for c in contracts:
        status = c.get("status", "")
        total_by_status[status] = total_by_status.get(status, 0) + 1
        val = c.get("value", 0)
        total_value += val
        if max_contract is None or val > max_contract.get("value", 0):
            max_contract = c
        if min_contract is None or val < min_contract.get("value", float("inf")):
            min_contract = c
        try:
            end_date = _parse_date_ddmmyyyy(c.get("end", ""))
            if today <= end_date <= limit:
                contracts_soon_to_end.append(c.get("number"))
        except Exception:
            pass

    total_contracts = len(contracts)
    avg_value = round(total_value / total_contracts, 2) if total_contracts else 0.0

    return {
        "total_contracts": total_contracts,
        "total_by_status": total_by_status,
        "total_value": total_value,
        "avg_value": avg_value,
        "max_contract": max_contract.get("number") if max_contract else None,
        "min_contract": min_contract.get("number") if min_contract else None,
        "contracts_soon_to_end": contracts_soon_to_end
    }


# ── Exportación CSV embellecida ───────────────────────────────────────────────

def exportCsv():
    """
    Exporta contracts.csv y trackings.csv con formato mejorado:
    - Encabezados en español y con mayúsculas
    - Valor formateado con separador de miles
    - Progreso con símbolo %
    - Estado con primera letra mayúscula
    - Separador de sección entre contratos en trackings
    """
    os.makedirs(_PERSISTENCIA, exist_ok=True)
    data  = _load_db()
    contracts = data["contracts"]

    # ── contracts.csv ────────────────────────────────────────────────────────
    with open(CONTRACTS_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "N° Contrato", "Contratista", "Objeto", "Inicio", "Fin",
            "Valor ($)", "Supervisor", "Estado", "Correo"
        ])
        for c in contracts:
            valor_raw = c.get("value", 0)
            try:
                valor_fmt = f"$ {float(valor_raw):,.0f}".replace(",", ".")
            except Exception:
                valor_fmt = str(valor_raw)

            writer.writerow([
                c.get("number", ""),
                c.get("contractor", ""),
                c.get("object", ""),
                c.get("start", ""),
                c.get("end", ""),
                valor_fmt,
                c.get("supervisor", ""),
                c.get("status", "").capitalize(),
                c.get("email", ""),
            ])

    # ── trackings.csv ────────────────────────────────────────────────────────
    with open(TRACKINGS_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "N° Contrato", "ID", "Fecha", "Descripción", "Avance (%)", "Observaciones"
        ])
        for c in contracts:
            number = c.get("number", "")
            trackings = c.get("trackings", [])
            if not trackings:
                continue
            for t in trackings:
                writer.writerow([
                    number,
                    t.get("id", ""),
                    t.get("date", ""),
                    t.get("desc", ""),
                    f"{t.get('progress', 0)} %",
                    t.get("obs", ""),
                ])
            # Línea separadora entre contratos
            writer.writerow(["---", "---", "---", "---", "---", "---"])
