import unittest
from defensa.cortafuegos_simulado import CortafuegosSimulado


class TestCortafuegosSimulado(unittest.TestCase):
    def setUp(self) -> None:
        self._cortafuegos = CortafuegosSimulado()
        self._ip = "203.0.113.10"

    def test_bloquear_ip_la_marca_como_bloqueada(self) -> None:
        self._cortafuegos.bloquear_ip(self._ip)
        self.assertTrue(self._cortafuegos.esta_bloqueada(self._ip))

    def test_desbloquear_ip_la_libera(self) -> None:
        self._cortafuegos.bloquear_ip(self._ip)
        self._cortafuegos.desbloquear_ip(self._ip)
        self.assertFalse(self._cortafuegos.esta_bloqueada(self._ip))


    def test_preparar_entorno_vacia_los_bloqueos(self) -> None:
        self._cortafuegos.bloquear_ip(self._ip)
        self._cortafuegos.preparar_entorno()
        self.assertFalse(self._cortafuegos.esta_bloqueada(self._ip))


if __name__ == "__main__":
    unittest.main()