from abc import ABC, abstractmethod


class Cortafuegos(ABC):
    @abstractmethod
    def preparar_entorno(self) -> None:
        pass

    @abstractmethod
    def bloquear_ip(self, direccion_ip: str) -> None:
        pass

    @abstractmethod
    def desbloquear_ip(self, direccion_ip: str) -> None:
        pass