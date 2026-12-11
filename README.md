<div align="center">

<img src="assets/Logo.png" alt="Logo" width="120">

# 📁 Administrador de Archivos Inteligente

**Ordena tu PC en una sola app de escritorio, sin miedo a romper nada.**
Organiza automáticamente tu carpeta de Descargas, encuentra fotos repetidas, renombra en lote, une PDFs y más. Y si algo no te gusta: **Deshacer**.

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flet](https://img.shields.io/badge/Flet-UI-purple?style=for-the-badge)](https://flet.dev/)
[![Windows](https://img.shields.io/badge/Windows-.exe-0078D6?style=for-the-badge&logo=windows&logoColor=white)](../../releases)
[![License](https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge&logo=lock&logoColor=white)](./LICENSE)

[Descargar](#-descarga-rápida-windows) · [Características](#-características) · [Instalación](#%EF%B8%8F-instalación-desde-el-código) · [English](#-english)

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

¿No quieres instalar Python? Descarga el ejecutable desde la sección **[Releases](../../releases)**, ábrelo y listo.

---

## ✨ Características

### 🆕 Lo que la hace diferente

| | |
|---|---|
| ↩️ **Deshacer todo** | Cada organización, renombrado o acción del Modo Vigilante queda en un **Historial**. Un clic y los archivos vuelven exactamente a donde estaban. |
| 👁️ **Modo Vigilante** | Activa la vigilancia sobre *Descargas* (o cualquier carpeta) y cada archivo nuevo se organiza solo, en cuanto termina de descargarse. |
| 🖼️ **Fotos parecidas** | No solo duplicados exactos: encuentra ráfagas, capturas repetidas y la misma foto redimensionada o recomprimida, con miniaturas para comparar. Sugiere conservar la de mejor calidad. |
| 🗑️ **Borrado seguro** | Los duplicados se envían a la **Papelera de reciclaje**, nunca se borran para siempre. |
| 🛡️ **Nunca sobrescribe** | Si ya existe un archivo con el mismo nombre en el destino, se guarda como `nombre (1).ext`. |
| 🌙 **Modo oscuro** | Diseño moderno (Material 3) con modo claro y oscuro; recuerda tu elección y tu configuración. |

### 🧰 Todas las herramientas

| Herramienta | Qué hace |
|---|---|
| 🗂️ **Organizar archivos** | Clasifica archivos en carpetas (Música, Fotos, Documentos, Videos o categorías personalizadas) según su extensión, y muestra un resumen con gráfico de distribución. |
| 👁️ **Modo Vigilante** | Organiza automáticamente los archivos nuevos que llegan a una carpeta. |
| 🧹 **Eliminar duplicados** | Encuentra archivos idénticos (por hash) o **fotos parecidas** y te deja elegir cuáles enviar a la papelera. |
| 📐 **Redimensionar imágenes** | Cambia el tamaño de lotes de imágenes por ancho/alto en píxeles o por porcentaje. |
| 🔄 **Convertir imágenes** | Convierte carpetas completas entre PNG, JPEG, GIF, BMP y WebP. |
| ✏️ **Renombrar archivos** | Renombrado masivo con prefijo, sufijo y numeración, con **previsualización** antes de aplicar. |
| 📑 **Fusionar PDFs** | Une varios PDFs en un único documento. |
| 🎵 **Extraer audio** | Saca el audio de tus videos en MP3, WAV, FLAC o AAC (requiere [FFmpeg](https://ffmpeg.org/download.html)). |
| 🕘 **Historial** | Lista de operaciones con botón **Deshacer** para cada una. |

---

## 🛠️ Instalación desde el código

Requisitos: **Python 3.9 o superior**. Para extraer audio, además, **FFmpeg** instalado y en el PATH.

```bash
git clone https://github.com/MundoCode777/Organizador-de-Archivos-Flet-Python.git
cd Organizador-de-Archivos-Flet-Python
pip install -r requirements.txt
python main.py
```

Se abrirá la ventana de la aplicación con todas las herramientas en el menú lateral.

---

## 📖 Cómo usar cada herramienta

<details>
<summary><b>🗂️ Organizar archivos</b></summary>

- **Ruta de origen:** selecciona la carpeta que deseas organizar.
- **Carpetas por defecto:** puedes cambiar sus nombres (Música, Fotos, Documentos, Videos).
- **Carpetas personalizadas:** escribe un nombre y extensiones separadas por comas (ej. `zip,rar,7z` → "Comprimidos") y pulsa **Añadir personalizada**.
- Pulsa **Organizar archivos**. Verás un resumen y un gráfico de distribución.
- ¿No era lo que querías? Pulsa **Deshacer última operación**.
</details>

<details>
<summary><b>👁️ Modo Vigilante</b></summary>

- Por defecto vigila tu carpeta **Descargas** (puedes elegir otra).
- Usa las mismas carpetas que configuraste en *Organizar archivos*.
- Marca *Organizar también los archivos que ya están* si quieres ordenar lo existente al activarlo.
- Pulsa **Activar Modo Vigilante**. En *Actividad* verás cada archivo que se organiza.
- Ignora las descargas a medias (`.crdownload`, `.part`, …) y espera a que terminen.
- Todo lo que mueve se puede deshacer desde **Historial** (desactiva el vigilante antes).
</details>

<details>
<summary><b>🧹 Eliminar duplicados y fotos parecidas</b></summary>

- Elige la carpeta y el **modo de búsqueda**:
  - **Archivos idénticos:** compara el contenido exacto (hash SHA-256).
  - **Fotos parecidas:** compara cómo se *ven* las imágenes. Ajusta la **sensibilidad** (3 = recomendada).
- Se listan los grupos. El primero se conserva (en fotos parecidas, el de mayor resolución) y los demás se marcan.
- Revisa las casillas y pulsa **Enviar seleccionados a la papelera**.
</details>

<details>
<summary><b>📐 Redimensionar imágenes</b></summary>

- Selecciona la carpeta de origen y la de destino.
- Indica **ancho**, **alto** o **porcentaje** (basta con uno).
- Pulsa **Redimensionar imágenes**.
</details>

<details>
<summary><b>🔄 Convertir imágenes</b></summary>

- Selecciona la carpeta de origen y la de destino.
- Elige el formato de destino (`png`, `jpeg`, `webp`…).
- Pulsa **Convertir imágenes**.
</details>

<details>
<summary><b>✏️ Renombrar archivos</b></summary>

- Selecciona la carpeta.
- Añade prefijo y/o sufijo y el número de inicio (ej. `1` → `archivo_001.ext`).
- Pulsa **Previsualizar renombrado** y, si te gusta, **Realizar renombrado**.
</details>

<details>
<summary><b>📑 Fusionar PDFs</b></summary>

- Pulsa **Seleccionar PDFs para fusionar** y elige varios archivos.
- Escribe el nombre del PDF de salida y pulsa **Fusionar PDFs**.
- El resultado se guarda en la carpeta del primer PDF seleccionado.
</details>

<details>
<summary><b>🕘 Historial y Deshacer</b></summary>

- La sección **Historial** muestra las últimas 50 operaciones (organizar, renombrar y Modo Vigilante).
- Pulsa **Deshacer** en cualquiera para devolver los archivos a su lugar.
- Si un archivo se movió o borró después, se omite y se te avisa; nunca se sobrescribe nada.
- El historial se guarda en `~/.administrador_archivos/historial.json`.
</details>

<details>
<summary><b>🎵 Extraer audio</b></summary>

- Requiere **FFmpeg**. La app verifica automáticamente si está instalado.
- Selecciona la carpeta de videos, la carpeta de destino y el formato de audio.
- Pulsa **Extraer audio**.
</details>

---

## 📂 Estructura del proyecto

```
.
├── main.py                       # Punto de entrada (solo arranca la app)
├── core/                         # Lógica de cada herramienta, sin interfaz
│   ├── config.py                 # Carpetas por defecto y rutas
│   ├── organizador_archivos.py   # Organizar por tipo
│   ├── vigilante.py              # Modo Vigilante (watchdog)
│   ├── buscador_duplicados.py    # Duplicados exactos (SHA-256) → Papelera
│   ├── duplicados_similares.py   # Fotos parecidas (hash perceptual)
│   ├── procesador_imagenes.py    # Redimensionar y convertir imágenes
│   ├── renombrador_archivos.py   # Renombrado masivo
│   ├── fusionador_pdfs.py        # Unir PDFs
│   ├── audio.py                  # Extracción de audio con FFmpeg
│   └── historial.py              # Historial de operaciones y Deshacer
├── app/                          # Interfaz gráfica (Flet)
│   ├── app.py                    # Ventana, menú lateral y modo claro/oscuro
│   ├── tema.py                   # Colores y medidas (cambia COLOR_SEMILLA para recolorear todo)
│   ├── componentes.py            # Piezas reutilizables: tarjetas, selector de carpeta, estados…
│   ├── ajustes.py                # Preferencias que se guardan al cerrar
│   └── vistas/                   # Una pantalla por archivo
│       ├── organizar.py  vigilante.py  duplicados.py  imagenes.py
│       └── renombrar.py  pdfs.py  audio.py  historial.py
└── assets/                       # Logo e icono
```

¿Quieres añadir una herramienta? Crea su lógica en `core/`, su pantalla en `app/vistas/` (heredando de `Vista`) y regístrala en `app/vistas/__init__.py`.

Tus preferencias (tema, nombres de carpetas, carpetas personalizadas, carpeta vigilada) y el historial se guardan en `~/.administrador_archivos/`. Los registros de actividad, en `assets/file_manager.log`.

---

## 🌎 English

**Smart File Manager** is a desktop app built with Python + Flet to keep your PC tidy, safely:

- ↩️ **Undo anything** – every organize/rename/watch action is logged and can be reverted with one click.
- 👁️ **Watch mode** – auto-organizes new files in your Downloads folder as soon as they finish downloading.
- 🖼️ **Similar photo finder** – finds near-duplicates (bursts, resized or recompressed copies) with thumbnails, not just exact copies.
- 🗑️ **Safe delete** – duplicates go to the Recycle Bin; files are never overwritten.
- Plus: organizer by type (with charts), batch image resizer/converter, bulk renamer with preview, PDF merger and audio extraction (FFmpeg).

```bash
pip install -r requirements.txt
python main.py
```

Or grab the Windows `.exe` from **[Releases](../../releases)**.

---

## 👥 Autores

Desarrollado por **SAVC16** y **MundoCode777**.

## 📄 Licencia

Este software es **privado y propietario**. Todos los derechos están reservados por SAVC16 y MundoCode777. Consulta el archivo [LICENSE](./LICENSE).

Para consultas sobre licencias o colaboraciones, contacta directamente con los desarrolladores.

<div align="center">

⭐ Si te resulta útil, ¡deja una estrella!

</div>
