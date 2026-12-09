import subprocess
import unittest
from unittest.mock import patch
from defensa.cortafuegos_nftables import CortafuegosNftables


class TestCortafuegosNftables(unittest.TestCase):
    def setUp(self) -> None:
        self._cortafuegos = CortafuegosNftables()
        self._ip_v4 = "203.0.113.10"
        self._ip_v6 = "2001:db8::1"

    def test_no_usa_shell(self) -> None:
        with patch("subprocess.run") as mock_run:
            self._cortafuegos.preparar_entorno()
            for i in mock_run.call_args_list:
                self.assertIsInstance(i.args[0], list)
                self.assertFalse(i.kwargs.get("shell", False))

    def test_bloquear_ipv4_usa_el_conjunto_v4(self) -> None:
        with patch("subprocess.run") as mock_run:
            self._cortafuegos.bloquear_ip(self._ip_v4)

        self.assertEqual(
            mock_run.call_args.args[0],
            ["nft", "add", "element", "inet", "escudo_accesos", "ips_bloqueadas", "{ 203.0.113.10 }"],
        )

    def test_bloquear_ipv6_usa_el_conjunto_v6(self) -> None:
        with patch("subprocess.run") as mock_run:
            self._cortafuegos.bloquear_ip(self._ip_v6)

        self.assertEqual(
            mock_run.call_args.args[0],
            ["nft", "add", "element", "inet", "escudo_accesos", "ips_bloqueadas_v6", "{ 2001:db8::1 }"],
        )


    def test_desbloquear_ip_usa_delete_element(self) -> None:
        with patch("subprocess.run") as mock_run:
            self._cortafuegos.desbloquear_ip(self._ip_v4)
        self.assertEqual(
            mock_run.call_args.args[0],
            ["nft", "delete", "element", "inet", "escudo_accesos", "ips_bloqueadas", "{ 203.0.113.10 }"],
        )

    def test_ip_invalida_lanza_value_error(self) -> None:
        with patch("subprocess.run") as mock_run:
            with self.assertRaises(ValueError):
                self._cortafuegos.bloquear_ip("203.0.113.10; rm -rf /")

        mock_run.assert_not_called()

    def test_falta_de_nft_lanza_runtime_error(self) -> None:
        with patch("subprocess.run", side_effect=FileNotFoundError):
            with self.assertRaises(RuntimeError):
                self._cortafuegos.bloquear_ip(self._ip_v4)

    def test_fallo_de_nft_lanza_runtime_error_con_detalle(self) -> None:
        error_nft = subprocess.CalledProcessError(1, ["nft"], stderr="Permission denied")
        with patch("subprocess.run", side_effect=error_nft):
            with self.assertRaises(RuntimeError) as contexto:
                self._cortafuegos.bloquear_ip(self._ip_v4)
        self.assertIn("Permission denied", str(contexto.exception))


if __name__ == "__main__":
    unittest.main()