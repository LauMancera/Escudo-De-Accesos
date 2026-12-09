import unittest
from defensa.cortafuegos_simulado import CortafuegosSimulado


class TestCortafuegosSimulado(unittest.TestCase):
    def setUp(self) -> None:
        pass

    def test_ip_nunca_bloqueada_no_esta_bloqueada(self) -> None:
        pass

    def test_bloquear_ip_la_marca_como_bloqueada(self) -> None:
        pass

    def test_desbloquear_ip_la_libera(self) -> None:
        pass

    def test_desbloquear_ip_no_bloqueada_no_falla(self) -> None:
        pass

    def test_preparar_entorno_vacia_los_bloqueos(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()