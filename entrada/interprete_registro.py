from datetime import datetime, timedelta
import ipaddress
import re
from modelo.fallo_acceso import FalloAcceso


class InterpreteRegistro:
    def __init__(self) -> None:
        #acepta fecha iso (rsyslog moderno) o syslog clasico, y sshd o sshd-session
        self._patron_fallo = re.compile(
            r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:[.,]\d+)?(?:Z|[+-]\d{2}:\d{2})?"
            r"|[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})"
            r"\s+\S+\s+sshd(?:-session)?\[\d+\]:\s+"
            r"Failed (?:password|publickey|keyboard-interactive/pam) for "
            r"(?:invalid user )?(\S+)\s+from\s+([0-9A-Fa-f:.]+)"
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

        try:
            fecha_hora = self._extraer_fecha_hora(coincidencia.group(1))
            direccion = ipaddress.ip_address(coincidencia.group(3))
        except ValueError:
            return None

        #una ipv4 escrita como ::ffff:1.2.3.4 se normaliza a ipv4
        if direccion.version == 6 and direccion.ipv4_mapped is not None:
            direccion = direccion.ipv4_mapped

        return FalloAcceso(str(direccion), coincidencia.group(2), fecha_hora)

    def _extraer_fecha_hora(self, texto_fecha: str) -> datetime:
        if texto_fecha[0].isdigit():
            return self._fecha_iso(texto_fecha)
        return self._fecha_syslog(texto_fecha)

    def _fecha_iso(self, texto_fecha: str) -> datetime:
        texto = texto_fecha.replace(",", ".")
        if texto.endswith("Z"):
            texto = texto[:-1] + "+00:00"
        fecha = datetime.fromisoformat(texto)
        if fecha.tzinfo is not None:
            #pasa a hora local sin zona para comparar con datetime.now()
            fecha = fecha.astimezone().replace(tzinfo=None)
        return fecha

    def _fecha_syslog(self, texto_fecha: str) -> datetime:
        ahora = datetime.now()
        mes, dia, hora = texto_fecha.split()
        mes_num = self._meses[mes]
        try:
            fecha = datetime.strptime(f"{ahora.year}-{mes_num}-{dia} {hora}", "%Y-%m-%d %H:%M:%S")
        except ValueError:
            fecha = datetime.strptime(f"{ahora.year - 1}-{mes_num}-{dia} {hora}", "%Y-%m-%d %H:%M:%S")
        if fecha - ahora > timedelta(days=1):
            fecha = fecha.replace(year=ahora.year - 1)
        return fecha