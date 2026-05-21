"""
viewer_view.py  –  Dashboard del Viewer (solo lectura).
Contiene únicamente ViewerDashboard (Nivel 3 en la jerarquía de vistas).

Acceso de solo lectura: lista y búsqueda de contratos, seguimientos
y estadísticas. No puede crear ni modificar ningún dato.
"""

from frontend.shared import (
    DashboardView,
    ListContractsPane,
    SearchContractPane,
    TrackingsPane,
    AvgProgressPane,
    StatsPane,
)


class ViewerDashboard(DashboardView):
    """
    Dashboard del Viewer.
    """

    def get_role_label(self):
        return "Viewer"

    def build_menu(self):
        return [
            ("📋  Lista de contratos", ListContractsPane),
            ("🔍  Buscar contrato",    SearchContractPane),
            ("📈  Ver seguimientos",   TrackingsPane),
            ("📊  Avance promedio",    AvgProgressPane),
            ("📉  Estadísticas",       StatsPane),
        ]