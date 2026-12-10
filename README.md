# Escudo de Accesos 🛡️

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![nftables](https://img.shields.io/badge/nftables-00599C?style=for-the-badge&logo=linux&logoColor=white)
![OpenSSH](https://img.shields.io/badge/OpenSSH-2C3E50?style=for-the-badge&logo=openssh&logoColor=white)

Un servicio modular de defensa activa para servidores Linux construido con **Python** y **nftables**. Monitorea en tiempo real los registros de autenticación SSH, detecta ataques de fuerza bruta por ventana deslizante y bloquea automáticamente las direcciones IP maliciosas a nivel de kernel.

---

## ✨ Funcionalidades

🔍 **Monitoreo en tiempo real** — lectura incremental de logs de OpenSSH con soporte para marcas de tiempo ISO 8601 y Syslog, procesos sshd y sshd-session, y métodos password, publickey y keyboard-interactive

⏱️ **Detección por ventana deslizante** — contabiliza intentos fallidos por IP dentro de un intervalo configurable y aplica sanciones temporales automáticas

🧱 **Bloqueo nativo con nftables** — gestión de una tabla aislada en el kernel con conjuntos separados para direcciones IPv4 e IPv6, sin invocación de shell

🛡️ **Protección anti-autobloqueo** — excluye automáticamente la IP de la sesión SSH activa y permite definir listas blancas de IPs o subredes CIDR

🔄 **Tolerancia a rotación y reinicios** — soporta rotación de archivos de log (cambio de inodo y truncado), cierre limpio ante señales SIGINT/SIGTERM y restauración de bloqueos vigentes al reiniciar

📋 **Auditoría persistente** — historial cronológico en formato JSON Lines con registro de cada bloqueo y desbloqueo aplicado

🧪 **Modo simulación por defecto** — permite probar toda la detección y auditoría en memoria sin modificar las reglas del firewall del sistema

---

## 📊 Evidencia Visual

**1. Inicio del servicio en modo real con protección de subred**

![Ejecución del servicio en modo real](docs/captura_ejecucion.png)

**2. Bloqueo dinámico de la IP atacante en nftables**

![Conjuntos y reglas en nftables](docs/captura_nftables.png)

**3. Registro histórico de bloqueos y desbloqueos en JSON Lines**

![Historial de auditoría JSONL](docs/captura_auditoria.png)

---

## 🏗️ Arquitectura y estructura del proyecto

El código está organizado por capas desacopladas, separando la lectura de eventos, las reglas de negocio, el cortafuegos y la persistencia:

```text
Escudo-De-Accesos/
├── aplicacion/          # Orquestación del ciclo de monitoreo, bloqueo y desbloqueo
├── defensa/             # Interfaz de cortafuegos e implementaciones para nftables y simulación
├── dominio/             # Detector de amenazas, ventana deslizante y validación de redes protegidas
├── entrada/             # Lector incremental de logs con soporte de rotación y parser de eventos SSH
├── modelo/              # Estructuras inmutables para parámetros, fallos de acceso y sanciones
├── registro_historico/  # Auditoría persistente en formato JSON Lines y recuperación de estado
├── docs/                # Capturas de pantalla y evidencia de funcionamiento
├── tests/               # Suite de 76 pruebas unitarias organizadas por capa
└── main.py              # Punto de entrada CLI, validación de argumentos y manejo de señales
```

---

## 📋 Requisitos

- **Sistema operativo:** Linux (Debian, Ubuntu o cualquier distribución moderna con soporte de netfilter).
- **Python:** versión **3.10 o superior**. No requiere instalar dependencias externas ni entornos virtuales, ya que utiliza únicamente la biblioteca estándar de Python.
- **Cortafuegos:** paquete **nftables** instalado y activo (necesario únicamente para ejecutar el modo real).
- **Permisos:** privilegios de administrador (**root** o **sudo**) para leer /var/log/auth.log y aplicar reglas en nftables.

---

## 🚀 Instalación y uso

### 1. Clonar el repositorio

```bash
git clone [https://github.com/LauMancera/Escudo-De-Accesos.git](https://github.com/LauMancera/Escudo-De-Accesos.git)
cd Escudo-De-Accesos
```

### 2. Verificar que Python y nftables estén disponibles

```bash
python3 --version
nft --version
```

### 3. Ejecutar en modo simulación (sin modificar el firewall)

Por defecto el servicio arranca en modo simulación, ideal para validar la lectura de logs y la generación del historial sin alterar las reglas de red:

```bash
python3 main.py --registro /var/log/auth.log --fallos 5 --ventana 60 --duracion 300
```

### 4. Ejecutar en modo real con nftables

Para activar el bloqueo en el kernel agregá la bandera --real y definí tus IPs o subredes de confianza:

```bash
sudo python3 main.py --real --registro /var/log/auth.log --auditoria datos/auditoria.jsonl --fallos 5 --ventana 60 --duracion 300 --protegidas 127.0.0.1,::1,192.168.1.0/24
```

> La IP desde la que estés conectado por SSH se agrega automáticamente a la lista de exclusiones mediante la variable de entorno SSH_CONNECTION.

### 5. Parámetros disponibles

| Parámetro | Descripción | Valor por defecto |
| :--- | :--- | :--- |
| --registro | Ruta al archivo de logs de autenticación SSH | /var/log/auth.log |
| --auditoria | Ruta al archivo de historial persistente en formato JSONL | datos/auditoria.jsonl |
| --fallos | Intentos fallidos dentro de la ventana necesarios para sancionar | 5 |
| --ventana | Ventana de tiempo en segundos para contabilizar fallos | 60 |
| --duracion | Duración en segundos de cada bloqueo activo | 300 |
| --protegidas | IPs o redes CIDR excluidas de bloqueo, separadas por coma | 127.0.0.1,::1 |
| --real | Aplica reglas reales en el sistema mediante nftables | Desactivado (Simulación) |

### 6. Ejecutar las pruebas unitarias

```bash
python3 -m unittest discover -v
```

---

## 🤝 Contribuciones

Este es un proyecto de seguridad defensiva y aprendizaje. Si querés sugerir mejoras o reportar algún inconveniente, abrí un issue o un pull request en el repositorio.

---

## 📄 Licencia

MIT — libre para usar, modificar y distribuir.