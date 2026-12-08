from datetime import datetime
import json
from pathlib import Path
from modelo.sancion_red import SancionRed


class AuditorSanciones:
    def __init__(self, ruta_archivo: Path | str) -> None:
        self._ruta_archivo = Path(ruta_archivo)
        self._ruta_archivo.parent.mkdir(parents=True, exist_ok=True)

    def registrar_bloqueo(self, sancion: SancionRed) -> None:
        registro = {
            "evento": "BLOQUEO",
            "direccion_ip": sancion.direccion_ip,
            "motivo": sancion.motivo,
            "fecha_inicio": sancion.fecha_inicio.isoformat(),
            "fecha_expiracion": sancion.fecha_expiracion.isoformat(),
        }
        self._escribir_evento(registro)

    def registrar_desbloqueo(self, direccion_ip: str, fecha_hora: datetime) -> None:
        registro = {
            "evento": "DESBLOQUEO",
            "direccion_ip": direccion_ip,
            "fecha_hora": fecha_hora.isoformat(),
        }
        self._escribir_evento(registro)

    def cargar_bloqueos_activos(self, referencia_actual: datetime) -> list[SancionRed]:
        #reconstruye desde el historial los bloqueos que siguen vigentes
        if not self._ruta_archivo.exists():
            return []
        activos: dict[str, SancionRed] = {}
        with self._ruta_archivo.open("r", encoding="utf-8") as archivo:
            for linea in archivo:
                try:
                    evento = json.loads(linea)
                    ip = evento["direccion_ip"]
                    if evento["evento"] == "BLOQUEO":
                        activos[ip] = SancionRed(
                            direccion_ip=ip,
                            motivo=evento["motivo"],
                            fecha_inicio=datetime.fromisoformat(evento["fecha_inicio"]),
                            fecha_expiracion=datetime.fromisoformat(evento["fecha_expiracion"]),
                        )
                    elif evento["evento"] == "DESBLOQUEO":
                        activos.pop(ip, None)
                except (ValueError, KeyError, TypeError):
                    continue  #ignora lineas corruptas
        return [s for s in activos.values() if s.fecha_expiracion > referencia_actual]

    def _escribir_evento(self, evento: dict[str, str]) -> None:
        #formato json lines, anexa cada evento sin reescribir el archivo
        cadena = json.dumps(evento, ensure_ascii=False)
        with self._ruta_archivo.open("a", encoding="utf-8") as archivo:
            archivo.write(f"{cadena}\n")