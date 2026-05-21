"""
shared.py  –  Código compartido de la aplicación Gestión de Contratos.
Contiene: paleta de colores, helpers de red, widgets reutilizables,
clases base (BaseView, ContentPane) y todos los paneles de contenido.
"""

import tkinter as tk
from tkinter import ttk
import requests
import threading

# Paleta de colores
C = {
    "bg"         : "#f1f5f9",
    "surface"    : "#ffffff",
    "sidebar"    : "#0f172a",
    "primary"    : "#29B6F6",
    "primary_dk" : "#039BE5",
    "text_main"  : "#1e293b",
    "text_muted" : "#64748b",
    "border"     : "#e2e8f0",
    "danger"     : "#ef4444",
    "success"    : "#10b981",
    "warn"       : "#f59e0b",
    "menu_idle"  : "#94a3b8",
    "menu_hover" : "#ffffff",
    "badge_bg"   : "#e0f2fe",
    "badge_fg"   : "#0369a1",
    "row_alt"    : "#f8fafc",
    "activo_bg"  : "#dcfce7",
    "activo_fg"  : "#166534",
    "susp_bg"    : "#fef9c3",
    "susp_fg"    : "#854d0e",
    "term_bg"    : "#fee2e2",
    "term_fg"    : "#991b1b",
}

API     = "http://localhost:8080"
HEADERS = {"Content-Type": "application/x-www-form-urlencoded"}

# Referencia global a la instancia App (necesaria para run_async)
_app = None


# Utilidades de red

def api_get(path, params=None):
    r = requests.get(API + path, params=params, timeout=8)
    return r.json()


def api_post(path, data=None):
    r = requests.post(API + path, data=data, headers=HEADERS, timeout=8)
    return r.json()


def run_async(fn, *args, callback=None):
    """Ejecuta fn(*args) en hilo; llama callback(result) en el hilo principal."""
    def _thread():
        try:
            result = fn(*args)
        except Exception as e:
            result = {"error": str(e)}
        if callback:
            _app.after(0, lambda: callback(result))
    threading.Thread(target=_thread, daemon=True).start()


def fmt_money(v):
    try:
        return f"$ {float(v):,.0f}"
    except Exception:
        return str(v)

# Widgets reutilizables

class StyledButton(tk.Button):
    """Botón con estilo primario o secundario."""
    def __init__(self, parent, text, command=None, style="primary", **kw):
        bg = C["primary"] if style == "primary" else C["surface"]
        fg = "#ffffff"     if style == "primary" else C["text_main"]
        super().__init__(
            parent, text=text, command=command,
            bg=bg, fg=fg, activebackground=C["primary_dk"],
            activeforeground="#fff",
            font=("Segoe UI", 10, "bold"),
            bd=0, padx=18, pady=8,
            cursor="hand2", relief="flat", **kw
        )
        self.bind("<Enter>", lambda e: self.config(bg=C["primary_dk"] if style == "primary" else C["bg"]))
        self.bind("<Leave>", lambda e: self.config(bg=bg))


