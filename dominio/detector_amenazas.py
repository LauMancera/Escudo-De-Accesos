from datetime import datetime, timedelta
import ipaddress
from dominio.historial_intentos import HistorialIntentos
from modelo.fallo_acceso import FalloAcceso
from modelo.parametros_servicio import ParametrosServicio
from modelo.sancion_red import SancionRed


class DetectorAmenazas:
    def __init__(self, parametros: ParametrosServicio) -> None:
        self._parametros = parametros
        self._historial = HistorialIntentos(parametros.ventana_segundos)
        self._bloqueos_activos: dict[str, datetime] = {}
        #acepta ips sueltas o redes (ej: 192.168.1.0/24)
        self._redes_protegidas = tuple(
            ipaddress.ip_network(entrada, strict=False)
            for entrada in parametros.ips_protegidas
        )

    def evaluar_fallo(self, fallo: FalloAcceso) -> SancionRed | None:
        if self._esta_protegida(fallo.direccion_ip):
            return None

        #no purga aqui, el coordinador es quien desbloquea en el firewall
        vencimiento = self._bloqueos_activos.get(fallo.direccion_ip)
        if vencimiento is not None and vencimiento > fallo.fecha_hora:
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

    def restaurar_sancion(self, sancion: SancionRed) -> None:
        #usado al arrancar para recuperar bloqueos que seguian vigentes
        self._bloqueos_activos[sancion.direccion_ip] = sancion.fecha_expiracion

    def cancelar_bloqueo(self, direccion_ip: str) -> None:
        #usado si el firewall no pudo aplicar el bloqueo
        self._bloqueos_activos.pop(direccion_ip, None)

    def purgar_bloqueos_vencidos(self, referencia_actual: datetime) -> list[str]:
        ips_liberadas: list[str] = []
        #copia pares para evitar error al borrar en el bucle
        for ip, fecha_expiracion in list(self._bloqueos_activos.items()):
            if fecha_expiracion <= referencia_actual:
                del self._bloqueos_activos[ip]
                ips_liberadas.append(ip)
        return ips_liberadas

    def _esta_protegida(self, direccion_ip: str) -> bool:
        direccion = ipaddress.ip_address(direccion_ip)
        return any(direccion in red for red in self._redes_protegidas)