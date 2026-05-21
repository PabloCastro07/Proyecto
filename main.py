"""
main.py - Punto de entrada de la aplicación Gestión de Contratos.
Contiene la clase App (controlador de vistas) y arranca el mainloop de Tkinter.
"""

import tkinter as tk
from frontend import shared

from frontend.login_view    import LoginView
from frontend.admin_view    import AdminDashboard
from frontend.supervisor_view import SupervisorDashboard
from frontend.viewer_view    import ViewerDashboard
from frontend.shared          import C

# Mapeo rol → clase de dashboard
ROLE_DASHBOARD = {
    "admin"     : AdminDashboard,
    "supervisor": SupervisorDashboard,
    "viewer"    : ViewerDashboard,
}


class App(tk.Tk):
    """
    Controlador principal de la aplicación.
    Gestiona la transición entre vistas (Login ↔ Dashboard).
    """

    def __init__(self):
        super().__init__()
        self.title("Gestión de Contratos")
        self.geometry("1100x680")
        self.minsize(900, 580)
        self.configure(bg=C["bg"])
        self._current_view = None

        # Registrar esta instancia como referencia global para run_async
        shared._app = self

        self.show_login()

    def _clear(self):
        if self._current_view:
            self._current_view.destroy_view()
            self._current_view = None

    def show_login(self):
        """Muestra la pantalla de inicio de sesión."""
        self._clear()
        self._current_view = LoginView(self, self)

    def start_session(self, user: str, pwd: str, role: str):
        """
        Inicia sesión navegando al dashboard correspondiente al rol.
        Si el rol es desconocido, se usa ViewerDashboard como fallback seguro.
        """
        self._clear()
        DashClass = ROLE_DASHBOARD.get(role, ViewerDashboard)
        self._current_view = DashClass(self, self, user, pwd)


if __name__ == "__main__":
    app = App()
    app.mainloop()