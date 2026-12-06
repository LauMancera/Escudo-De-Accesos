from collections import deque
from datetime import datetime, timedelta


class HistorialIntentos:
    def __init__(self, ventana_segundos: int) -> None:
        self._ventana = timedelta(seconds=ventana_segundos)
        self._intentos_por_ip: dict[str, deque[datetime]] = {}

    def registrar_intento(self, direccion_ip: str, fecha_hora: datetime) -> int:
        pass

    def limpiar_ip(self, direccion_ip: str) -> None:
        pass

    def _purgar_expirados(self, direccion_ip: str, referencia_actual: datetime) -> None:
        pass