from defensa.cortafuegos import Cortafuegos


class CortafuegosSimulado(Cortafuegos):
    def __init__(self) -> None:
        self._ips_bloqueadas: set[str] = set()

    def preparar_entorno(self) -> None:
        self._ips_bloqueadas.clear()

    def bloquear_ip(self, direccion_ip: str) -> None:
        self._ips_bloqueadas.add(direccion_ip)

    def desbloquear_ip(self, direccion_ip: str) -> None:
        self._ips_bloqueadas.discard(direccion_ip)

    def esta_bloqueada(self, direccion_ip: str) -> bool:
        return direccion_ip in self._ips_bloqueadas