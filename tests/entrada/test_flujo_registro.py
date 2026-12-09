import os
import tempfile
import unittest
from pathlib import Path
from entrada.flujo_registro import FlujoRegistro


class TestFlujoRegistro(unittest.TestCase):
    def setUp(self) -> None:
        pass

    def tearDown(self) -> None:
        pass

    def _escribir(self, texto: str) -> None:
        pass

    def _agregar(self, texto: str) -> None:
        pass

    def test_archivo_inexistente_devuelve_lista_vacia(self) -> None:
        pass

    def test_al_abrir_ignora_el_contenido_previo(self) -> None:
        pass

    def test_devuelve_solo_las_lineas_nuevas(self) -> None:
        pass

    def test_quita_los_saltos_de_linea(self) -> None:
        pass

    def test_sin_lineas_nuevas_devuelve_lista_vacia(self) -> None:
        pass

    def test_lee_cada_linea_una_sola_vez(self) -> None:
        pass

    def test_detecta_rotacion_y_lee_el_archivo_nuevo(self) -> None:
        pass

    def test_cerrar_permite_volver_a_abrir(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()