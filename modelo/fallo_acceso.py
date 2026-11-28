from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class FalloAcceso:
    direccion_ip: str
    usuario: str
    fecha_hora: datetime