class LabeledEntry(tk.Frame):
    """Label + Entry combinados como unidad."""
    def __init__(self, parent, label, show=None, **kw):
        super().__init__(parent, bg=C["surface"], **kw)
        tk.Label(self, text=label, bg=C["surface"],
                 fg=C["text_muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.var = tk.StringVar()
        e = tk.Entry(self, textvariable=self.var, show=show,
                     font=("Segoe UI", 11),
                     bg=C["bg"], fg=C["text_main"],
                     bd=1, relief="solid",
                     highlightthickness=2,
                     highlightbackground=C["border"],
                     highlightcolor=C["primary"])
        e.pack(fill="x", ipady=6)

    def get(self):
        return self.var.get().strip()

    def set(self, v):
        self.var.set(v)


class StatusBadge(tk.Label):
    """Etiqueta coloreada según estado del contrato."""
    STATUS_COLORS = {
        "ACTIVO"    : (C["activo_bg"], C["activo_fg"]),
        "SUSPENDIDO": (C["susp_bg"],   C["susp_fg"]),
        "TERMINADO" : (C["term_bg"],   C["term_fg"]),
    }
    def __init__(self, parent, status, **kw):
        bg, fg = self.STATUS_COLORS.get(status, (C["bg"], C["text_muted"]))
        super().__init__(parent, text=status, bg=bg, fg=fg,
                         font=("Segoe UI", 8, "bold"),
                         padx=8, pady=3, **kw)


class AlertBar(tk.Label):
    """Barra de mensaje (éxito / error / info)."""
    def __init__(self, parent, **kw):
        super().__init__(parent, text="", bg=C["surface"],
                         font=("Segoe UI", 9), **kw)
        self.pack(fill="x", padx=0, pady=(4, 0))

    def show(self, msg, kind="info"):
        colors = {
            "info"   : ("#eff6ff", "#1d4ed8"),
            "success": ("#ecfdf5", "#047857"),
            "error"  : ("#fef2f2", "#b91c1c"),
        }
        bg, fg = colors.get(kind, colors["info"])
        self.config(text=msg, bg=bg, fg=fg, padx=10, pady=8,
                    relief="flat", anchor="w")

    def clear(self):
        self.config(text="", bg=C["surface"])

# NIVEL 1: BaseView  (clase abstracta base para todas las vistas)

class BaseView(tk.Frame):
    """
    Clase base abstracta para toda vista de la aplicación.
    """
    def __init__(self, parent, app, **kw):
        super().__init__(parent, bg=C["bg"], **kw)
        self.app = app
        self.pack(fill="both", expand=True)
        self.setup()

    def setup(self):
        """Construye los widgets de la vista. Subclases deben sobreescribir."""
        pass

    def render(self):
        """Carga / refresca datos dinámicos. Subclases deben sobreescribir."""
        pass

    def destroy_view(self):
        self.destroy()

# Clase base de paneles de contenido

class ContentPane(tk.Frame):
    """
    Clase base para paneles de contenido mostrados en el área principal.
    """
    def __init__(self, parent, user, pwd):
        super().__init__(parent, bg=C["surface"])
        self.user = user
        self.pwd  = pwd
        self.pack(fill="both", expand=True)
        self._build()

    def _build(self):
        pass

    def render(self):
        pass

    def _params(self, extra=""):
        return f"user={self.user}&password={self.pwd}" + ("&" + extra if extra else "")

    def _header(self, parent, title):
        tk.Label(parent, text=title, bg=C["surface"],
                 fg=C["text_main"], font=("Segoe UI", 13, "bold"),
                 anchor="w").pack(fill="x", padx=24, pady=(20, 0))
        tk.Frame(parent, bg=C["border"], height=1).pack(fill="x", padx=24, pady=(8, 12))

    def _alert(self, parent):
        a = AlertBar(parent)
        a.pack_forget()
        return a

    def _scrollable(self, parent):
        """Devuelve (canvas, frame_interior) con scrollbar."""
        canvas = tk.Canvas(parent, bg=C["surface"], bd=0, highlightthickness=0)
        sb = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        frame = tk.Frame(canvas, bg=C["surface"])
        frame.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))
        return canvas, frame

    def _card(self, parent, contract):
        """Tarjeta visual de un contrato."""
        card = tk.Frame(parent, bg=C["surface"], bd=1,
                        relief="solid", padx=16, pady=12)
        card.pack(fill="x", padx=24, pady=(0, 12))

        top = tk.Frame(card, bg=C["surface"])
        top.pack(fill="x")
        tk.Label(top, text=contract.get("number", ""),
                 bg=C["surface"], fg=C["text_main"],
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        StatusBadge(top, contract.get("status", "")).pack(side="right")

        for key, label in [
            ("contractor", "Contratista"),
            ("object",     "Objeto"),
            ("supervisor", "Supervisor"),
            ("start",      "Inicio"),
            ("end",        "Fin"),
            ("value",      "Valor"),
            ("email",      "Correo"),
        ]:
            val = contract.get(key, "—")
            if key == "value":
                val = fmt_money(val)
            row = tk.Frame(card, bg=C["surface"])
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label + ":", bg=C["surface"],
                     fg=C["text_muted"], font=("Segoe UI", 9),
                     width=12, anchor="w").pack(side="left")
            tk.Label(row, text=val, bg=C["surface"],
                     fg=C["text_main"], font=("Segoe UI", 9, "bold"),
                     anchor="w").pack(side="left")
        return card

    def _tracking_card(self, parent, t):
        """Tarjeta visual de un seguimiento."""
        card = tk.Frame(parent, bg=C["surface"],
                        highlightbackground=C["primary"],
                        highlightthickness=2,
                        padx=14, pady=10)
        card.pack(fill="x", padx=24, pady=(0, 10))

        tk.Label(card, text=f"Seguimiento #{t.get('id', '')}  —  {t.get('date', '')}",
                 bg=C["surface"], fg=C["primary"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")

        for key, label in [("desc", "Descripción"), ("progress", "Avance %"), ("obs", "Observaciones")]:
            row = tk.Frame(card, bg=C["surface"])
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label + ":", bg=C["surface"],
                     fg=C["text_muted"], font=("Segoe UI", 9),
                     width=14, anchor="w").pack(side="left")
            tk.Label(row, text=str(t.get(key, "—")), bg=C["surface"],
                     fg=C["text_main"], font=("Segoe UI", 9),
                     anchor="w", wraplength=420).pack(side="left")

        pval = min(int(t.get("progress", 0)), 100)
        bar_bg = tk.Frame(card, bg=C["border"], height=6)
        bar_bg.pack(fill="x", pady=(6, 0))
        bar_fill = tk.Frame(bar_bg, bg=C["primary"], height=6)
        bar_fill.place(relwidth=pval / 100, relheight=1)

# Paneles de contenido concretos

class ListContractsPane(ContentPane):
    """Lista todos los contratos. Polimorfismo: render() llama /list."""
    def _build(self):
        self._header(self, "LISTA DE CONTRATOS")
        self._cvs, self._frame = self._scrollable(self)

    def render(self):
        for w in self._frame.winfo_children():
            w.destroy()
        loading = tk.Label(self._frame, text="Cargando…",
                           bg=C["surface"], fg=C["text_muted"],
                           font=("Segoe UI", 10))
        loading.pack(pady=30)

        def fetch():
            return api_get("/list", params={"user": self.user, "password": self.pwd})

        def done(res):
            loading.destroy()
            contracts = res.get("contracts", [])
            if not contracts:
                tk.Label(self._frame, text="No hay contratos registrados.",
                         bg=C["surface"], fg=C["text_muted"],
                         font=("Segoe UI", 10)).pack(pady=40)
                return
            for c in contracts:
                self._card(self._frame, c)

        run_async(fetch, callback=done)


class SearchContractPane(ContentPane):
    """Busca un contrato por número. Polimorfismo: render() llama /search."""
    def _build(self):
        self._header(self, "BUSCAR CONTRATO")

        row = tk.Frame(self, bg=C["surface"])
        row.pack(fill="x", padx=24, pady=(0, 16))

        self._num_var = tk.StringVar()
        e = tk.Entry(row, textvariable=self._num_var,
                     font=("Segoe UI", 11),
                     bg=C["bg"], fg=C["text_main"],
                     bd=1, relief="solid",
                     highlightthickness=2,
                     highlightbackground=C["border"],
                     highlightcolor=C["primary"])
        e.pack(side="left", fill="x", expand=True, ipady=6)
        e.bind("<Return>", lambda ev: self.render())
        StyledButton(row, "Buscar", command=self.render).pack(side="left", padx=(8, 0))

        self._result_frame = tk.Frame(self, bg=C["surface"])
        self._result_frame.pack(fill="both", expand=True)

    def render(self):
        number = self._num_var.get().strip()
        if not number:
            return
        for w in self._result_frame.winfo_children():
            w.destroy()
        loading = tk.Label(self._result_frame, text="Buscando…",
                           bg=C["surface"], fg=C["text_muted"],
                           font=("Segoe UI", 10))
        loading.pack(pady=20)

        def fetch():
            return api_get("/search",
                           params={"user": self.user, "password": self.pwd,
                                   "number": number})

        def done(res):
            loading.destroy()
            if res.get("error"):
                tk.Label(self._result_frame, text="Contrato no encontrado.",
                         bg=C["surface"], fg=C["danger"],
                         font=("Segoe UI", 10)).pack(pady=20)
                return
            self._card(self._result_frame, res)
            trackings = res.get("trackings", [])
            if trackings:
                tk.Label(self._result_frame, text="Seguimientos",
                         bg=C["surface"], fg=C["text_muted"],
                         font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=24, pady=(8, 4))
                for t in trackings:
                    self._tracking_card(self._result_frame, t)

        run_async(fetch, callback=done)


class TrackingsPane(ContentPane):
    """Lista seguimientos de un contrato. Polimorfismo: render() llama /tracking/list."""
    def _build(self):
        self._header(self, "SEGUIMIENTOS")

        row = tk.Frame(self, bg=C["surface"])
        row.pack(fill="x", padx=24, pady=(0, 16))

        self._num_var = tk.StringVar()
        e = tk.Entry(row, textvariable=self._num_var,
                     font=("Segoe UI", 11),
                     bg=C["bg"], fg=C["text_main"],
                     bd=1, relief="solid",
                     highlightthickness=2,
                     highlightbackground=C["border"],
                     highlightcolor=C["primary"])
        e.pack(side="left", fill="x", expand=True, ipady=6)
        e.bind("<Return>", lambda ev: self.render())
        StyledButton(row, "Ver seguimientos", command=self.render).pack(side="left", padx=(8, 0))

        self._out = tk.Frame(self, bg=C["surface"])
        self._out.pack(fill="both", expand=True)

    def render(self):
        number = self._num_var.get().strip()
        if not number:
            return
        for w in self._out.winfo_children():
            w.destroy()
        loading = tk.Label(self._out, text="Cargando…",
                           bg=C["surface"], fg=C["text_muted"],
                           font=("Segoe UI", 10))
        loading.pack(pady=20)

        def fetch():
            return api_get("/tracking/list",
                           params={"user": self.user, "password": self.pwd,
                                   "number": number})

        def done(res):
            loading.destroy()
            if res.get("error"):
                tk.Label(self._out, text="Error: " + res["error"],
                         bg=C["surface"], fg=C["danger"],
                         font=("Segoe UI", 10)).pack(pady=20)
                return
            tracks = res.get("trackings", [])
            if not tracks:
                tk.Label(self._out, text="Sin seguimientos registrados.",
                         bg=C["surface"], fg=C["text_muted"],
                         font=("Segoe UI", 10)).pack(pady=30)
                return
            _, frame = self._scrollable(self._out)
            for t in tracks:
                self._tracking_card(frame, t)

        run_async(fetch, callback=done)


class AvgProgressPane(ContentPane):
    """Muestra el promedio de avance. Polimorfismo: render() llama /tracking/avg."""
    def _build(self):
        self._header(self, "PROMEDIO DE AVANCE")

        row = tk.Frame(self, bg=C["surface"])
        row.pack(fill="x", padx=24, pady=(0, 16))

        self._num_var = tk.StringVar()
        e = tk.Entry(row, textvariable=self._num_var,
                     font=("Segoe UI", 11),
                     bg=C["bg"], fg=C["text_main"],
                     bd=1, relief="solid",
                     highlightthickness=2,
                     highlightbackground=C["border"],
                     highlightcolor=C["primary"])
        e.pack(side="left", fill="x", expand=True, ipady=6)
        e.bind("<Return>", lambda ev: self.render())
        StyledButton(row, "Calcular", command=self.render).pack(side="left", padx=(8, 0))

        self._out = tk.Frame(self, bg=C["surface"])
        self._out.pack(fill="both", expand=True)

    def render(self):
        number = self._num_var.get().strip()
        if not number:
            return
        for w in self._out.winfo_children():
            w.destroy()

        def fetch():
            return api_get("/tracking/avg",
                           params={"user": self.user, "password": self.pwd,
                                   "number": number})

        def done(res):
            if res.get("error"):
                tk.Label(self._out, text="Error: " + res["error"],
                         bg=C["surface"], fg=C["danger"],
                         font=("Segoe UI", 10)).pack(pady=20, padx=24, anchor="w")
                return
            pct = float(res.get("avg_progress", 0))
            tk.Label(self._out, text=f"Contrato:   {res.get('number', '')}",
                     bg=C["surface"], fg=C["text_muted"],
                     font=("Segoe UI", 10)).pack(anchor="w", padx=24, pady=(8, 2))
            tk.Label(self._out, text=f"Seguimientos: {res.get('count', 0)}",
                     bg=C["surface"], fg=C["text_muted"],
                     font=("Segoe UI", 10)).pack(anchor="w", padx=24, pady=2)
            tk.Label(self._out, text=f"Avance promedio: {pct}%",
                     bg=C["surface"], fg=C["primary"],
                     font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=24, pady=(8, 4))
            bar_bg = tk.Frame(self._out, bg=C["border"], height=10)
            bar_bg.pack(fill="x", padx=24, pady=(4, 0))
            bar_fill = tk.Frame(bar_bg, bg=C["primary"], height=10)
            bar_fill.place(relwidth=pct / 100, relheight=1)

        run_async(fetch, callback=done)


class StatsPane(ContentPane):
    """Estadísticas generales. Polimorfismo: render() llama /stats."""
    def _build(self):
        self._header(self, "ESTADÍSTICAS GENERALES")
        self._out = tk.Frame(self, bg=C["surface"])
        self._out.pack(fill="both", expand=True, padx=24)

    def render(self):
        for w in self._out.winfo_children():
            w.destroy()
        tk.Label(self._out, text="Cargando…",
                 bg=C["surface"], fg=C["text_muted"],
                 font=("Segoe UI", 10)).pack(pady=20)

        def fetch():
            return api_get("/stats",
                           params={"user": self.user, "password": self.pwd})

        def done(res):
            for w in self._out.winfo_children():
                w.destroy()
            if res.get("error"):
                tk.Label(self._out, text="Error: " + res["error"],
                         bg=C["surface"], fg=C["danger"],
                         font=("Segoe UI", 10)).pack(pady=20)
                return

            def stat_row(label, value, color=None):
                row = tk.Frame(self._out, bg=C["surface"])
                row.pack(fill="x", pady=3)
                tk.Label(row, text=label, bg=C["surface"],
                         fg=C["text_muted"], font=("Segoe UI", 10),
                         width=28, anchor="w").pack(side="left")
                tk.Label(row, text=str(value), bg=C["surface"],
                         fg=color or C["text_main"],
                         font=("Segoe UI", 10, "bold")).pack(side="left")

            stat_row("Total contratos:", res.get("total_contracts", 0))
            stat_row("Valor total:", fmt_money(res.get("total_value", 0)))
            stat_row("Valor promedio:", fmt_money(res.get("avg_value", 0)))
            stat_row("Mayor contrato:", res.get("max_contract", "—"))
            stat_row("Menor contrato:", res.get("min_contract", "—"))

            tk.Label(self._out, text="Por estado:",
                     bg=C["surface"], fg=C["text_muted"],
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(12, 4))

            for status, count in res.get("total_by_status", {}).items():
                row = tk.Frame(self._out, bg=C["surface"])
                row.pack(fill="x", pady=2)
                tk.Label(row, text=status, bg=C["surface"],
                         fg=C["text_muted"], font=("Segoe UI", 9),
                         width=14, anchor="w").pack(side="left")
                StatusBadge(row, status).pack(side="left")
                tk.Label(row, text=f"  {count}", bg=C["surface"],
                         fg=C["text_main"], font=("Segoe UI", 9, "bold")).pack(side="left")

            soon = res.get("contracts_soon_to_end", [])
            stat_row("Próximos a vencer (30 d):",
                     ", ".join(soon) if soon else "Ninguno",
                     color=C["warn"])

        run_async(fetch, callback=done)


class RegisterContractPane(ContentPane):
    """Registrar contrato. Polimorfismo: render() llama /register."""
    def _build(self):
        self._header(self, "REGISTRAR CONTRATO")
        canvas, frame = self._scrollable(self)

        fields = [
            ("Número",                "number"),
            ("Contratista",           "contractor"),
            ("Objeto",                "object"),
            ("Inicio (dd/mm/aaaa)",   "start"),
            ("Fin (dd/mm/aaaa)",      "end"),
            ("Valor",                 "value"),
            ("Supervisor",            "supervisor"),
            ("Email",                 "email"),
        ]
        self._entries = {}
        grid = tk.Frame(frame, bg=C["surface"])
        grid.pack(padx=24, pady=8, fill="x")

        for i, (label, key) in enumerate(fields):
            r, c = divmod(i, 2)
            col_frame = tk.Frame(grid, bg=C["surface"])
            col_frame.grid(row=r, column=c, padx=12, pady=6, sticky="ew")
            grid.columnconfigure(c, weight=1)
            ent = LabeledEntry(col_frame, label)
            ent.pack(fill="x")
            self._entries[key] = ent

        st_frame = tk.Frame(frame, bg=C["surface"])
        st_frame.pack(padx=36, pady=6, fill="x")
        tk.Label(st_frame, text="Estado:", bg=C["surface"],
                 fg=C["text_muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self._status_var = tk.StringVar(value="ACTIVO")
        cb = ttk.Combobox(st_frame, textvariable=self._status_var,
                          values=["ACTIVO", "SUSPENDIDO", "TERMINADO"],
                          state="readonly", font=("Segoe UI", 10))
        cb.pack(fill="x", ipady=4)

        self._alert_bar = AlertBar(frame)
        btn_row = tk.Frame(frame, bg=C["surface"])
        btn_row.pack(pady=12, padx=24, anchor="e")
        StyledButton(btn_row, "Registrar Contrato", command=self.render).pack()

    def render(self):
        vals = {k: e.get() for k, e in self._entries.items()}
        vals["status"] = self._status_var.get()
        if not all(vals.values()):
            self._alert_bar.show("Complete todos los campos.", "error")
            return
        self._alert_bar.show("Registrando…", "info")

        def fetch():
            body = (
                f"user={self.user}&password={self.pwd}"
                f"&number={vals['number']}&contractor={vals['contractor']}"
                f"&object={vals['object']}&start={vals['start']}"
                f"&end={vals['end']}&value={vals['value']}"
                f"&supervisor={vals['supervisor']}&status={vals['status']}"
                f"&email={vals['email']}"
            )
            return api_post("/register", body)

        def done(res):
            if res.get("error"):
                errs = {
                    "unauthorized"          : "Sin permiso para registrar.",
                    "number already exists" : "Ese número ya existe.",
                    "invalid data"          : "Datos inválidos. Revise los campos.",
                    "invalid date format"   : "Formato de fecha incorrecto (dd/mm/aaaa).",
                    "invalid date range"    : "La fecha de inicio es posterior al fin.",
                }
                self._alert_bar.show(errs.get(res["error"], "Error: " + res["error"]), "error")
            else:
                self._alert_bar.show("✔ Contrato registrado exitosamente.", "success")
                for e in self._entries.values():
                    e.set("")

        run_async(fetch, callback=done)


class AddTrackingPane(ContentPane):
    """Agregar seguimiento. Polimorfismo: render() llama /tracking/add."""
    def _build(self):
        self._header(self, "AGREGAR SEGUIMIENTO")
        wrapper = tk.Frame(self, bg=C["surface"])
        wrapper.pack(padx=24, pady=8, fill="x")

        fields = [
            ("Número de contrato", "number"),
            ("Fecha (dd/mm/aaaa)", "date"),
            ("Descripción",        "desc"),
            ("Avance % (0-100)",   "progress"),
            ("Observaciones",      "obs"),
        ]
        self._entries = {}
        for label, key in fields:
            ent = LabeledEntry(wrapper, label)
            ent.pack(fill="x", pady=(0, 8))
            self._entries[key] = ent

        self._alert_bar = AlertBar(wrapper)
        btn_row = tk.Frame(wrapper, bg=C["surface"])
        btn_row.pack(anchor="e", pady=(4, 0))
        StyledButton(btn_row, "Agregar Seguimiento", command=self.render).pack()

    def render(self):
        vals = {k: e.get() for k, e in self._entries.items()}
        if not vals["number"] or not vals["date"] or not vals["desc"]:
            self._alert_bar.show("Número, fecha y descripción son obligatorios.", "error")
            return
        self._alert_bar.show("Guardando…", "info")

        def fetch():
            body = (
                f"user={self.user}&password={self.pwd}"
                f"&number={vals['number']}&date={vals['date']}"
                f"&desc={vals['desc']}&progress={vals['progress']}"
                f"&obs={vals['obs']}"
            )
            return api_post("/tracking/add", body)

        def done(res):
            if res.get("error"):
                errs = {
                    "contract not found"   : "Contrato no encontrado.",
                    "invalid data"         : "Datos inválidos.",
                    "invalid date format"  : "Formato de fecha incorrecto.",
                    "out of contract date" : "Fecha fuera del rango del contrato.",
                }
                self._alert_bar.show(errs.get(res["error"], "Error: " + res["error"]), "error")
            else:
                self._alert_bar.show("✔ Seguimiento agregado.", "success")
                for e in self._entries.values():
                    e.set("")

        run_async(fetch, callback=done)


class RegisterUserPane(ContentPane):
    """Registrar usuario (solo admin). Polimorfismo: render() llama /user/register."""
    def _build(self):
        self._header(self, "REGISTRAR USUARIO")
        wrapper = tk.Frame(self, bg=C["surface"])
        wrapper.pack(padx=24, pady=8, fill="x")

        self._u = LabeledEntry(wrapper, "Usuario")
        self._u.pack(fill="x", pady=(0, 8))
        self._p = LabeledEntry(wrapper, "Contraseña", show="•")
        self._p.pack(fill="x", pady=(0, 8))

        tk.Label(wrapper, text="Rol:", bg=C["surface"],
                 fg=C["text_muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self._role_var = tk.StringVar(value="viewer")
        cb = ttk.Combobox(wrapper, textvariable=self._role_var,
                          values=["admin", "supervisor", "viewer"],
                          state="readonly", font=("Segoe UI", 10))
        cb.pack(fill="x", ipady=4)

        self._alert_bar = AlertBar(wrapper)
        btn_row = tk.Frame(wrapper, bg=C["surface"])
        btn_row.pack(anchor="e", pady=(8, 0))
        StyledButton(btn_row, "Registrar Usuario", command=self.render).pack()

    def render(self):
        user = self._u.get()
        pwd  = self._p.get()
        role = self._role_var.get()
        if not user or not pwd or not role:
            self._alert_bar.show("Complete todos los campos.", "error")
            return
        self._alert_bar.show("Registrando…", "info")

        def fetch():
            return api_post("/user/register", f"user={user}&password={pwd}&role={role}")

        def done(res):
            if res.get("error"):
                errs = {
                    "user exists"  : "Ese usuario ya existe.",
                    "invalid data" : "Datos inválidos.",
                }
                self._alert_bar.show(errs.get(res["error"], "Error: " + res["error"]), "error")
            else:
                self._alert_bar.show("✔ Usuario registrado.", "success")
                self._u.set("")
                self._p.set("")

        run_async(fetch, callback=done)


class ExportPane(ContentPane):
    """Exportar CSV (solo admin). Polimorfismo: render() llama /export."""
    def _build(self):
        self._header(self, "EXPORTAR A CSV")
        wrapper = tk.Frame(self, bg=C["surface"])
        wrapper.place(relx=.5, rely=.45, anchor="center")

        tk.Label(wrapper, text="Se generarán los archivos:",
                 bg=C["surface"], fg=C["text_muted"],
                 font=("Segoe UI", 11)).pack(pady=(0, 6))

        for fname in ("contracts.csv", "trackings.csv"):
            tk.Label(wrapper, text=f"  📄  {fname}",
                     bg=C["surface"], fg=C["text_main"],
                     font=("Segoe UI", 11, "bold")).pack(anchor="w")

        tk.Label(wrapper,
                 text="Los archivos se guardan en la carpeta persistencia/",
                 bg=C["surface"], fg=C["text_muted"],
                 font=("Segoe UI", 9)).pack(pady=(8, 0))

        self._alert_bar = AlertBar(wrapper)
        StyledButton(wrapper, "Confirmar exportación", command=self.render).pack(pady=(14, 0))

    def render(self):
        self._alert_bar.show("Exportando…", "info")

        def fetch():
            return api_post("/export", f"user={self.user}&password={self.pwd}")

        def done(res):
            if res.get("error"):
                self._alert_bar.show("Error: " + res["error"], "error")
            else:
                self._alert_bar.show("✔ Archivos exportados exitosamente.", "success")

        run_async(fetch, callback=done)


# DashboardView - base para los tres dashboards

class DashboardView(BaseView):
    """
    Dashboard genérico con header + sidebar + área de contenido.
    Subclases deben implementar build_menu() y get_role_label().
    """
    def __init__(self, parent, app, user, pwd, **kw):
        self.user = user
        self.pwd  = pwd
        self._current_pane = None
        super().__init__(parent, app, **kw)

    def build_menu(self):
        raise NotImplementedError

    def get_role_label(self):
        raise NotImplementedError

    def setup(self):
        self._build_header()
        layout = tk.Frame(self, bg=C["bg"])
        layout.pack(fill="both", expand=True)
        self._build_sidebar(layout)
        self._build_content(layout)
        items = self.build_menu()
        if items:
            self._open_pane(items[0][1])
            self._menu_btns[0].config(bg=C["primary"], fg="#fff")

    def _build_header(self):
        hdr = tk.Frame(self, bg=C["surface"], pady=0)
        hdr.pack(fill="x")

        left = tk.Frame(hdr, bg=C["surface"])
        left.pack(side="left", padx=20, pady=10)

        tk.Label(left, text="Gestión de Contratos",
                 bg=C["surface"], fg=C["text_main"],
                 font=("Segoe UI", 11, "bold")).pack(side="left")

        badge = tk.Label(left, text=self.get_role_label().upper(),
                         bg=C["badge_bg"], fg=C["badge_fg"],
                         font=("Segoe UI", 8, "bold"), padx=10, pady=3)
        badge.pack(side="left", padx=10)

        tk.Label(left, text=f"  {self.user}",
                 bg=C["surface"], fg=C["text_muted"],
                 font=("Segoe UI", 9)).pack(side="left")

        logout_btn = tk.Button(hdr, text="Cerrar sesión",
                               command=self._logout,
                               bg=C["bg"], fg=C["danger"],
                               font=("Segoe UI", 9, "bold"),
                               bd=0, padx=12, pady=6,
                               cursor="hand2", relief="flat")
        logout_btn.pack(side="right", padx=16, pady=8)
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#fee2e2"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg=C["bg"]))

        tk.Frame(self, bg=C["border"], height=1).pack(fill="x")

    def _build_sidebar(self, parent):
        sidebar = tk.Frame(parent, bg=C["sidebar"], width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="MENÚ",
                 bg=C["sidebar"], fg="#475569",
                 font=("Segoe UI", 8, "bold"),
                 padx=16, pady=12).pack(anchor="w")

        self._menu_btns = []
        items = self.build_menu()

        for idx, (label, PaneClass) in enumerate(items):
            btn = tk.Button(
                sidebar, text=label,
                command=lambda pc=PaneClass, i=idx: self._select_menu(pc, i),
                bg=C["sidebar"], fg=C["menu_idle"],
                font=("Segoe UI", 10),
                bd=0, padx=16, pady=10,
                cursor="hand2", relief="flat", anchor="w"
            )
            btn.pack(fill="x")
            btn.bind("<Enter>",
                     lambda e, b=btn: b.config(fg=C["menu_hover"])
                     if b.cget("bg") != C["primary"] else None)
            btn.bind("<Leave>",
                     lambda e, b=btn: b.config(fg=C["menu_idle"])
                     if b.cget("bg") != C["primary"] else None)
            self._menu_btns.append(btn)

    def _build_content(self, parent):
        self._content_area = tk.Frame(parent, bg=C["surface"])
        self._content_area.pack(side="left", fill="both", expand=True)

    def _select_menu(self, PaneClass, idx):
        for b in self._menu_btns:
            b.config(bg=C["sidebar"], fg=C["menu_idle"])
        self._menu_btns[idx].config(bg=C["primary"], fg="#fff")
        self._open_pane(PaneClass)

    def _open_pane(self, PaneClass):
        if self._current_pane:
            self._current_pane.destroy()
        self._current_pane = PaneClass(self._content_area, self.user, self.pwd)
        self._current_pane.render()

    def _logout(self):
        def do_logout():
            try:
                api_post("/user/session",
                         f"user={self.user}&password={self.pwd}&flag=false")
            except Exception:
                pass
            return {}

        def done(_):
            self.app.show_login()

        run_async(do_logout, callback=done)

    def render(self):
        pass