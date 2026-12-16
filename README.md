<div align="center">

<img src="assets/Logo.png" alt="Logo" width="120">

# 📁 Administrador de Archivos Inteligente

**Ordena tu PC en una sola app de escritorio, sin miedo a romper nada.**
Organiza solo tu carpeta de Descargas, encuentra fotos repetidas, renombra en lote, une PDFs y más. Y si algo no te gusta: **Deshacer**.

[![Descargar](https://img.shields.io/github/v/release/MundoCode777/Organizador-de-Archivos-Flet-Python?label=Descargar%20para%20Windows&style=for-the-badge&logo=windows&logoColor=white&color=0078D6)](../../releases/latest)
[![Pruebas](https://img.shields.io/github/actions/workflow/status/MundoCode777/Organizador-de-Archivos-Flet-Python/pruebas.yml?branch=master&label=pruebas&style=for-the-badge&logo=github)](../../actions/workflows/pruebas.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flet](https://img.shields.io/badge/Flet-0.28-purple?style=for-the-badge)](https://flet.dev/)
[![License](https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge&logo=lock&logoColor=white)](./LICENSE)

[Descargar](#%EF%B8%8F-descarga-rápida-windows) · [Características](#-características) · [Instalación](#%EF%B8%8F-instalación-desde-el-código) · [Novedades](CHANGELOG.md) · [English](#-english)

<img src="docs/demo.gif" alt="Demostración de la app" width="820">

</div>

---

## 📸 Capturas

| Organizar archivos (modo claro) | Fotos parecidas (modo oscuro) |
|:---:|:---:|
| ![Organizar archivos](docs/organizar.png) | ![Fotos parecidas](docs/duplicados.png) |
| **Modo Vigilante** | **Historial con Deshacer** |
| ![Modo Vigilante](docs/vigilante.png) | ![Historial](docs/historial.png) |

---

## ⬇️ Descarga rápida (Windows)

1. Ve a **[Releases](../../releases/latest)** y descarga **`Instalar-Administrador-de-Archivos-vX.Y.Z.exe`**.
2. Ábrelo y pulsa *Siguiente* hasta terminar. **No necesitas instalar Python ni FFmpeg**: todo va incluido.
3. Búscala en el **Menú Inicio** (o en el Escritorio, si marcaste el acceso directo).

- No pide permisos de administrador (se instala para tu usuario; puedes elegir «para todos los usuarios»).
- Para **actualizar**, instala la versión nueva encima: tus ajustes e historial se conservan.
- Para **desinstalar**: *Configuración → Aplicaciones → Administrador de Archivos Inteligente*.

> Windows SmartScreen puede avisar porque el instalador no está firmado: pulsa *Más información → Ejecutar de todas formas*.

---

## ✨ Características

### 🆕 Lo que la hace diferente

| | |
|---|---|
| ↩️ **Deshacer todo** | Cada organización, renombrado o acción del Modo Vigilante queda en un **Historial**. Un clic y los archivos vuelven exactamente a donde estaban. |
| 👁️ **Modo Vigilante** | Vigila *Descargas* (y las carpetas que quieras) y organiza cada archivo nuevo en cuanto termina de descargarse. Sigue funcionando **en la bandeja del sistema** con la ventana cerrada, te **avisa con notificaciones** y puede **iniciarse con Windows**. |
| 🏷️ **Reglas por nombre** | «Si el nombre contiene *factura* → carpeta *Facturas*». Tienen prioridad sobre la extensión. |
| 📅 **Carpetas por fecha** | Opcional: `Fotos/2026/12`, `Documentos/2025/03`… |
| 🖼️ **Fotos parecidas** | No solo duplicados exactos: encuentra ráfagas, capturas repetidas y la misma foto redimensionada o recomprimida, con miniaturas. Sugiere conservar la de mejor calidad. |
| 🗑️ **Borrado seguro** | Los duplicados van a la **Papelera de reciclaje** y se pide confirmación. |
| 🛡️ **Nunca sobrescribe** | Si ya existe un archivo con el mismo nombre en el destino, se guarda como `nombre (1).ext`. |
| 🌙 **Modo oscuro** | Diseño moderno (Material 3) con modo claro y oscuro; recuerda tu elección y tu configuración. |

### 🧰 Todas las herramientas

| Herramienta | Qué hace |
|---|---|
| 🗂️ **Organizar** | Clasifica archivos en carpetas (Música, Fotos, Documentos, Videos, personalizadas o por reglas) y muestra cuánto ocupa cada tipo. |
| 👁️ **Vigilante** | Organiza automáticamente los archivos nuevos de una o varias carpetas. |
| 🧹 **Duplicados** | Archivos idénticos (SHA-256) o **fotos parecidas**; elige cuáles enviar a la papelera. |
| 🖼️ **Imágenes** | Redimensiona (px o %) o convierte entre PNG, JPEG, WebP, GIF y BMP por lotes. |
| ✏️ **Renombrar** | Prefijo, sufijo y numeración, con **vista previa en vivo**. |
| 📑 **PDFs** | Une varios PDFs en uno, eligiendo el orden. |
| 🎵 **Audio** | Extrae el audio de tus videos en MP3, WAV, FLAC o AAC. **FFmpeg incluido**, sin configurar nada. |
| 🕘 **Historial** | Todas las operaciones con su botón **Deshacer**. |

---

## 🛠️ Instalación desde el código

Requisitos: **Python 3.10 o superior** (probado con 3.12).

```bash
git clone https://github.com/MundoCode777/Organizador-de-Archivos-Flet-Python.git
cd Organizador-de-Archivos-Flet-Python
pip install -r requirements.txt
python main.py
```

`requirements.txt` ya incluye FFmpeg (paquete `imageio-ffmpeg`), así que el audio funciona sin tocar el PATH. Si tienes FFmpeg instalado en tu PC, la app usa el tuyo.

### 🧪 Pruebas

```bash
python -m pytest
```

### 📦 Crear el instalador

Necesitas [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`winget install JRSoftware.InnoSetup`).

```bash
pip install pyinstaller flet-cli==0.28.3 flet-desktop==0.28.3
python crear_exe.py               # dist/Instalar-Administrador-de-Archivos-vX.Y.Z.exe
python crear_exe.py --un-archivo  # opcional: un único .exe portable
```

Al publicar una etiqueta (`git tag v2.1.0 && git push origin v2.1.0`), **GitHub Actions** ejecuta las pruebas, genera el instalador y crea la Release automáticamente con las notas del [CHANGELOG](CHANGELOG.md).

---

## 📖 Cómo usar cada herramienta

<details>
<summary><b>🗂️ Organizar archivos</b></summary>

- **1. Elige la carpeta** que quieres ordenar.
- **2. Ajusta (opcional):**
  - Cambia los nombres de las carpetas (Música, Fotos, Documentos, Videos).
  - **Carpetas personalizadas:** nombre + extensiones (ej. `Comprimidos` → `zip, rar, 7z`).
  - **Reglas por nombre:** ej. si contiene `factura` → `Facturas`.
  - **Subcarpetas por año y mes.**
- **3. Organiza.** Verás cuánto espacio ocupa cada tipo de archivo.
- ¿No era lo que querías? **Deshacer última operación**.

Todo se guarda y lo usa también el Modo Vigilante.
</details>

<details>
<summary><b>👁️ Modo Vigilante</b></summary>

- Añade las carpetas a vigilar (por defecto *Descargas*).
- Activa el interruptor. En *Actividad* verás cada archivo que se organiza.
- Ignora las descargas a medias (`.crdownload`, `.part`, …) y espera a que terminen.
- **Segundo plano:**
  - *Notificaciones de Windows* al mover cada archivo.
  - *Al cerrar la ventana, seguir vigilando en la bandeja*: el icono junto al reloj tiene **Abrir · Pausar/Reanudar · Salir**.
  - *Activar la vigilancia al abrir la app.*
  - *Iniciar con Windows*: arranca minimizada y vigilando (se puede quitar cuando quieras).
- Todo lo que mueve se puede deshacer desde **Historial** (pausa la vigilancia antes).
</details>

<details>
<summary><b>🧹 Duplicados y fotos parecidas</b></summary>

- Elige la carpeta y el modo:
  - **Archivos idénticos:** compara el contenido exacto (SHA-256).
  - **Fotos parecidas:** compara cómo se *ven* las imágenes (hash perceptual). Ajusta la **sensibilidad** (3 = recomendada).
- El primero de cada grupo se conserva (en fotos, el de mayor resolución) y los demás se marcan.
- Revisa las casillas y pulsa **Enviar seleccionados a la papelera**.
</details>

<details>
<summary><b>🖼️ Imágenes</b></summary>

- Elige la carpeta con las imágenes y dónde guardar el resultado.
- **Redimensionar:** ancho, alto o porcentaje (basta con uno).
- **Convertir formato:** PNG, JPEG, WebP, GIF o BMP.
</details>

<details>
<summary><b>✏️ Renombrar</b></summary>

- Elige la carpeta, escribe prefijo, sufijo y número inicial: la vista previa se actualiza al instante.
- Pulsa **Renombrar**. Se puede deshacer desde *Historial*.
</details>

<details>
<summary><b>📑 PDFs</b></summary>

- **Añadir PDFs**, ordénalos con ↑ ↓ y escribe el nombre del PDF final.
- Se guarda en la carpeta del primer PDF.
</details>

<details>
<summary><b>🎵 Audio</b></summary>

- Elige la carpeta de videos, dónde guardar el audio, el formato y la calidad.
- FFmpeg viene incluido; la pantalla indica si usa el incluido o el de tu PC.
</details>

<details>
<summary><b>🕘 Historial</b></summary>

- Muestra las últimas 50 operaciones (organizar, renombrar y Modo Vigilante).
- **Deshacer** devuelve los archivos a su lugar y quita las carpetas que quedaron vacías.
- Si un archivo se movió o borró después, se omite y se te avisa; nunca se sobrescribe nada.
</details>

---

## 📂 Estructura del proyecto

```
.
├── main.py                       # Punto de entrada (solo arranca la app)
├── crear_exe.py                  # Genera la app y el instalador
├── instalador.iss                # Script del instalador (Inno Setup)
├── core/                         # Lógica de cada herramienta, sin interfaz
│   ├── config.py                 # Carpetas por defecto y rutas
│   ├── organizador_archivos.py   # Organizar por tipo, reglas y fecha
│   ├── vigilante.py              # Modo Vigilante (watchdog)
│   ├── historial.py              # Historial de operaciones y Deshacer
│   ├── buscador_duplicados.py    # Duplicados exactos (SHA-256) → Papelera
│   ├── duplicados_similares.py   # Fotos parecidas (dHash con Pillow)
│   ├── procesador_imagenes.py    # Redimensionar y convertir imágenes
│   ├── renombrador_archivos.py   # Renombrado masivo
│   ├── fusionador_pdfs.py        # Unir PDFs
│   ├── audio.py                  # Extracción de audio
│   ├── ffmpeg.py                 # Localiza FFmpeg automáticamente (o usa el incluido)
│   └── inicio_windows.py         # Iniciar con Windows
├── app/                          # Interfaz gráfica (Flet)
│   ├── app.py                    # Ventana, menú lateral, modo claro/oscuro, cierre a la bandeja
│   ├── tema.py                   # Colores y medidas (cambia COLOR_SEMILLA para recolorear todo)
│   ├── componentes.py            # Piezas reutilizables: tarjetas, selector de carpeta, estados…
│   ├── ajustes.py                # Preferencias que se guardan al cerrar
│   ├── bandeja.py                # Icono de la bandeja del sistema y notificaciones
│   └── vistas/                   # Una pantalla por archivo
├── tests/                        # Pruebas automáticas (pytest)
├── .github/workflows/            # Pruebas en cada push y Release automática
└── assets/                       # Logo e icono
```

¿Quieres añadir una herramienta? Crea su lógica en `core/`, su pantalla en `app/vistas/` (heredando de `Vista`) y regístrala en `app/vistas/__init__.py`.

Tus preferencias, el historial y el registro de actividad (`registro.log`) se guardan en `~/.administrador_archivos/`.

---

## 🌎 English

**Smart File Manager** is a Windows desktop app (Python + Flet) to keep your PC tidy, safely:

- ↩️ **Undo anything** – every organize/rename/watch action is logged and can be reverted with one click.
- 👁️ **Watch mode** – auto-organizes new files in Downloads (and any folders you add) as soon as they finish downloading. Keeps running in the **system tray**, shows **Windows notifications** and can **start with Windows**.
- 🏷️ **Filename rules** (e.g. "invoice" → *Invoices*) and optional **year/month subfolders**.
- 🖼️ **Similar photo finder** – near-duplicates (bursts, resized or recompressed copies) with thumbnails.
- 🗑️ **Safe delete** – duplicates go to the Recycle Bin; files are never overwritten.
- 🌙 Modern UI with **dark mode**. Plus batch image resize/convert, bulk renamer with live preview, PDF merger and audio extraction (**FFmpeg bundled**).

Download the **installer** (`Instalar-Administrador-de-Archivos-vX.Y.Z.exe`) from **[Releases](../../releases/latest)**: no admin rights, Python or FFmpeg needed. Or run from source:

```bash
pip install -r requirements.txt
python main.py
```

---

## 👥 Autores

Desarrollado por **SAVC16** y **MundoCode777**.

## 📄 Licencia

Este software es **privado y propietario**. Todos los derechos están reservados por SAVC16 y MundoCode777. Consulta el archivo [LICENSE](./LICENSE).

Para consultas sobre licencias o colaboraciones, contacta directamente con los desarrolladores.

<div align="center">

⭐ Si te resulta útil, ¡deja una estrella!

</div>
