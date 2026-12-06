from datetime import datetime
import re
from modelos.fallo_acceso import FalloAcceso


class InterpreteRegistro:
    def __init__(self) -> None:
        self._patron_fallo = re.compile(
            r"^([A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+\S+\s+sshd\[\d+\]:\s+"
            r"Failed password for (?:invalid user )?(\S+)\s+from\s+(\d{1,3}(?:\.\d{1,3}){3})"
        )
        self._meses = {
            "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
            "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
            "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12",
        }
    def extraer_fallo(self, linea_cruda: str) -> FalloAcceso | None:
        

    def _extraer_fecha_hora(self, texto_fecha: str) -> datetime:
        