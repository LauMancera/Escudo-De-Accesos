import ipaddress
import subprocess
from defensa.cortafuegos import Cortafuegos


class CortafuegosNftables(Cortafuegos):
    def __init__( self, tabla: str = "escudo_accesos", conjunto: str = "ips_bloqueadas", cadena: str = "entrada", ) -> None:
        self._tabla = tabla
        self._conjunto = conjunto
        self._cadena = cadena

    def preparar_entorno(self) -> None:
        #aisla tabla y evita duplicar reglas
        self._ejecutar_nft(["add", "table", "inet", self._tabla])
        self._ejecutar_nft(["add", "set", "inet", self._tabla, self._conjunto, "{ type ipv4_addr; }"])
        self._ejecutar_nft(["add", "chain", "inet", self._tabla, self._cadena, "{ type filter hook input priority 0; policy accept; }"])
        self._ejecutar_nft(["flush", "chain", "inet", self._tabla, self._cadena])
        self._ejecutar_nft(["add", "rule", "inet", self._tabla, self._cadena, "ip", "saddr", f"@{self._conjunto}", "drop"])

    def bloquear_ip(self, direccion_ip: str) -> None:
        ip_valida = self._validar_ipv4(direccion_ip)
        self._ejecutar_nft(["add", "element", "inet", self._tabla, self._conjunto, f"{{ {ip_valida} }}"])


    def desbloquear_ip(self, direccion_ip: str) -> None:
        ip_valida = self._validar_ipv4(direccion_ip)
        self._ejecutar_nft(["delete", "element", "inet", self._tabla, self._conjunto, f"{{ {ip_valida} }}"])

    def _validar_ipv4(self, direccion_ip: str) -> str:
        return str(ipaddress.IPv4Address(direccion_ip))


    def _ejecutar_nft(self, argumentos: list[str]) -> None:
        #lista sin shell para evitar inyeccion
        comando = ["nft", *argumentos]
        try:
            subprocess.run(comando, check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as error:
            detalle = error.stderr.strip() or "error desconocido en nftables"
            raise RuntimeError(f"Fallo al ejecutar {' '.join(comando)}: {detalle}") from error