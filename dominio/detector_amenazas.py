from datetime import datetime, timedelta
from dominio.historial_intentos import HistorialIntentos
from modelo.fallo_acceso import FalloAcceso
from modelo.parametros_servicio import ParametrosServicio
from modelo.sancion_red import SancionRed


class DetectorAmenazas:
    def __init__(self, parametros: ParametrosServicio) -> None:
        self._parametros = parametros
        self._historial = HistorialIntentos(parametros.ventana_segundos)
        self._bloqueos_activos: dict[str, datetime] = {}

    def evaluar_fallo(self, fallo: FalloAcceso) -> SancionRed | None:
        if fallo.direccion_ip in self._parametros.ips_protegidas:
            return None

        self.purgar_bloqueos_vencidos(fallo.fecha_hora)
        if fallo.direccion_ip in self._bloqueos_activos:
            return None

        cantidad_intentos = self._historial.registrar_intento(
            fallo.direccion_ip, fallo.fecha_hora
        )
        if cantidad_intentos < self._parametros.fallos_maximos:
            return None

        fecha_expiracion = fallo.fecha_hora + timedelta(
            seconds=self._parametros.duracion_sancion
        )
        self._bloqueos_activos[fallo.direccion_ip] = fecha_expiracion
        self._historial.limpiar_ip(fallo.direccion_ip)

        motivo = (
            f"{cantidad_intentos} intentos fallidos en SSH "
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
        #copia pares para evitar error al borrar en el bucle
        for ip, fecha_expiracion in list(self._bloqueos_activos.items()):
            if fecha_expiracion <= referencia_actual:
                del self._bloqueos_activos[ip]
                ips_liberadas.append(ip)
        return ips_liberadas