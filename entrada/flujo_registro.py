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
        self._archivo = open(
            self._ruta_archivo, "r", encoding="utf-8", errors="replace"
        )
        self._inodo_actual = os.fstat(self._archivo.fileno()).st_ino
        self._archivo.seek(0, 2) #mueve el cursor al final
        try:
            while True:
                linea = self._archivo.readline()
                if linea:
                    linea = linea.rstrip("\r\n") #limpio el archivo
                    yield linea
                else:
                    time.sleep(self._intervalo_espera)
                    self._verificar_rotacion()
        finally:
            if self._archivo is not None:
                self._archivo.close()
                self._archivo = None
                self._inodo_actual = None


    def _verificar_rotacion(self) -> None:
        try:
            inodo_disco=os.stat(self._ruta_archivo).st_ino
            if self._inodo_actual != inodo_disco:
                if self._archivo is not None:
                    self._archivo.close()
                self._archivo = open(
                    self._ruta_archivo, "r", encoding="utf-8", errors="replace"
                )
                self._inodo_actual = inodo_disco
        except FileNotFoundError:
            return