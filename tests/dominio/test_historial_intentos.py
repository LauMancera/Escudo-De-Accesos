import unittest
from datetime import datetime, timedelta
from dominio.historial_intentos import HistorialIntentos


class TestHistorialIntentos(unittest.TestCase):
    def setUp(self) -> None:
        self._base = datetime(2026,1,12,0,0)
        self._ip = "192.168.10.1"
        self._historial_intentos = HistorialIntentos(60)

    def test_primer_intento_devuelve_uno(self) -> None:
        self.assertEqual(self._historial_intentos.registrar_intento(self._ip,self._base),1)

    def test_intentos_dentro_de_la_ventana_se_acumulan(self) -> None:
        self._historial_intentos.registrar_intento(self._ip, self._base)
        self._base += timedelta(seconds=1)
        self._historial_intentos.registrar_intento(self._ip, self._base)
        self._base += timedelta(seconds=1)
        self.assertEqual(self._historial_intentos.registrar_intento(self._ip, self._base),3)

    def test_intento_justo_en_el_limite_sigue_contando(self) -> None:
        self._historial_intentos.registrar_intento(self._ip, self._base)
        self._base += timedelta(seconds=60)
        self.assertEqual(self._historial_intentos.registrar_intento(self._ip, self._base), 2)

    def test_intento_fuera_de_la_ventana_expulsa_los_viejos(self) -> None:
        self._historial_intentos.registrar_intento(self._ip, self._base)
        self._base += timedelta(seconds=61)
        self.assertEqual(self._historial_intentos.registrar_intento(self._ip, self._base), 1)

    def test_ips_distintas_se_cuentan_por_separado(self) -> None:
        self.assertEqual(self._historial_intentos.registrar_intento(self._ip, self._base), 1)
        self._ip = "192.168.10.2"
        self.assertEqual(self._historial_intentos.registrar_intento(self._ip, self._base), 1)

    def test_limpiar_ip_reinicia_el_conteo(self) -> None:
        self._historial_intentos.registrar_intento(self._ip, self._base)
        self._historial_intentos.limpiar_ip(self._ip)
        self.assertEqual(self._historial_intentos.registrar_intento(self._ip, self._base), 1)

    def test_limpiar_ip_desconocida_no_falla(self) -> None:
        self.assertIsNone(self._historial_intentos.limpiar_ip(self._ip))


if __name__ == "__main__":
    unittest.main()