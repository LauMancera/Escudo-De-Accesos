import argparse
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from main import _advertir_si_falta_proteccion, _construir_parametros, _leer_ips_protegidas
from modelo.parametros_servicio import ParametrosServicio


class TestLeerIpsProtegidas(unittest.TestCase):
    def test_ips_validas_se_devuelven_como_tupla(self) -> None:
        pass

    def test_acepta_redes_cidr(self) -> None:
        pass

    def test_quita_espacios_y_entradas_vacias(self) -> None:
        pass

    def test_elimina_duplicados_manteniendo_el_orden(self) -> None:
        pass

    def test_agrega_la_ip_de_ssh_connection(self) -> None:
        pass

    def test_sin_ssh_connection_no_agrega_nada(self) -> None:
        pass

    def test_ip_invalida_termina_con_system_exit(self) -> None:
        pass


class TestConstruirParametros(unittest.TestCase):
    def _crear_argumentos(self, real: bool) -> argparse.Namespace:
        pass

    def test_por_defecto_usa_modo_simulacion(self) -> None:
        pass

    def test_real_desactiva_la_simulacion(self) -> None:
        pass


class TestAdvertirSiFaltaProteccion(unittest.TestCase):
    def test_advierte_en_modo_real_con_solo_ip_local(self) -> None:
        pass

    def test_no_advierte_en_simulacion(self) -> None:
        pass

    def test_no_advierte_si_hay_una_ip_no_local_protegida(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()