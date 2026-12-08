import ipaddress
import subprocess
from defensa.cortafuegos import Cortafuegos


class CortafuegosNftables(Cortafuegos):
    def __init__(
        self,
        tabla: str = "escudo_accesos",
        conjunto_v4: str = "ips_bloqueadas",
        conjunto_v6: str = "ips_bloqueadas_v6",
        cadena: str = "entrada",
    ) -> None:
        self._tabla = tabla
        self._conjunto_v4 = conjunto_v4
        self._conjunto_v6 = conjunto_v6
        self._cadena = cadena

    def preparar_entorno(self) -> None:
        #aisla tabla y evita duplicar reglas, vacia los conjuntos para no dejar bloqueos huerfanos
        self._ejecutar_nft(["add", "table", "inet", self._tabla])
        self._ejecutar_nft(["add", "set", "inet", self._tabla, self._conjunto_v4, "{ type ipv4_addr; }"])
        self._ejecutar_nft(["add", "set", "inet", self._tabla, self._conjunto_v6, "{ type ipv6_addr; }"])
        self._ejecutar_nft(["add", "chain", "inet", self._tabla, self._cadena, "{ type filter hook input priority 0; policy accept; }"])
        self._ejecutar_nft(["flush", "chain", "inet", self._tabla, self._cadena])
        self._ejecutar_nft(["flush", "set", "inet", self._tabla, self._conjunto_v4])
        self._ejecutar_nft(["flush", "set", "inet", self._tabla, self._conjunto_v6])
        self._ejecutar_nft(["add", "rule", "inet", self._tabla, self._cadena, "ip", "saddr", f"@{self._conjunto_v4}", "drop"])
        self._ejecutar_nft(["add", "rule", "inet", self._tabla, self._cadena, "ip6", "saddr", f"@{self._conjunto_v6}", "drop"])

    def bloquear_ip(self, direccion_ip: str) -> None:
        ip_valida, conjunto = self._resolver(direccion_ip)
        self._ejecutar_nft(["add", "element", "inet", self._tabla, conjunto, f"{{ {ip_valida} }}"])

    def desbloquear_ip(self, direccion_ip: str) -> None:
        ip_valida, conjunto = self._resolver(direccion_ip)
        self._ejecutar_nft(["delete", "element", "inet", self._tabla, conjunto, f"{{ {ip_valida} }}"])

    def _resolver(self, direccion_ip: str) -> tuple[str, str]:
        #valida la ip y elige el conjunto segun ipv4 o ipv6
        direccion = ipaddress.ip_address(direccion_ip)
        conjunto = self._conjunto_v4 if direccion.version == 4 else self._conjunto_v6
        return str(direccion), conjunto

    def _ejecutar_nft(self, argumentos: list[str]) -> None:
        #lista sin shell para evitar inyeccion
        comando = ["nft", *argumentos]
        try:
            subprocess.run(comando, check=True, capture_output=True, text=True)
        except FileNotFoundError as error:
            raise RuntimeError("No se encontró el comando 'nft'. Instala nftables.") from error
        except subprocess.CalledProcessError as error:
            detalle = error.stderr.strip() or "error desconocido en nftables"
            raise RuntimeError(f"Fallo al ejecutar {' '.join(comando)}: {detalle}") from error