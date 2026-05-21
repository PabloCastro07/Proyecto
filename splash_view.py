"""
splash_view.py  –  Pantalla de bienvenida animada tras el login exitoso.
Ubicación: frontend/splash_view.py

NO requiere modificar shared.py ni ningún otro archivo.
Solo se necesita cambiar login_view.py (ya incluido en el zip).
"""

import tkinter as tk
from frontend.shared import C

_DURATION_MS   = 1600
_FADE_STEPS    = 30
_FADE_DELAY_MS = 20
_DOT_INTERVAL  = 220

_ROLE_CFG = {
    "admin"      : ("Administrador", "🛡️", C["primary"]),
    "supervisor" : ("Supervisor",    "📋", C["success"]),
    "viewer"     : ("Viewer",        "👁️", C["warn"]),
}


def _hex_to_rgb(hex_color: str):
    h = hex_color.lstrip("#")
    return tuple(int(h[i: i + 2], 16) for i in (0, 2, 4))


def _blend(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


class SplashView(tk.Frame):
    """
    Pantalla de bienvenida animada (fade-in + barra de progreso + spinner).
    Se destruye sola tras _DURATION_MS ms y llama a app.start_session().
    """

    def __init__(self, app, user: str, pwd: str, role: str):
        super().__init__(app, bg=C["sidebar"])
        self.app    = app
        self.user   = user
        self.pwd    = pwd
        self.role   = role
        self._step  = 0
        self._dot   = 0
        self._bw    = 0
        self._done  = False

        self.pack(fill="both", expand=True)
        self._build()
        self._tick_fade()
        self.after(_DURATION_MS, self._finish)

    # ── Construcción ────────────────────────────────────────────────────────

    def _build(self):
        role_label, role_icon, role_color = _ROLE_CFG.get(
            self.role, ("Usuario", "👤", C["primary"])
        )
        self._role_color = role_color

        center = tk.Frame(self, bg=C["sidebar"])
        center.place(relx=0.5, rely=0.44, anchor="center")

        self._lbl_icon = tk.Label(center, text=role_icon,
                                  bg=C["sidebar"], fg=C["sidebar"],
                                  font=("Segoe UI", 52))
        self._lbl_icon.pack(pady=(0, 14))

        self._lbl_welcome = tk.Label(center, text="¡Bienvenido!",
                                     bg=C["sidebar"], fg=C["sidebar"],
                                     font=("Segoe UI", 28, "bold"))
        self._lbl_welcome.pack()

        self._lbl_user = tk.Label(center, text=self.user,
                                  bg=C["sidebar"], fg=C["sidebar"],
                                  font=("Segoe UI", 15))
        self._lbl_user.pack(pady=(6, 0))

        self._lbl_badge = tk.Label(center,
                                   text=f"  {role_label.upper()}  ",
                                   bg=C["sidebar"], fg=C["sidebar"],
                                   font=("Segoe UI", 10, "bold"),
                                   padx=10, pady=5)
        self._lbl_badge.pack(pady=(14, 0))

        self._lbl_spinner = tk.Label(center, text="",
                                     bg=C["sidebar"], fg=C["menu_idle"],
                                     font=("Segoe UI", 12))
        self._lbl_spinner.pack(pady=(22, 0))

        # Barra de progreso en la parte inferior
        bar_bg = tk.Frame(self, bg="#1e2d45", height=5)
        bar_bg.pack(fill="x", side="bottom")
        self._bar_bg   = bar_bg
        self._bar_fill = tk.Frame(bar_bg, bg=C["primary"], height=5)
        self._bar_fill.place(x=0, y=0, relheight=1, width=0)

        self._fade_targets = [
            (self._lbl_icon,    "#ffffff"),
            (self._lbl_welcome, "#ffffff"),
            (self._lbl_user,    C["menu_idle"]),
        ]

    # ── Animaciones ─────────────────────────────────────────────────────────

    def _tick_fade(self):
        if self._done:
            return
        t = min(self._step / _FADE_STEPS, 1.0)

        for lbl, target in self._fade_targets:
            try:
                lbl.config(fg=_blend(C["sidebar"], target, t))
            except tk.TclError:
                return

        # Badge aparece en el 60 % del fade
        if t >= 0.6:
            t2 = (t - 0.6) / 0.4
            try:
                self._lbl_badge.config(
                    bg=_blend(C["sidebar"], self._role_color, t2),
                    fg=_blend(C["sidebar"], "#ffffff", t2),
                )
            except tk.TclError:
                return

        self._update_bar(t)

        if self._step < _FADE_STEPS:
            self._step += 1
            self.after(_FADE_DELAY_MS, self._tick_fade)
        else:
            self._tick_spinner()

    def _tick_spinner(self):
        if self._done:
            return
        dots = "." * (self._dot % 4)
        try:
            self._lbl_spinner.config(text=f"Cargando{dots}")
        except tk.TclError:
            return
        self._dot += 1
        self.after(_DOT_INTERVAL, self._tick_spinner)

    def _update_bar(self, t: float):
        try:
            w = self._bar_bg.winfo_width() or (self.winfo_width() or 800)
            nw = int(w * t)
            if nw != self._bw:
                self._bw = nw
                self._bar_fill.place_configure(width=nw)
        except tk.TclError:
            pass

    # ── Cierre ───────────────────────────────────────────────────────────────

    def _finish(self):
        self._done = True
        try:
            self.destroy()
        except tk.TclError:
            pass
        self.app.start_session(self.user, self.pwd, self.role)
