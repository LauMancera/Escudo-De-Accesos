import unittest
from datetime import datetime
from entrada.interprete_registro import InterpreteRegistro


class TestInterpreteRegistro(unittest.TestCase):
    def setUp(self) -> None:
        pass

    def _crear_linea(
        self,
        fecha: str = "2026-01-12T10:15:30",
        proceso: str = "sshd[1234]",
        mensaje: str = "Failed password for root from 203.0.113.5 port 22 ssh2",
    ) -> str:
        pass

    def test_linea_iso_valida_devuelve_fallo(self) -> None:
        pass

    def test_usuario_invalido_extrae_el_nombre(self) -> None:
        pass

    def test_acepta_proceso_sshd_session(self) -> None:
        pass

    def test_acepta_metodo_publickey(self) -> None:
        pass

    def test_acepta_metodo_keyboard_interactive(self) -> None:
        pass

    def test_login_exitoso_devuelve_none(self) -> None:
        pass

    def test_linea_sin_relacion_devuelve_none(self) -> None:
        pass

    def test_ip_invalida_devuelve_none(self) -> None:
        pass

    def test_ipv6_se_conserva(self) -> None:
        pass

    def test_ipv4_mapeada_se_normaliza_a_ipv4(self) -> None:
        pass

    def test_fecha_iso_con_coma_en_fracciones(self) -> None:
        pass

    def test_fecha_iso_con_zona_se_convierte_a_hora_local(self) -> None:
        pass

    def test_fecha_syslog_extrae_mes_dia_y_hora(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()