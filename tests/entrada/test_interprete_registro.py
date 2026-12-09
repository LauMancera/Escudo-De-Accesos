import unittest
from datetime import datetime, timezone
from entrada.interprete_registro import InterpreteRegistro


class TestInterpreteRegistro(unittest.TestCase):
    def setUp(self) -> None:
        self._interprete = InterpreteRegistro()

    def _crear_linea(
        self,
        fecha: str = "2026-01-12T10:15:30",
        proceso: str = "sshd[1234]",
        mensaje: str = "Failed password for root from 203.0.113.5 port 22 ssh2",
    ) -> str:
        return f"{fecha} servidor {proceso}: {mensaje}"

    def test_linea_iso_valida_devuelve_fallo(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea())
        self.assertEqual(fallo.direccion_ip,"203.0.113.5")
        self.assertEqual(fallo.fecha_hora, datetime(2026, 1, 12, 10, 15, 30))
        self.assertEqual(fallo.usuario, "root")
    def test_usuario_invalido_extrae_el_nombre(self) -> None:
        fallo = self._interprete.extraer_fallo(
            self._crear_linea(mensaje="Failed password for invalid user admin from 203.0.113.5 port 22 ssh2"))
        self.assertEqual(fallo.usuario, "admin")

    def test_acepta_proceso_sshd_session(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea(proceso="sshd-session[1234]"))
        self.assertIsNotNone(fallo)

    def test_acepta_metodo_publickey(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea(
            mensaje="Failed publickey for root from 203.0.113.5 port 22 ssh2"
        ))
        self.assertIsNotNone(fallo)
        self.assertEqual(fallo.direccion_ip, "203.0.113.5")

    def test_acepta_metodo_keyboard_interactive(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea(
            mensaje="Failed keyboard-interactive/pam for root from 203.0.113.5 port 22 ssh2"
        ))
        self.assertIsNotNone(fallo)
        self.assertEqual(fallo.direccion_ip, "203.0.113.5")

    def test_login_exitoso_devuelve_none(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea(
            mensaje="Accepted password for root from 203.0.113.5 port 22 ssh2"))
        self.assertIsNone(fallo)

    def test_ip_invalida_devuelve_none(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea(
            mensaje="Failed password for root from 999.1.1.1 port 22 ssh2"))
        self.assertIsNone(fallo)

    def test_ipv6_se_conserva(self) -> None:
        fallo = self._interprete.extraer_fallo(
            self._crear_linea(mensaje="Failed password for root from 2001:db8::1 port 22 ssh2"))
        self.assertEqual(fallo.direccion_ip, "2001:db8::1")

    def test_ipv4_mapeada_se_normaliza_a_ipv4(self) -> None:
        fallo = self._interprete.extraer_fallo(
            self._crear_linea(mensaje="Failed password for root from ::ffff:203.0.113.5 port 22 ssh2"))
        self.assertEqual(fallo.direccion_ip, "203.0.113.5")

    def test_fecha_iso_con_coma_en_fracciones(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea(fecha="2026-01-12T10:15:30,123"))
        self.assertEqual(fallo.fecha_hora, datetime(2026, 1, 12, 10, 15, 30, 123000))

    def test_fecha_iso_con_zona_se_convierte_a_hora_local(self) -> None:
        fallo_utc = self._interprete.extraer_fallo(self._crear_linea(fecha="2026-01-12T10:15:30Z"))
        fallo_otra_zona = self._interprete.extraer_fallo(self._crear_linea(fecha="2026-01-12T07:15:30-03:00"))
        self.assertEqual(fallo_utc.fecha_hora, fallo_otra_zona.fecha_hora)
    def test_fecha_syslog_extrae_mes_dia_y_hora(self) -> None:
        fallo = self._interprete.extraer_fallo(self._crear_linea(fecha="Jan 12 10:15:30"))
        self.assertEqual(fallo.fecha_hora.month,1)
        self.assertEqual(fallo.fecha_hora.day,12)
        self.assertEqual(fallo.fecha_hora.hour,10)


if __name__ == "__main__":
    unittest.main()