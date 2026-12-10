# Escudo de Accesos 🛡️ | Defensa Activa y Bloqueo Automático SSH

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![nftables](https://img.shields.io/badge/nftables-00599C?style=for-the-badge&logo=linux&logoColor=white)
![OpenSSH](https://img.shields.io/badge/OpenSSH-2C3E50?style=for-the-badge&logo=openssh&logoColor=white)

> Servicio modular en Python para el monitoreo en tiempo real de autenticación SSH, detección de ataques de fuerza bruta y mitigación automática a nivel de kernel con `nftables`.

## 📌 Descripción General

**Escudo de Accesos** es una herramienta de defensa activa diseñada para entornos Linux que supervisa continuamente los registros de autenticación de OpenSSH (`/var/log/auth.log`), identifica patrones de intrusión mediante ventanas deslizantes de tiempo y bloquea dinámicamente las direcciones IP atacantes (IPv4 e IPv6) utilizando conjuntos (`sets`) de `nftables`.

El sistema cuenta con modo de simulación por defecto para pruebas seguras, protección automática de sesiones administrativas activas (`SSH_CONNECTION` y listas blancas CIDR), tolerancia a rotación de logs (`logrotate` y `copytruncate`), auditoría persistente en formato JSON Lines y recuperación automática de sanciones vigentes tras un reinicio del servicio.

## 📊 Evidencia Visual

<p align="center">
  <img src="docs/captura_ejecucion.png" width="32%" alt="Ejecución del Servicio" />
  <img src="docs/captura_nftables.png" width="32%" alt="Conjuntos en nftables" />
  <img src="docs/captura_auditoria.png" width="32%" alt="Auditoría JSONL" />
</p>

## 🏗️ Arquitectura y Componentes Principales

El proyecto sigue una arquitectura desacoplada por capas, separando la lógica de dominio de la entrada de logs y la ejecución sobre el cortafuegos del sistema operativo:

- **Ingesta y Análisis de Registros (`entrada/`):** Lectura incremental tipo `tail -f` (`FlujoRegistro`) con detección de rotación por cambio de inodo, truncado y líneas incompletas; análisis con expresiones regulares (`InterpreteRegistro`) compatible con marcas de tiempo ISO 8601 y Syslog clásico, procesos `sshd` / `sshd-session`, métodos `password`, `publickey` y `keyboard-interactive/pam`, y normalización de direcciones IPv4 mapeadas en IPv6 (`::ffff:x.x.x.x`).
- **Motor de Detección (`dominio/`):** Evaluación mediante colas de ventana deslizante por IP (`HistorialIntentos` y `DetectorAmenazas`) que contabiliza fallos dentro de un intervalo configurable, excluye direcciones o subredes protegidas y gestiona la expiración de cada sanción.
- **Defensa y Cortafuegos (`defensa/`):** Interfaz abstracta `Cortafuegos` con dos implementaciones: `CortafuegosSimulado` (entorno seguro en memoria) y `CortafuegosNftables` (gestión de tabla aislada `inet escudo_accesos` y conjuntos `ips_bloqueadas` / `ips_bloqueadas_v6` sin invocación de shell para evitar inyección de comandos).
- **Auditoría y Persistencia (`registro_historico/`):** Registro cronológico append-only en formato `.jsonl` (`AuditorSanciones`) que documenta cada evento de `BLOQUEO` y `DESBLOQUEO` y permite reconstruir las sanciones activas al reiniciar el servicio.
- **Orquestación y Modelos (`aplicacion/`, `modelo/`):** Ciclo principal de ejecución (`CoordinadorEscudo`) con cierre ordenado ante señales `SIGINT` y `SIGTERM`, respaldado por estructuras inmutables (`ParametrosServicio`, `FalloAcceso`, `SancionRed`).

## 📂 Estructura del Repositorio

Este repositorio contiene el código fuente del servicio, los modelos de dominio y la suite completa de pruebas unitarias:

- `📁 aplicacion/`: Orquestación del ciclo de monitoreo, bloqueo, desbloqueo y restauración de estado (`coordinador_escudo.py`).
- `📁 defensa/`: Abstracción del firewall e implementaciones para `nftables` y modo simulación (`cortafuegos_nftables.py`, `cortafuegos_simulado.py`).
- `📁 dominio/`: Reglas de detección, ventanas temporales y validación de redes protegidas (`detector_amenazas.py`, `historial_intentos.py`).
- `📁 entrada/`: Seguimiento de archivos de log con soporte de rotación y parser de eventos SSH (`flujo_registro.py`, `interprete_registro.py`).
- `📁 modelo/`: Dataclasses inmutables para parámetros, fallos de acceso y sanciones (`parametros_servicio.py`, `fallo_acceso.py`, `sancion_red.py`).
- `📁 registro_historico/`: Persistencia y recuperación de sanciones en JSON Lines (`auditor_sanciones.py`).
- `📁 tests/`: Suite de 76 pruebas unitarias organizadas por capa funcional.
- `📄 main.py`: Punto de entrada CLI, validación de argumentos y manejo de señales del sistema.

## 📖 Operación y Uso

### Requisitos
- Python **3.10** o superior (sin dependencias externas fuera de la biblioteca estándar).
- Sistema operativo Linux con **nftables** instalado y privilegios de administrador (`root` / `sudo`) para ejecutar el modo `--real`.

### Ejecución

**1. Modo Simulación (por defecto, sin modificar reglas del sistema):**
```bash
python3 main.py --registro /var/log/auth.log --fallos 5 --ventana 60 --duracion 300