"""
login_view.py - Vista de inicio de sesión.
Contiene únicamente LoginView 
"""

import tkinter as tk
import requests

from frontend.shared import (
    C, API,
    api_post,
    run_async,
    LabeledEntry,
    StyledButton,
    AlertBar,
    BaseView,
)

from frontend.splash_view import SplashView


class LoginView(BaseView):
    """
    Pantalla de inicio de sesión.
    """

    def setup(self):
        self.config(bg=C["surface"])
        outer = tk.Frame(self, bg=C["surface"])
        outer.place(relx=.5, rely=.5, anchor="center")

        # ── Panel de marca (izquierda)
        brand = tk.Frame(outer, bg=C["sidebar"], width=340, height=480)
        brand.pack(side="left")
        brand.pack_propagate(False)

        tk.Label(brand, text="Plataforma de Control",
                 bg=C["primary"], fg="#fff",
                 font=("Segoe UI", 8, "bold"),
                 padx=10, pady=4).pack(anchor="nw", padx=30, pady=(50, 0))

        tk.Label(brand, text="Gestión de\nContratos",
                 bg=C["sidebar"], fg="#fff",
                 font=("Segoe UI", 26, "bold"),
                 justify="left").pack(anchor="nw", padx=30, pady=(18, 0))

        tk.Label(brand,
                 text="Optimice la supervisión y\nseguimiento de contratos\nen un solo lugar.",
                 bg=C["sidebar"], fg=C["menu_idle"],
                 font=("Segoe UI", 10),
                 justify="left").pack(anchor="nw", padx=30, pady=(14, 0))

        # ── Formulario (derecha)
        form = tk.Frame(outer, bg=C["surface"], width=360, height=480)
        form.pack(side="left")
        form.pack_propagate(False)

        inner = tk.Frame(form, bg=C["surface"])
        inner.place(relx=.5, rely=.5, anchor="center")

        tk.Label(inner, text="Bienvenido", bg=C["surface"],
                 fg=C["text_main"], font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(inner, text="Ingrese sus credenciales para continuar",
                 bg=C["surface"], fg=C["text_muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 18))

        self._user = LabeledEntry(inner, "Usuario")
        self._user.pack(fill="x", pady=(0, 10))

        self._pwd = LabeledEntry(inner, "Contraseña", show="•")
        self._pwd.pack(fill="x", pady=(0, 14))

        self._btn = StyledButton(inner, "Iniciar Sesión", command=self.render)
        self._btn.pack(fill="x", ipady=4)

        self._alert = AlertBar(inner)

        self.bind_all("<Return>", lambda e: self.render())

    # ── Polimorfismo: render()

    def render(self):
        """Valida credenciales contra el backend y navega al dashboard."""
        user = self._user.get()
        pwd  = self._pwd.get()

        if not user or not pwd:
            self._alert.show("Por favor ingrese usuario y contraseña.", "error")
            return

        self._btn.config(state="disabled", text="Verificando…")
        self._alert.clear()

        def do_login():
            try:
                requests.get(API + "/health", timeout=4)
            except Exception:
                return {"_stage": "noconn"}

            try:
                r = api_post("/user/session",
                             f"user={user}&password={pwd}&flag=true")
                if r.get("error"):
                    return {"_stage": "err", "_msg": r["error"]}
            except Exception:
                return {"_stage": "noconn"}

            # Detectar rol mediante pruebas de permisos
            try:
                r2 = api_post("/export", f"user={user}&password={pwd}")
                if r2.get("message") == "exported":
                    return {"_stage": "ok", "_role": "admin"}
                r3 = api_post(
                    "/register",
                    f"user={user}&password={pwd}"
                    "&number=__RC__&contractor=X&object=X"
                    "&start=01/01/2099&end=02/01/2099&value=1"
                    "&supervisor=X&status=ACTIVO&email=x@x.com"
                )
                role = "viewer" if r3.get("error") == "unauthorized" else "supervisor"
                return {"_stage": "ok", "_role": role}
            except Exception:
                return {"_stage": "ok", "_role": "viewer"}

        def on_done(res):
            self._btn.config(state="normal", text="Iniciar Sesión")
            stage = res.get("_stage")
            if stage == "noconn":
                self._alert.show("No se puede conectar al servidor.", "error")
            elif stage == "err":
                msgs = {
                    "wrong credentials" : "Usuario o contraseña incorrectos.",
                    "invalid data"      : "Datos inválidos.",
                    "user not logged in": "Sesión no activa.",
                }
                self._alert.show(msgs.get(res["_msg"], "Error: " + res["_msg"]), "error")
            else:
                # ── ANIMACIÓN DE BIENVENIDA antes de navegar al dashboard
                self.destroy_view()
                SplashView(self.app, user, pwd, res["_role"])

        run_async(do_login, callback=on_done)
