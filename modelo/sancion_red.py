from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SancionRed:
    direccion_ip: str
    motivo: str
    fecha_inicio: datetime
    fecha_expiracion: datetime