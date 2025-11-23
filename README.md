<!-- README profesional en Markdown con estructura clara y elementos visuales -->

# Doña Rosa — Sistema Integral de Gestión Comercial

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/status-active-brightgreen)]()

<p align="center">
  <!-- Coloca tu logo en assets/images/logo.png -->
  <img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS8MIO_5GeJgGElbuEi_zfCcZWYIUFC2GvCUg&s" alt="Doña Rosa logo" width="180" />
</p>

## Descripción

Doña Rosa es una aplicación de escritorio escrita en Python orientada a la gestión completa de bodegas y pequeños comercios. Centraliza inventario, ventas, compras, proveedores, trabajadores y generación de reportes, y facilita tareas como respaldos y restauración de datos.

## Características principales

- Gestión de inventario con alertas de stock
- Registro de ventas y generación de tickets
- Gestión de compras y proveedores
- Control de usuarios y roles (login/autenticación)
- Exportación y backups automatizados

## Tecnologías

| Componente | Tecnología |
|---:|:---|
| Lenguaje | Python 3.8+ (recomendado 3.10/3.11) |
| Base de datos | MySQL (opcional) / almacenamiento local |
| UI | Tkinter / ttk (estructura modular en `ui/`) |

## Capturas

> Añade capturas en `assets/icons/images/` y referencia aquí: 

![Captura principal](assets/icons/images/BODEGA.jpg)

> Si no tienes imágenes aún, puedo crear placeholders o ayudarte a generar capturas locales.

---

## Índice

