import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from modelo.sancion_red import SancionRed
from registro_historico.auditor_sanciones import AuditorSanciones


class TestAuditorSanciones(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self._ruta = Path(self._temp_dir.name) / "auditoria.jsonl"
        self._auditor = AuditorSanciones(self._ruta)
        self._base = datetime(2026, 1, 12, 10, 0, 0)

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def _crear_sancion(self, direccion_ip: str, segundos_inicio: int, duracion: int) -> SancionRed:
        inicio = self._base + timedelta(seconds=segundos_inicio)
        return SancionRed(direccion_ip, "motivo prueba", inicio, inicio + timedelta(seconds=duracion))

    def _leer_eventos(self) -> list[dict]:
        lineas = self._ruta.read_text(encoding="utf-8").splitlines()
        return [json.loads(linea) for linea in lineas]

    def test_crea_la_carpeta_del_archivo_si_no_existe(self) -> None:
        ruta_anidada = Path(self._temp_dir.name) / "subcarpeta" / "historial.jsonl"
        AuditorSanciones(ruta_anidada)
        self.assertTrue(ruta_anidada.parent.is_dir())

    def test_registrar_bloqueo_escribe_una_linea_json(self) -> None:
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 0, 300))
        eventos = self._leer_eventos()
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0]["evento"], "BLOQUEO")
        self.assertEqual(eventos[0]["direccion_ip"], "203.0.113.5")
        self.assertEqual(eventos[0]["fecha_expiracion"], "2026-01-12T10:05:00")

    def test_registrar_desbloqueo_escribe_una_linea_json(self) -> None:
        self._auditor.registrar_desbloqueo("203.0.113.5", self._base + timedelta(seconds=300))
        eventos = self._leer_eventos()
        self.assertEqual(eventos[0]["evento"], "DESBLOQUEO")
        self.assertEqual(eventos[0]["fecha_hora"], "2026-01-12T10:05:00")

    def test_los_eventos_se_agregan_al_final(self) -> None:
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 0, 300))
        self._auditor.registrar_desbloqueo("203.0.113.5", self._base + timedelta(seconds=300))
        eventos = self._leer_eventos()
        self.assertEqual([e["evento"] for e in eventos], ["BLOQUEO","DESBLOQUEO"])

    def test_cargar_sin_archivo_devuelve_lista_vacia(self) -> None:
        activos = self._auditor.cargar_bloqueos_activos(self._base)
        self.assertEqual(activos, [])

    def test_cargar_devuelve_bloqueos_vigentes(self) -> None:
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 0, 300))
        activos = self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=100))
        self.assertEqual(len(activos), 1)
        self.assertEqual(activos[0].direccion_ip ,"203.0.113.5")

    def test_cargar_descarta_bloqueos_vencidos(self) -> None:
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 0, 300))
        activos = self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=300))
        self.assertEqual(activos, [])

    def test_cargar_descarta_bloqueos_con_desbloqueo(self) -> None:
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 0, 300))
        self._auditor.registrar_desbloqueo("203.0.113.5", self._base + timedelta(seconds=50))
        activos = self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=100))
        self.assertEqual(activos, [])

    def test_cargar_ignora_lineas_corruptas(self) -> None:
        self._ruta.write_text("{json roto\n{\"incompleto\": 1}\n", encoding="utf-8")
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 0, 300))
        activos = self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=10))
        self.assertEqual(len(activos), 1)
        self.assertEqual(activos[0].direccion_ip, "203.0.113.5")

    def test_nuevo_bloqueo_de_la_misma_ip_reemplaza_al_anterior(self) -> None:
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 0, 60))
        self._auditor.registrar_bloqueo(self._crear_sancion("203.0.113.5", 100, 300))
        activos = self._auditor.cargar_bloqueos_activos(self._base + timedelta(seconds=200))
        self.assertEqual(len(activos), 1)
        self.assertEqual(activos[0].fecha_expiracion, self._base + timedelta(seconds=400))

if __name__ == "__main__":
    unittest.main()