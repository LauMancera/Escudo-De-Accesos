import unittest
from datetime import datetime, timedelta
from dominio.historial_intentos import HistorialIntentos


class TestHistorialIntentos(unittest.TestCase):
    def setUp(self) -> None:
        pass

    def test_primer_intento_devuelve_uno(self) -> None:
        pass

    def test_intentos_dentro_de_la_ventana_se_acumulan(self) -> None:
        pass

    def test_intento_justo_en_el_limite_sigue_contando(self) -> None:
        pass

    def test_intento_fuera_de_la_ventana_expulsa_los_viejos(self) -> None:
        pass

    def test_ips_distintas_se_cuentan_por_separado(self) -> None:
        pass

    def test_limpiar_ip_reinicia_el_conteo(self) -> None:
        pass

    def test_limpiar_ip_desconocida_no_falla(self) -> None:
        pass