- [Requisitos](#requisitos)
- [Instalación y ejecución](#instalaci%C3%B3n-y-ejecuci%C3%B3n)
- [Configuración](#configuraci%C3%B3n)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Desarrollo y pruebas](#desarrollo-y-pruebas)
- [Contribuir](#contribuir)
- [Licencia y contacto](#licencia-y-contacto)

---

## Requisitos

- Python 3.8 o superior (3.10/3.11 recomendado)
- Paquetes listados en `requirements.txt`
- MySQL (opcional para despliegues en servidor)

## Instalación y ejecución

Estos comandos están pensados para Windows PowerShell (ajusta rutas según tu entorno):

```powershell
# Activar entorno virtual (si existe)
& "C:/Users/jose/Desktop/PROYECTOS GIT/Sistema-Integral-de-Gesti-n-Comercial/.venv/Scripts/Activate.ps1"

# Instalar dependencias
python -m pip install -r requirements.txt

# Inicializar base de datos y seeds (si aplica)
python scripts/setup_mysql_and_seeds.py

# Ejecutar la aplicación
python main.py
```

Linux / macOS (bash):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

### Notas de ejecución

- Si el proyecto usa archivos `.env`, revisa `config/environment.py` o crea un `.env` con las variables de la sección de configuración.
- Si aparecieran errores de dependencias, ejecuta `python -m pip install --upgrade pip` y vuelve a instalar.

## Configuración

Variables de ejemplo para `.env` o `config/environment.py`:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASS=secret
# Doña Rosa — Sistema Integral de Gestión Comercial

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/status-active-brightgreen)]()

<p align="center">
	<!-- Si tienes un logo, colócalo en `assets/icons/images/logo.png` -->
	<img src="assets/icons/images/logo.png" alt="Doña Rosa logo" width="180" />
</p>

## Resumen

Doña Rosa es una aplicación de escritorio desarrollada en Python para la gestión integral de bodegas y comercios minoristas. Ofrece módulos para inventario, ventas (con tickets), compras, proveedores, trabajadores, reportes y utilidades de respaldo/restauración.

### Objetivo

Facilitar las operaciones diarias, reducir pérdidas por rotura de stock y gestionar la información comercial y administrativa desde una interfaz sencilla y modular.

## Badges y estado

- **Lenguaje:** Python 3.8+ (recomendado 3.10/3.11)
- **Estado:** Activo / En desarrollo
- **Licencia:** Revisar `LICENSE`

---

## Contenido profesional añadido

- Documentación estructurada (instalación, configuración, uso, despliegue).
- Guía de desarrollo (entorno, pruebas, linting).
- Sección de empaquetado y creación de instalador (`build/installer.iss` existe).
- Guía de contribución y checklist de PR.
- Sección de seguridad y buenas prácticas.

---

## Índice

1. [Requisitos](#requisitos)
2. [Instalación y ejecución](#instalaci%C3%B3n-y-ejecuci%C3%B3n)
3. [Configuración](#configuraci%C3%B3n)
4. [Inicialización de la base de datos](#inicializaci%C3%B3n-de-la-base-de-datos)
5. [Uso rápido](#uso-r%C3%A1pido)
6. [Estructura del proyecto](#estructura-del-proyecto)
7. [Desarrollo y pruebas](#desarrollo-y-pruebas)
8. [Empaquetado y distribución](#empaquetado-y-distribuci%C3%B3n)
9. [Seguridad](#seguridad)
10. [Contribuir](#contribuir)
11. [FAQ y troubleshooting](#faq-y-troubleshooting)
12. [Licencia y contacto](#licencia-y-contacto)

---

## Requisitos

- Python 3.8+ (3.10/3.11 recomendado)
- `pip` (última versión recomendada)
- MySQL (opcional: para despliegues centrales)
- Windows / macOS / Linux (la app es multiplataforma; instrucciones centradas en Windows)

## Instalación y ejecución

Sigue estos pasos desde la raíz del proyecto.

Windows (PowerShell):

```powershell
# 1) Activar entorno virtual (si existe)
& "C:/Users/jose/Desktop/PROYECTOS GIT/Sistema-Integral-de-Gesti-n-Comercial/.venv/Scripts/Activate.ps1"

# 2) Actualizar pip e instalar dependencias
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 3) (Opcional) Inicializar base de datos y seeds
python scripts/setup_mysql_and_seeds.py

# 4) Ejecutar la aplicación
python main.py
```

Linux / macOS (bash):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/setup_mysql_and_seeds.py
python main.py
```

### Ejecutar en modo debug

Si `config/settings.py` contempla una variable `DEBUG`, actívala para logging detallado. También puedes ejecutar con:

```powershell
python main.py --debug
```

Si tu proyecto no maneja argumentos, revisa `app/app_context.py` o `main.py` para opciones disponibles.

---

## Configuración

Crea un archivo `.env` en la raíz (o ajusta `config/environment.py`) con las variables necesarias:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASS=secret
DB_NAME=dona_rosa
DEBUG=True
SECRET_KEY=clave_segura
```

Revisa `config/settings.py` para rutas relativas, backends soportados y opciones de logging.

## Inicialización de la base de datos

- Si usas MySQL: asegúrate de crear la base de datos y el usuario antes de ejecutar `scripts/setup_mysql_and_seeds.py`.
- El script `scripts/seed_data.py` contiene datos de ejemplo y usuarios iniciales (revisa `data/seeds/`).
- Si mantienes SQLite/local, revisa `config/database.py` para el path de archivo.

---

## Uso rápido

1. Ejecuta la app: `python main.py`.
2. En pantalla de login usa el usuario seed (ver `data/seeds/seed_data.py` o `scripts/seed_data.py`).
3. Navega a `Módulos → Inventario` para gestionar productos y stock.
4. Registra ventas en `Procesos → Venta` y genera tickets.

Comandos útiles (scripts incluidos):

- `scripts/test_mysql_connection.py` — verifica conexión a la base de datos.
- `scripts/setup_mysql_and_seeds.py` — crea tablas y carga datos iniciales.

---

## Estructura del proyecto (detalle)

```
.
├── app/                    # Inicialización, router y contexto
├── assets/                 # Imágenes, iconos y recursos estáticos
├── config/                 # Settings, environment y database adapters
├── core/                   # Seguridad, auth, logging y utilidades
├── data/                   # Backups, logs y seeds
├── models/                 # Modelos del dominio
├── modules/                # Vistas agrupadas por funcionalidad
├── services/               # Lógica de negocio y operaciones
├── scripts/                # Scripts de instalación y utilidades
├── ui/                     # Componentes de interfaz y estilos
├── build/                  # Scripts y configuraciones de empaquetado
├── requirements.txt
└── main.py                 # Launcher de la aplicación
```

Cada módulo en `modules/` contiene una vista principal y posibles subcomponentes. Revisa `ui/components` para elementos reutilizables.

---

## Desarrollo y pruebas

- Instala `pre-commit` y linters (opcional):

```powershell
python -m pip install pre-commit black flake8 isort
pre-commit install
```

- Ejecuta tests con `pytest` (si están disponibles):

```powershell
python -m pip install pytest
pytest -q
```

- Formatea con `black` y organiza imports con `isort` antes de commitear.

---

## Empaquetado y distribución

Hay archivos para construcción de instaladores en `build/installer.iss`. Para generar un instalador en Windows puedes usar Inno Setup con el archivo `build/installer.iss`.

Ejemplo rápido (Windows):

1. Empaqueta la aplicación con PyInstaller (si corresponde): `pyinstaller --onefile main.py`.
2. Usa Inno Setup para crear un instalador a partir del ejecutable y assets.

Revisa `build.ps1` que ya existe para pasos automatizados en PowerShell.

---

## Seguridad

- Nunca incluyas credenciales en el repositorio. Usa `.env` o variables de entorno.
- Asegura backups y acceso a la base de datos con credenciales de mínimo privilegio.
- Valida entradas de usuario y evita ejecutar comandos del sistema con entradas sin sanitizar.

Si quieres, puedo agregar una sección detallada de mitigaciones (XSS/SQLi, cifrado de secrets, rotación de claves).

---

## Contribuir

Guía rápida para colaboradores:

1. Fork → crea una rama: `feature/descripcion` o `fix/descripcion`.
2. Implementa cambios y añade tests cuando aplique.
3. Ejecuta linters y formateadores.
4. Abre PR con descripción clara, cambios y pasos para probar.

PR checklist (sugerido):

- [ ] Tests añadidos o actualizados
- [ ] Documentación actualizada si aplica
- [ ] Código formateado (`black`) y liberado de warnings (`flake8`)

---

## FAQ y troubleshooting

Q: La app no arranca y veo error de dependencias.

A: Actualiza pip y reinstala `requirements.txt`. Si el error persiste, revisa `core/logger.py` para la traza y comparte el error.

Q: Error de conexión a MySQL.

A: Verifica `config/environment.py` y prueba `python scripts/test_mysql_connection.py`.

Si quieres, puedo añadir una sección más extensa de troubleshooting con errores comunes y soluciones.

---

## Licencia y contacto

Revisa `LICENSE` en la raíz del repositorio. Mantenedor: **Ezer Zúñiga** — crea un issue para soporte o mejoras.

---

¿Qué deseas que haga ahora?

- `commit`: Hacer commit directo en `main` con mensaje `docs: README profesional (español)`.
- `branch`: Crear `docs/readme-profesional` y commitear allí.
- `badges`: Añadir badges automáticos (CI, coverage) y placeholders de imágenes.
- `short`: Generar `README_short.md` con resumen para vista pública.
- `run`: Ejecutar la app localmente para verificar arranque y tomar capturas (autorización necesaria).
