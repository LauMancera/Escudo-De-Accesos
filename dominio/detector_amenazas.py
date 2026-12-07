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
        self.purgar_bloqueos_vencidos(fallo.fecha_hora)
        if fallo.direccion_ip in self._bloqueos_activos:
            return None
        cantidad_intentos = self._historial.registrar_intento(fallo.direccion_ip, fallo.fecha_hora)
        if cantidad_intentos < self._parametros.max_intentos:
            return None
        fecha_expiracion = fallo.fecha_hora + timedelta(
            seconds=self._parametros.duracion_bloqueo_segundos
        )
        motivo = (
            f"{cantidad_intentos} intentos fallidos en {fallo.servicio} "
            f"en menos de {self._parametros.ventana_segundos}s"
        )
        return SancionRed(
            direccion_ip=fallo.direccion_ip,
            motivo=motivo,
            fecha_inicio=fallo.fecha_hora,
            fecha_expiracion=fecha_expiracion,
        )
    def purgar_bloqueos_vencidos(self, referencia_actual: datetime) -> list[str]:
        ips_liberadas: list[str] = []
        for ip, fecha_expiracion in list(self._bloqueos_activos.items()):
            if fecha_expiracion < referencia_actual:
                del self._bloqueos_activos[ip]
                ips_liberadas.append(ip)
        return ips_liberadas