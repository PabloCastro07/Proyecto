"""
admin_view.py - Dashboard del Administrador.
Contiene únicamente AdminDashboard

Acceso completo: lista, búsqueda, registro de contratos, seguimientos,
estadísticas, exportación CSV y gestión de usuarios.
"""

from frontend.shared import (
    DashboardView,
    ListContractsPane,
    SearchContractPane,
    RegisterContractPane,
    AddTrackingPane,
    TrackingsPane,
    AvgProgressPane,
    StatsPane,
    ExportPane,
    RegisterUserPane,
)


class AdminDashboard(DashboardView):
    """
    Dashboard del Administrador.
    """

    def get_role_label(self):
        return "Administrador"

    def build_menu(self):
        return [
            ("📋  Lista de contratos",   ListContractsPane),
            ("🔍  Buscar contrato",      SearchContractPane),
            ("📝  Registrar contrato",   RegisterContractPane),
            ("➕  Agregar seguimiento",  AddTrackingPane),
            ("📈  Ver seguimientos",     TrackingsPane),
            ("📊  Avance promedio",      AvgProgressPane),
            ("📉  Estadísticas",         StatsPane),
            ("📤  Exportar CSV",         ExportPane),
            ("👤  Registrar usuario",    RegisterUserPane),
        ]