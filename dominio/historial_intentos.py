from collections import deque
from datetime import datetime, timedelta


class HistorialIntentos:
    def __init__(self, ventana_segundos: int) -> None:
        self._ventana = timedelta(seconds=ventana_segundos)
        self._intentos_por_ip: dict[str, deque[datetime]] = {}

    def registrar_intento(self, direccion_ip: str, fecha_hora: datetime) -> int:
        if direccion_ip not in self._intentos_por_ip:
            self._intentos_por_ip[direccion_ip] = deque()
        self._intentos_por_ip[direccion_ip].append(fecha_hora)
        self._purgar_expirados(direccion_ip, fecha_hora)
        return len(self._intentos_por_ip[direccion_ip])

    def limpiar_ip(self, direccion_ip: str) -> None: #usado por dector_amenazas
        self._intentos_por_ip.pop(direccion_ip, None)

    def _purgar_expirados(self, direccion_ip: str, referencia_actual: datetime) -> None:
        if direccion_ip not in self._intentos_por_ip: return
        cola = self._intentos_por_ip[direccion_ip]
        #expulsa desde el extremo izquierdo los intentos que ya salieron de la ventana de tiempo
        while cola and referencia_actual - cola[0] > self._ventana: #el extremo izquierdo guarda el intento mas viejo
            cola.popleft()
        if not cola: # libera la clave en memoria
            self._intentos_por_ip.pop(direccion_ip)