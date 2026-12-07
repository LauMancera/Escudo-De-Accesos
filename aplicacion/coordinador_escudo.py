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

    def iniciar(self) -> None:
        self._cortafuegos.preparar_entorno()
    def procesar_ciclo(self, referencia_actual: datetime | None = None) -> None:
        if referencia_actual is None:
            referencia_actual = datetime.now()
        ahora = referencia_actual
        for linea in self._flujo.leer_lineas_nuevas():
            fallo = self._interprete.extraer_fallo(linea)
            if fallo is not None:
                sancion = self._detector.evaluar_fallo(fallo)
                if sancion is not None:
                    self._cortafuegos.bloquear_ip(sancion.direccion_ip)
                    self._auditor.registrar_bloqueo(sancion)
        for direccion_ip in self._detector.purgar_bloqueos_vencidos(ahora):
            self._cortafuegos.desbloquear_ip(direccion_ip)
            self._auditor.registrar_desbloqueo(direccion_ip, ahora)

    def ejecutar_bucle(self, intervalo_segundos: float = 1.0) -> None:
        self.iniciar()
        try:
            while True:
                self.procesar_ciclo()
                time.sleep(intervalo_segundos)
        except KeyboardInterrupt:
            pass