from datetime import datetime
import time
from defensa.cortafuegos import Cortafuegos
from dominio.detector_amenazas import DetectorAmenazas
from entrada.flujo_registro import FlujoRegistro
from entrada.interprete_registro import InterpreteRegistro
from registro_historico.auditor_sanciones import AuditorSanciones


class CoordinadorEscudo:
    def __init__(
        self,
        flujo: FlujoRegistro,
        interprete: InterpreteRegistro,
        detector: DetectorAmenazas,
        cortafuegos: Cortafuegos,
        auditor: AuditorSanciones,
    ) -> None:
        self._flujo = flujo
        self._interprete = interprete
        self._detector = detector
        self._cortafuegos = cortafuegos
        self._auditor = auditor

    def iniciar(self, referencia_actual: datetime | None = None) -> None:
        ahora = referencia_actual or datetime.now()
        self._cortafuegos.preparar_entorno()
        #recupera los bloqueos que seguian vigentes antes de reiniciar
        for sancion in self._auditor.cargar_bloqueos_activos(ahora):
            try:
                self._cortafuegos.bloquear_ip(sancion.direccion_ip)
            except RuntimeError as error:
                print(f"No se pudo restaurar el bloqueo de {sancion.direccion_ip}: {error}")
                continue
            self._detector.restaurar_sancion(sancion)

    def procesar_ciclo(self, referencia_actual: datetime | None = None) -> None:
        if referencia_actual is None:
            referencia_actual = datetime.now()
        ahora = referencia_actual
        for linea in self._flujo.leer_lineas_nuevas():
            fallo = self._interprete.extraer_fallo(linea)
            if fallo is None:
                continue
            sancion = self._detector.evaluar_fallo(fallo)
            if sancion is None:
                continue
            try:
                self._cortafuegos.bloquear_ip(sancion.direccion_ip)
            except RuntimeError as error:
                #si el firewall falla no se audita ni se da por bloqueada
                print(f"No se pudo bloquear {sancion.direccion_ip}: {error}")
                self._detector.cancelar_bloqueo(sancion.direccion_ip)
                continue
            self._auditor.registrar_bloqueo(sancion)
        for direccion_ip in self._detector.purgar_bloqueos_vencidos(ahora):
            try:
                self._cortafuegos.desbloquear_ip(direccion_ip)
            except RuntimeError as error:
                print(f"No se pudo desbloquear {direccion_ip}: {error}")
            self._auditor.registrar_desbloqueo(direccion_ip, ahora)

    def ejecutar_bucle(self, intervalo_segundos: float = 1.0) -> None:
        self.iniciar()
        try:
            while True:
                self.procesar_ciclo()
                time.sleep(intervalo_segundos)
        except KeyboardInterrupt:
            pass
        finally:
            self._flujo.cerrar()