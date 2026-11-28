from dataclasses import dataclass

@dataclass(frozen=True)
class ParametrosServicio:
    ruta_registro: str
    fallos_maximos: int
    ventana_segundos: int
    duracion_sancion: int
    ips_protegidas: tuple[str, ...]
    modo_simulacion: bool