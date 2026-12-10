from pathlib import Path
import os


class FlujoRegistro:
    def __init__(self, ruta_archivo: str | Path) -> None:
        self._ruta_archivo = Path(ruta_archivo)
        self._archivo = None
        self._inodo_actual: int | None = None

    def leer_lineas_nuevas(self) -> list[str]:
        if self._archivo is None:
            self._abrir_en_final()
        else:
            self._verificar_rotacion()

        if self._archivo is None:
            return []

        lineas: list[str] = []
        while True:
            posicion = self._archivo.tell()
            linea = self._archivo.readline()
            if not linea:
                break
            if not linea.endswith("\n"):
                #espera al proximo ciclo si la linea todavia no termino de escribirse
                self._archivo.seek(posicion)
                break
            lineas.append(linea.rstrip("\r\n"))
        return lineas

    def cerrar(self) -> None:
        if self._archivo is not None:
            self._archivo.close()
            self._archivo = None
            self._inodo_actual = None

    def _abrir_en_final(self) -> None:
        try:
            self._archivo = open(
                self._ruta_archivo, "r", encoding="utf-8", errors="replace"
            )
            self._inodo_actual = os.fstat(self._archivo.fileno()).st_ino
            #posiciona al final para ignorar eventos previos al arranque
            self._archivo.seek(0, 2)
        except FileNotFoundError:
            self._archivo = None
            self._inodo_actual = None

    def _verificar_rotacion(self) -> None:
        if self._archivo is None:
            return
        try:
            estado_disco = os.stat(self._ruta_archivo)
        except FileNotFoundError:
            return

        if self._inodo_actual != estado_disco.st_ino:
            self.cerrar()
            try:
                self._archivo = open(
                    self._ruta_archivo, "r", encoding="utf-8", errors="replace"
                )
                self._inodo_actual = os.fstat(self._archivo.fileno()).st_ino
            except FileNotFoundError:
                self._archivo = None
                self._inodo_actual = None
        elif estado_disco.st_size < self._archivo.tell():
            self._archivo.seek(0)