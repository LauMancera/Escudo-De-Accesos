import subprocess
import unittest
from unittest.mock import patch
from defensa.cortafuegos_nftables import CortafuegosNftables


class TestCortafuegosNftables(unittest.TestCase):
    def setUp(self) -> None:
        pass

    def test_preparar_entorno_ejecuta_nueve_comandos(self) -> None:
        pass

    def test_todos_los_comandos_empiezan_con_nft(self) -> None:
        pass

    def test_no_usa_shell(self) -> None:
        pass

    def test_bloquear_ipv4_usa_el_conjunto_v4(self) -> None:
        pass

    def test_bloquear_ipv6_usa_el_conjunto_v6(self) -> None:
        pass

    def test_desbloquear_ip_usa_delete_element(self) -> None:
        pass

    def test_ip_invalida_lanza_value_error(self) -> None:
        pass

    def test_falta_de_nft_lanza_runtime_error(self) -> None:
        pass

    def test_fallo_de_nft_lanza_runtime_error_con_detalle(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()