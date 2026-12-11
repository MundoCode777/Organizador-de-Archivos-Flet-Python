<div align="center">

<img src="assets/Logo.png" alt="Logo" width="120">

# 📁 Administrador de Archivos Inteligente

**7 herramientas para ordenar tu PC en una sola app de escritorio.**
Organiza, limpia duplicados, procesa imágenes, renombra en lote, une PDFs y extrae audio de videos.

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flet](https://img.shields.io/badge/Flet-UI-purple?style=for-the-badge)](https://flet.dev/)
[![Windows](https://img.shields.io/badge/Windows-.exe-0078D6?style=for-the-badge&logo=windows&logoColor=white)](../../releases)
[![License](https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge&logo=lock&logoColor=white)](./LICENSE)

[Descargar](#-descarga-rápida-windows) · [Características](#-características) · [Instalación](#%EF%B8%8F-instalación-desde-el-código) · [English](#-english)

</div>

---

## 📸 Capturas

<!-- Reemplaza estas rutas por capturas reales (recomendado: crear la carpeta docs/ y un GIF de la app en uso) -->
| Organizar archivos | Eliminar duplicados |
|:---:|:---:|
| ![Organizar](docs/organizar.png) | ![Duplicados](docs/duplicados.png) |

---

## ⬇️ Descarga rápida (Windows)

¿No quieres instalar Python? Descarga el ejecutable desde la sección **[Releases](../../releases)**, ábrelo y listo.

---

## ✨ Características

| Herramienta | Qué hace |
|---|---|
| 🗂️ **Organizar archivos** | Clasifica archivos en carpetas (Música, Fotos, Documentos, Videos o categorías personalizadas) según su extensión, y muestra un resumen con gráfico de distribución. |
| 🧹 **Eliminar duplicados** | Encuentra archivos idénticos mediante hash y te deja elegir cuáles borrar para liberar espacio. |
| 📐 **Redimensionar imágenes** | Cambia el tamaño de lotes de imágenes por ancho/alto en píxeles o por porcentaje. |
| 🔄 **Convertir imágenes** | Convierte carpetas completas entre PNG, JPEG, GIF, BMP y WebP. |
| ✏️ **Renombrar archivos** | Renombrado masivo con prefijo, sufijo y numeración, con **previsualización** antes de aplicar. |
| 📑 **Fusionar PDFs** | Une varios PDFs en un único documento. |
| 🎵 **Extraer audio** | Saca el audio de tus videos en MP3, WAV, FLAC o AAC (requiere [FFmpeg](https://ffmpeg.org/download.html)). |

---

## 🛠️ Instalación desde el código

Requisitos: **Python 3.9 o superior**. Para extraer audio, además, **FFmpeg** instalado y en el PATH.

```bash
git clone https://github.com/MundoCode777/Organizador-de-Archivos-Flet-Python.git
cd Organizador-de-Archivos-Flet-Python
pip install -r requirements.txt
python main.py
```

Se abrirá la ventana de la aplicación con todas las herramientas en pestañas.

---

## 📖 Cómo usar cada herramienta

<details>
<summary><b>🗂️ Organizar archivos</b></summary>

- **Ruta de origen:** selecciona la carpeta que deseas organizar.
- **Carpetas por defecto:** puedes cambiar sus nombres (Música, Fotos, Documentos, Videos).
- **Carpetas personalizadas:** escribe un nombre y extensiones separadas por comas (ej. `zip,rar,7z` → "Comprimidos") y pulsa **Añadir personalizada**.
- Pulsa **Organizar archivos**. Verás un resumen y un gráfico de distribución.
</details>

<details>
<summary><b>🧹 Eliminar duplicados</b></summary>

- Elige la carpeta y pulsa **Escanear duplicados**.
- Se listan los grupos de archivos idénticos. El primero de cada grupo se considera el original y no se marca.
- Marca los que quieras borrar y pulsa **Eliminar seleccionados** (el borrado es permanente).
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
<summary><b>🎵 Extraer audio</b></summary>

- Requiere **FFmpeg**. La app verifica automáticamente si está instalado.
- Selecciona la carpeta de videos, la carpeta de destino y el formato de audio.
- Pulsa **Extraer audio**.
</details>

---

## 📂 Estructura del proyecto

```
.
├── main.py                   # Interfaz Flet (punto de entrada)
├── organizador_archivos.py   # Organización de archivos y resúmenes
├── buscador_duplicados.py    # Búsqueda y eliminación de duplicados
├── procesador_imagenes.py    # Redimensionar y convertir imágenes
├── renombrador_archivos.py   # Previsualización y renombrado masivo
├── fusionador_pdfs.py        # Fusión de PDFs
├── audio.py                  # Extracción de audio con FFmpeg
├── config.py                 # Carpetas por defecto y ruta del log
└── assets/                   # Logo e icono de la app
```

Las operaciones y errores se registran en `assets/file_manager.log`.

---

## 🌎 English

**Smart File Manager** is a desktop app built with Python + Flet that bundles 7 everyday tools: file organizer by type (with charts), duplicate finder (hash-based), batch image resizer and converter, bulk renamer with preview, PDF merger, and audio extraction from videos (FFmpeg).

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
