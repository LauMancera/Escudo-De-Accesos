import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from aplicacion.coordinador_escudo import CoordinadorEscudo
from defensa.cortafuegos import Cortafuegos
from defensa.cortafuegos_simulado import CortafuegosSimulado
from dominio.detector_amenazas import DetectorAmenazas
from entrada.interprete_registro import InterpreteRegistro
from modelo.parametros_servicio import ParametrosServicio
from modelo.sancion_red import SancionRed
from registro_historico.auditor_sanciones import AuditorSanciones


class FlujoFalso:
    def __init__(self) -> None:
        self.lineas: list[str] = []

    def leer_lineas_nuevas(self) -> list[str]:
        pendientes = self.lineas
        self.lineas = []
        return pendientes

class CortafuegosQueFalla(Cortafuegos):
    def preparar_entorno(self) -> None:
        pass

    def bloquear_ip(self, direccion_ip: str) -> None:
        raise RuntimeError("fallo simulado")

    def desbloquear_ip(self, direccion_ip: str) -> None:
        raise RuntimeError("fallo simulado")


class TestCoordinadorEscudo(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self._ruta_auditoria = Path(self._temp_dir.name) / "auditoria.jsonl"
        self._base = datetime(2026, 1, 12, 10, 0, 0)
        self._ip = "203.0.113.50"
        self._parametros = ParametrosServicio("auth.log", 2, 60, 300, ("127.0.0.1",), True)
        self._flujo = FlujoFalso()
        self._detector = DetectorAmenazas(self._parametros)
        self._auditor = AuditorSanciones(self._ruta_auditoria)

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def _crear_linea_fallo(self, direccion_ip: str, segundos: int) -> str:
        fecha = (self._base + timedelta(seconds=segundos)).isoformat()
        return f"{fecha} servidor sshd[1234]: Failed password for root from {direccion_ip} port 22 ssh2"

    def _armar_coordinador(self, cortafuegos: Cortafuegos) -> CoordinadorEscudo:
        return CoordinadorEscudo(self._flujo, InterpreteRegistro(), self._detector, cortafuegos, self._auditor)

    def test_iniciar_prepara_el_entorno_del_cortafuegos(self) -> None:
        cortafuegos = CortafuegosSimulado()
        cortafuegos.bloquear_ip(self._ip)
        coordinador = self._armar_coordinador(cortafuegos)
        coordinador.iniciar(self._base)
        self.assertFalse(cortafuegos.esta_bloqueada(self._ip))

    def test_iniciar_restaura_los_bloqueos_vigentes(self) -> None:
        sancion = SancionRed(self._ip, "motivo", self._base, self._base + timedelta(seconds=300))
        self._auditor.registrar_bloqueo(sancion)
        cortafuegos = CortafuegosSimulado()
        coordinador = self._armar_coordinador(cortafuegos)
        coordinador.iniciar(self._base + timedelta(seconds=50))
        self.assertTrue(cortafuegos.esta_bloqueada(self._ip))
        self.assertEqual(self._detector.purgar_bloqueos_vencidos(self._base + timedelta(seconds=301)), [self._ip])

    def test_iniciar_no_restaura_si_el_cortafuegos_falla(self) -> None:
        sancion = SancionRed(self._ip, "motivo", self._base, self._base + timedelta(seconds=300))
        self._auditor.registrar_bloqueo(sancion)
        coordinador = self._armar_coordinador(CortafuegosQueFalla())
        coordinador.iniciar(self._base + timedelta(seconds=50))
        self.assertEqual(self._detector.purgar_bloqueos_vencidos(self._base + timedelta(seconds=301)), [])

    def test_ciclo_ignora_lineas_que_no_son_fallos(self) -> None:
        cortafuegos = CortafuegosSimulado()
        coordinador = self._armar_coordinador(cortafuegos)
        self._flujo.lineas = [
            "2026-01-12T10:00:01 servidor sshd[1]: Accepted password for root from 203.0.113.50 port 22 ssh2",
            "linea sin formato ssh",
        ]
        coordinador.procesar_ciclo(self._base + timedelta(seconds=5))
        self.assertFalse(cortafuegos.esta_bloqueada(self._ip))
        self.assertFalse(self._ruta_auditoria.exists())

    def test_ciclo_bloquea_y_audita_al_superar_el_maximo(self) -> None:
        cortafuegos = CortafuegosSimulado()
        coordinador = self._armar_coordinador(cortafuegos)
        self._flujo.lineas = [self._crear_linea_fallo(self._ip, 1), self._crear_linea_fallo(self._ip, 2)]
        coordinador.procesar_ciclo(self._base + timedelta(seconds=5))
        self.assertTrue(cortafuegos.esta_bloqueada(self._ip))
        self.assertEqual(len(self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=5))), 1)

    def test_ciclo_no_audita_si_el_cortafuegos_falla_al_bloquear(self) -> None:
        coordinador = self._armar_coordinador(CortafuegosQueFalla())
        self._flujo.lineas = [self._crear_linea_fallo(self._ip, 1), self._crear_linea_fallo(self._ip, 2)]
        coordinador.procesar_ciclo(self._base + timedelta(seconds=5))
        self.assertEqual(self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=5)),[])

    def test_ciclo_permite_reintentar_tras_fallo_del_cortafuegos(self) -> None:
        coordinador_fallido = self._armar_coordinador(CortafuegosQueFalla())
        self._flujo.lineas = [self._crear_linea_fallo(self._ip, 1), self._crear_linea_fallo(self._ip, 2)]
        coordinador_fallido.procesar_ciclo(self._base + timedelta(seconds=5))

        cortafuegos_ok = CortafuegosSimulado()
        coordinador_ok = self._armar_coordinador(cortafuegos_ok)
        self._flujo.lineas = [self._crear_linea_fallo(self._ip, 10), self._crear_linea_fallo(self._ip, 11)]
        coordinador_ok.procesar_ciclo(self._base + timedelta(seconds=12))

        self.assertTrue(cortafuegos_ok.esta_bloqueada(self._ip))

    def test_ciclo_desbloquea_y_audita_los_vencidos(self) -> None:
        cortafuegos = CortafuegosSimulado()
        coordinador = self._armar_coordinador(cortafuegos)
        self._flujo.lineas = [self._crear_linea_fallo(self._ip, 1), self._crear_linea_fallo(self._ip, 2)]
        coordinador.procesar_ciclo(self._base + timedelta(seconds=5))
        coordinador.procesar_ciclo(self._base + timedelta(seconds=302))

        self.assertFalse(cortafuegos.esta_bloqueada(self._ip))
        self.assertEqual(self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=302)), [])

    def test_ciclo_audita_el_desbloqueo_aunque_el_cortafuegos_falle(self) -> None:
        sancion = SancionRed(self._ip, "motivo", self._base, self._base + timedelta(seconds=10))
        self._detector.restaurar_sancion(sancion)
        self._auditor.registrar_bloqueo(sancion)
        coordinador = self._armar_coordinador(CortafuegosQueFalla())
        coordinador.procesar_ciclo(self._base + timedelta(seconds=10))
        self.assertEqual(self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=10)),[])


if __name__ == "__main__":
    unittest.main()