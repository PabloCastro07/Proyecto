"""
supervisor_view.py - Dashboard del Supervisor.
Contiene únicamente SupervisorDashboard (Nivel 3 en la jerarquía de vistas).

Acceso intermedio: puede registrar contratos y agregar seguimientos,
pero NO puede exportar CSV ni gestionar usuarios.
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
)


class SupervisorDashboard(DashboardView):
    """
    Dashboard del Supervisor.
    """

    def get_role_label(self):
        return "Supervisor"

    def build_menu(self):
        return [
            ("📋  Lista de contratos",  ListContractsPane),
            ("🔍  Buscar contrato",     SearchContractPane),
            ("📝  Registrar contrato",  RegisterContractPane),
            ("➕  Agregar seguimiento", AddTrackingPane),
            ("📈  Ver seguimientos",    TrackingsPane),
            ("📊  Avance promedio",     AvgProgressPane),
            ("📉  Estadísticas",        StatsPane),
        ]