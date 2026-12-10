import argparse
import io
import signal
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from main import _advertir_si_falta_proteccion, _construir_parametros, _leer_ips_protegidas, _detener_por_senal
from modelo.parametros_servicio import ParametrosServicio


class TestLeerIpsProtegidas(unittest.TestCase):
    def test_ips_validas_se_devuelven_como_tupla(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            resultado = _leer_ips_protegidas("127.0.0.1,::1")
        self.assertEqual(resultado, ("127.0.0.1", "::1"))

    def test_acepta_redes_cidr(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            resultado = _leer_ips_protegidas("192.168.1.0/24,10.0.0.0/8")
        self.assertEqual(resultado, ("192.168.1.0/24", "10.0.0.0/8"))

    def test_quita_espacios_y_entradas_vacias(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            resultado = _leer_ips_protegidas(" 127.0.0.1 , , 10.0.0.5 ")
        self.assertEqual(resultado, ("127.0.0.1", "10.0.0.5"))

    def test_elimina_duplicados_manteniendo_el_orden(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            resultado = _leer_ips_protegidas("10.0.0.2,10.0.0.1,10.0.0.2")
        self.assertEqual(resultado, ("10.0.0.2", "10.0.0.1"))

    def test_agrega_la_ip_de_ssh_connection(self) -> None:
        with patch.dict("os.environ", {"SSH_CONNECTION": "198.51.100.9 54321 192.168.1.10 22"}, clear=True):
            resultado = _leer_ips_protegidas("127.0.0.1")
        self.assertEqual(resultado, ("127.0.0.1", "198.51.100.9"))

    def test_ip_invalida_termina_con_system_exit(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(SystemExit):
                _leer_ips_protegidas("127.0.0.1,no_es_ip")


class TestConstruirParametros(unittest.TestCase):
    def _crear_argumentos(self, real: bool) -> argparse.Namespace:
        return argparse.Namespace(
            registro="/var/log/auth.log",
            fallos=5,
            ventana=60,
            duracion=300,
            protegidas="127.0.0.1",
            real=real,
        )

    def test_por_defecto_usa_modo_simulacion(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            parametros = _construir_parametros(self._crear_argumentos(real=False))
        self.assertTrue(parametros.modo_simulacion)
        self.assertEqual(parametros.fallos_maximos, 5)
        self.assertEqual(parametros.ips_protegidas, ("127.0.0.1",))

    def test_parametros_no_positivos_terminan_con_system_exit(self) -> None:
        for campo in ("fallos", "ventana", "duracion"):
            with self.subTest(campo=campo):
                argumentos = self._crear_argumentos(real=False)
                setattr(argumentos, campo, 0)
                with self.assertRaises(SystemExit):
                    _construir_parametros(argumentos)

class TestAdvertirSiFaltaProteccion(unittest.TestCase):
    def test_advierte_en_modo_real_con_solo_ip_local(self) -> None:
        parametros = ParametrosServicio("auth.log", 5, 60, 300, ("127.0.0.1", "::1"), False)
        salida = io.StringIO()
        with redirect_stdout(salida):
            _advertir_si_falta_proteccion(parametros)
        self.assertIn("ADVERTENCIA", salida.getvalue())
        self.assertFalse(parametros.modo_simulacion)

    def test_no_advierte_en_simulacion(self) -> None:
        parametros = ParametrosServicio("auth.log", 5, 60, 300, ("127.0.0.1", "::1"), True)
        salida = io.StringIO()
        with redirect_stdout(salida):
            _advertir_si_falta_proteccion(parametros)
        self.assertEqual(salida.getvalue(), "")

    def test_no_advierte_si_hay_una_ip_no_local_protegida(self) -> None:
        parametros = ParametrosServicio("auth.log", 5, 60, 300, ("127.0.0.1", "192.168.1.50"), False)
        salida = io.StringIO()
        with redirect_stdout(salida):
            _advertir_si_falta_proteccion(parametros)
        self.assertEqual(salida.getvalue(), "")

    def test_detener_por_senal_lanza_keyboard_interrupt(self) -> None:
        with self.assertRaises(KeyboardInterrupt):
            _detener_por_senal(signal.SIGTERM, None)

if __name__ == "__main__":
    unittest.main()