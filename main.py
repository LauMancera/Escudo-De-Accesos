import argparse
import ipaddress
import os
import signal
from aplicacion.coordinador_escudo import CoordinadorEscudo
from defensa.cortafuegos import Cortafuegos
from defensa.cortafuegos_nftables import CortafuegosNftables
from defensa.cortafuegos_simulado import CortafuegosSimulado
from dominio.detector_amenazas import DetectorAmenazas
from entrada.flujo_registro import FlujoRegistro
from entrada.interprete_registro import InterpreteRegistro
from modelo.parametros_servicio import ParametrosServicio
from registro_historico.auditor_sanciones import AuditorSanciones


def _leer_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Monitor de accesos SSH y bloqueo automatico de IPs maliciosas."
    )
    parser.add_argument(
        "--registro",
        type=str,
        default="/var/log/auth.log",
        help="Ruta al archivo de log SSH."
    )
    parser.add_argument(
        "--auditoria",
        type=str,
        default="datos/auditoria.jsonl",
        help="Ruta del historial JSONL."
    )
    parser.add_argument(
        "--fallos",
        type=int,
        default=5,
        help="Intentos fallidos antes de sancionar."
    )
    parser.add_argument(
        "--ventana",
        type=int,
        default=60,
        help="Segundos de ventana para contar fallos."
    )
    parser.add_argument(
        "--duracion",
        type=int,
        default=300,
        help="Segundos que dura cada bloqueo."
    )
    parser.add_argument(
        "--protegidas",
        type=str,
        default="127.0.0.1,::1",
        help="IPs o redes protegidas separadas por coma (ej: 192.168.1.0/24)."
    )
    parser.add_argument(
        "--real",
        action="store_true",
        help="Aplica bloqueos reales con nftables."
    )
    return parser.parse_args()


def _leer_ips_protegidas(texto: str) -> tuple[str, ...]:
    entradas = [ip.strip() for ip in texto.split(",") if ip.strip()]
    #protege automaticamente la ip desde la que estas conectado por ssh
    conexion_ssh = os.environ.get("SSH_CONNECTION", "").split()
    if conexion_ssh:
        entradas.append(conexion_ssh[0])
    for entrada in entradas:
        try:
            ipaddress.ip_network(entrada, strict=False)
        except ValueError:
            raise SystemExit(f"IP o red protegida invalida: {entrada}")
    return tuple(dict.fromkeys(entradas))

def _construir_parametros(argumentos: argparse.Namespace) -> ParametrosServicio:
    if argumentos.fallos <= 0 or argumentos.ventana <= 0 or argumentos.duracion <= 0:
        raise SystemExit(
            "Los valores de --fallos, --ventana y --duracion deben ser mayores a 0."
        )
    ips_protegidas = _leer_ips_protegidas(argumentos.protegidas)
    return ParametrosServicio(
        ruta_registro = argumentos.registro,

        fallos_maximos = argumentos.fallos,

        ventana_segundos = argumentos.ventana,

        duracion_sancion = argumentos.duracion,

        ips_protegidas = ips_protegidas,

        modo_simulacion = not argumentos.real,
    )


def _advertir_si_falta_proteccion(parametros: ParametrosServicio) -> None:
    solo_local = all(
        ipaddress.ip_network(entrada, strict=False).is_loopback
        for entrada in parametros.ips_protegidas
    )
    if not parametros.modo_simulacion and solo_local:
        print(
            "ADVERTENCIA: solo esta protegida la IP local. "
            "Agrega tu IP con --protegidas para no bloquearte a ti mismo."
        )


def _construir_coordinador(parametros: ParametrosServicio, ruta_auditoria: str) -> CoordinadorEscudo:
    flujo = FlujoRegistro(parametros.ruta_registro)
    interprete = InterpreteRegistro()
    detector = DetectorAmenazas(parametros)
    cortafuegos: Cortafuegos = (
        CortafuegosSimulado() if parametros.modo_simulacion else CortafuegosNftables()
    )
    auditor = AuditorSanciones(ruta_auditoria)
    return CoordinadorEscudo(flujo, interprete, detector, cortafuegos, auditor)


def _detener_por_senal(_senal: int, _marco: object) -> None:
    raise KeyboardInterrupt

def main() -> None:
    argumentos = _leer_argumentos()

    parametros = _construir_parametros(argumentos)
    _advertir_si_falta_proteccion(parametros)

    coordinador = _construir_coordinador(parametros, argumentos.auditoria)
    modo = "SIMULACION" if parametros.modo_simulacion else "REAL (nftables)"
    print(f"Escudo de Accesos iniciado [{modo}] - Vigilando: {parametros.ruta_registro}")
    signal.signal(signal.SIGTERM, _detener_por_senal)
    try:
        coordinador.ejecutar_bucle()
    except RuntimeError as error:
        print(f"Error de ejecucion: {error}")


if __name__ == "__main__":
    main()