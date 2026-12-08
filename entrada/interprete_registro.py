from datetime import datetime
import ipaddress
import re
from modelo.fallo_acceso import FalloAcceso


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
        coincidencia = self._patron_fallo.search(linea_cruda)
        if coincidencia is None:
            return None

        fecha_hora = self._extraer_fecha_hora(coincidencia.group(1))
        usuario = coincidencia.group(2)
        try:
            ip = str(ipaddress.IPv4Address(coincidencia.group(3)))
        except ValueError:
            return None

        return FalloAcceso(ip, usuario, fecha_hora)

    def _extraer_fecha_hora(self, texto_fecha: str) -> datetime:
        #syslog omite el año, se inyecta el año actual
        anio = datetime.now().year
        mes, dia, hora = texto_fecha.split()
        cadena_fecha = f"{anio}-{self._meses[mes]}-{dia} {hora}"
        return datetime.strptime(cadena_fecha, "%Y-%m-%d %H:%M:%S")