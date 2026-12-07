from datetime import datetime
import json
from pathlib import Path
from modelo.sancion_red import SancionRed


class AuditorSanciones:
    def __init__(self, ruta_archivo: Path | str) -> None:
        self._ruta_archivo = Path(ruta_archivo)
        self._ruta_archivo.parent.mkdir(parents=True, exist_ok=True)

    def registrar_bloqueo(self, sancion: SancionRed) -> None:
        pass

    def registrar_desbloqueo(self, direccion_ip: str, fecha_hora: datetime) -> None:
        pass

    def _escribir_evento(self, evento: dict[str, str]) -> None:
        pass