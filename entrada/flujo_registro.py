from collections.abc import Iterator
from pathlib import Path
import os
import time


class FlujoRegistro:
    def __init__(self, ruta_archivo: str, intervalo_espera: float = 0.2) -> None:
        self._ruta_archivo = Path(ruta_archivo)
        self._intervalo_espera = intervalo_espera
        self._archivo = None
        self._inodo_actual: int | None = None

    def leer_lineas_nuevas(self) -> Iterator[str]:
        
    def _verificar_rotacion(self) -> None:
        