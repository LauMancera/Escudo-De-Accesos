import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from modelo.sancion_red import SancionRed
from registro_historico.auditor_sanciones import AuditorSanciones


class TestAuditorSanciones(unittest.TestCase):
    def setUp(self) -> None:
        pass

    def tearDown(self) -> None:
        pass

    def _crear_sancion(self, direccion_ip: str, segundos_inicio: int, duracion: int) -> SancionRed:
        pass

    def _leer_eventos(self) -> list[dict]:
        pass

    def test_crea_la_carpeta_del_archivo_si_no_existe(self) -> None:
        pass

    def test_registrar_bloqueo_escribe_una_linea_json(self) -> None:
        pass

    def test_registrar_desbloqueo_escribe_una_linea_json(self) -> None:
        pass

    def test_los_eventos_se_agregan_al_final(self) -> None:
        pass

    def test_cargar_sin_archivo_devuelve_lista_vacia(self) -> None:
        pass

    def test_cargar_devuelve_bloqueos_vigentes(self) -> None:
        pass

    def test_cargar_descarta_bloqueos_vencidos(self) -> None:
        pass

    def test_cargar_descarta_bloqueos_con_desbloqueo(self) -> None:
        pass

    def test_cargar_ignora_lineas_corruptas(self) -> None:
        pass

    def test_nuevo_bloqueo_de_la_misma_ip_reemplaza_al_anterior(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()