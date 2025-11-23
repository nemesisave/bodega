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

![Captura principal](assets/icons/images/screenshot_main.png)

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
DB_NAME=doña_rosa
DEBUG=True
SECRET_KEY=clave_secreta
```

Revisa `config/settings.py` y `config/database.py` para personalizar adaptadores y rutas de datos.

## Estructura del proyecto

Estructura resumida del repositorio (extracto):

```
.
├── app/
│   ├── app_context.py
│   ├── controller.py
│   └── router.py
├── config/
│   ├── database.py
│   ├── environment.py
│   └── settings.py
├── core/
│   ├── auth.py
│   ├── security.py
│   └── logger.py
├── modules/
│   ├── inicio/
│   ├── inventario/
│   └── procesos/
├── models/
├── services/
├── ui/
│   ├── components/
│   └── login/
├── scripts/
└── requirements.txt
```

## Desarrollo y pruebas

- Usa un entorno virtual para desarrollo.
- Activa el logging con `core/logger.py` para depuración.
- Para pruebas unitarias instala `pytest` y añade tests en una carpeta `tests/`.

## Contribuir

1. Fork del repositorio.
2. Crea una rama: `feature/<descripción>` o `fix/<descripción>`.
3. Añade tests y documentación para cambios relevantes.
4. Envía un Pull Request describiendo los cambios y pasos para reproducir.

## Licencia y contacto

Revisa `LICENSE` para detalles legales. Para soporte técnico abre un issue en GitHub o contacta al mantenedor: **Ezer Zúñiga**.

---

¿Quieres que realice alguna de las acciones siguientes?

- Hacer commit de este `README.md` en la rama `main` con el mensaje: `docs: README profesional (español)`.
- Crear una rama `docs/readme-profesional` y commitear los cambios.
- Añadir badges adicionales (build, coverage) y capturas de pantalla reales.
- Generar un `README_short.md` resumido para la vista pública.

Responde con `commit`, `branch`, `badges`, `short` o `run` (para que ejecute la app localmente y capture pantallas si lo autorizas).

# do-a-rosa-management-system
Sistema de gestión para la bodega “Doña Rosa”, diseñado para controlar inventario, registrar ventas, generar reportes y administrar productos de forma rápida y eficiente. Desarrollado en Python.

## Nueva estructura implementada

doña-rosa-bodega/
	- `src/`
		- `core/` (config, database, security, utils)
		- `ui/`
			- `login/` (`login_view.py`)
			- `main/` (`main_window.py`, `menu_config.py`)
			- `components/` (`styles.py`)
		- `modules/` (stubs para `inventario`, `usuarios`, etc.)
		- `app.py` (entrypoint del paquete)
	- `data/` (base de datos `bodega.db`, `usuarios_bodega.json`)
	- `assets/`
	- `run.py` (launcher raíz)

## Cómo ejecutar

1. (Opcional) Crear y activar un entorno virtual.
2. Instalar dependencias (solo si las necesitas, p.ej. `matplotlib`):

```powershell
python -m pip install matplotlib
```

3. Ejecutar la app desde la raíz:

```powershell
python run.py
```

Notas:
- He reutilizado tu código existente: la lógica de login y la interfaz principal están copiadas a `src/ui/*` y adaptadas para usar rutas centrales en `src/core/config.py`.
- No eliminé los archivos originales en la raíz; si quieres que borre los archivos raíz antiguos (para evitar duplicados) lo hago en la siguiente iteración.

Si quieres que complete más componentes (por ejemplo, todas las vistas en `src/ui/views_*`, separar componentes `buttons/dialogs/tables` o mover `assets/` dentro de `src/`), dime y lo hago. También puedo ejecutar la app aquí para comprobar arranque (necesito confirmación para abrir ventanas en tu máquina).

## Mejoras UI/UX aplicadas

- **Tema centralizado:** se agregó `ui/styles/theme.py` que unifica paleta, tipografías y estilos ttk.
- **Responsividad básica:** el tema escala fuentes según tamaño de ventana y las vistas usan reglas para centrado y tamaños máximos.
- **Consistencia de componentes:** los botones, tablas y modales usan estilos ttk homogéneos para apariencia profesional.

Cómo probar:

```powershell
# Activar entorno virtual si usas uno
& ".\.venv\Scripts\Activate.ps1"
python main.py
```

Si quieres que aplique un rediseño visual más agresivo (íconos vectoriales, paleta alternativa, modo oscuro automático o layout flotante), indícame el objetivo visual y lo implemento.
