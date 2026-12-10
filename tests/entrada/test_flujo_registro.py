import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from entrada.flujo_registro import FlujoRegistro


class TestFlujoRegistro(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self._ruta = Path(self._temp_dir.name) / "auth.log"
        self._flujo = FlujoRegistro(self._ruta)

    def tearDown(self) -> None:
        self._flujo.cerrar()
        self._temp_dir.cleanup()

    def _escribir(self, texto: str) -> None:
        with self._ruta.open("w", encoding="utf-8", newline="") as archivo:
            archivo.write(texto)

    def _agregar(self, texto: str) -> None:
        with self._ruta.open("a", encoding="utf-8", newline="") as archivo:
            archivo.write(texto)

    def test_archivo_inexistente_devuelve_lista_vacia(self) -> None:
        lineas = self._flujo.leer_lineas_nuevas()
        self.assertEqual(lineas, [])

    def test_al_abrir_ignora_el_contenido_previo(self) -> None:
        self._escribir("linea vieja 1\nlinea vieja 2\n")
        lineas = self._flujo.leer_lineas_nuevas()
        self.assertEqual(lineas, [])

    def test_devuelve_solo_las_lineas_nuevas(self) -> None:
        self._escribir("linea vieja\n")
        self._flujo.leer_lineas_nuevas()
        self._agregar("linea nueva 1\nlinea nueva 2\n")
        lineas = self._flujo.leer_lineas_nuevas()
        self.assertEqual(lineas, ["linea nueva 1", "linea nueva 2"])

    def test_quita_los_saltos_de_linea(self) -> None:
        self._escribir("")
        self._flujo.leer_lineas_nuevas()
        self._agregar("evento unix\nevento windows\r\n")
        lineas = self._flujo.leer_lineas_nuevas()
        self.assertEqual(lineas, ["evento unix", "evento windows"])

    def test_detecta_rotacion_y_lee_el_archivo_nuevo(self) -> None:
        self._escribir("linea 1\n")
        self._flujo.leer_lineas_nuevas()
        self._agregar("linea 2\n")
        with patch("os.stat") as mock_stat:
            mock_stat.return_value.st_ino = -1
            lineas = self._flujo.leer_lineas_nuevas()
        self.assertEqual(lineas, ["linea 1", "linea 2"])

    def test_cerrar_permite_volver_a_abrir(self) -> None:
        self._escribir("linea 1\n")
        self._flujo.leer_lineas_nuevas()
        self._flujo.cerrar()
        self._agregar("linea 2\n")
        lineas = self._flujo.leer_lineas_nuevas()
        self.assertEqual(lineas, [])

    def test_espera_salto_de_linea_antes_de_entregar_evento(self) -> None:
        self._escribir("")
        self._flujo.leer_lineas_nuevas()
        self._agregar("2026-01-12T10:15:30 srv sshd[1]: Failed password")
        self.assertEqual(self._flujo.leer_lineas_nuevas(), [])
        self._agregar(" for root from 203.0.113.5 port 22 ssh2\n")
        self.assertEqual(
            self._flujo.leer_lineas_nuevas(),
            ["2026-01-12T10:15:30 srv sshd[1]: Failed password for root from 203.0.113.5 port 22 ssh2"],
        )


if __name__ == "__main__":
    unittest.main()