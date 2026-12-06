from datetime import datetime, timedelta
from dominio.historial_intentos import HistorialIntentos
from modelos.fallo_acceso import FalloAcceso
from modelos.parametros_servicio import ParametrosServicio
from modelos.sancion_red import SancionRed


class DetectorAmenazas:
    def __init__(self, parametros: ParametrosServicio) -> None:
        self._parametros = parametros
        self._historial = HistorialIntentos(parametros.ventana_segundos)
        self._bloqueos_activos: dict[str, datetime] = {}

    def evaluar_fallo(self, fallo: FalloAcceso) -> SancionRed | None:
        pass

    def purgar_bloqueos_vencidos(self, referencia_actual: datetime) -> list[str]:
        pass