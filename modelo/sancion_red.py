from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SancionRed:
    direccion_ip: str
    inicio: datetime
    vencimiento: datetime
    motivo: str