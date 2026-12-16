# Changelog

Todos los cambios importantes del proyecto. Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [2.1.0] - 2026-12-16

### ✨ Nuevo
- **Instalador para Windows** (`Instalar-Administrador-de-Archivos-v2.1.0.exe`): crea accesos en el Menú Inicio y, si quieres, en el Escritorio, y se desinstala desde *Configuración → Aplicaciones*. No pide permisos de administrador.
- La app **abre mucho más rápido**: ya no tiene que descomprimirse cada vez que se inicia.
- Descarga más ligera (~90 MB en lugar de 122 MB).

### 🔧 Cambios
- Al desinstalar se cierra la app (también si estaba en la bandeja) y se quita «Iniciar con Windows».
- `python crear_exe.py` genera la app y el instalador; `python crear_exe.py --un-archivo` sigue creando un único `.exe` portable.

## [2.0.0] - 2026-12-10

### ✨ Nuevo
- **Nuevo diseño** (Material 3) con menú lateral, tarjetas por pasos y **modo oscuro** que se recuerda.
- **Deshacer**: cada organización, renombrado y acción del Modo Vigilante queda en un **Historial** y se revierte con un clic.
- **Modo Vigilante**: organiza automáticamente los archivos nuevos (espera a que terminen de descargarse).
  - Vigila **varias carpetas** a la vez.
  - **Bandeja del sistema**: al cerrar la ventana sigue vigilando junto al reloj (menú Abrir / Pausar / Salir).
  - **Notificaciones de Windows** al mover cada archivo.
  - **Iniciar con Windows**, minimizada y vigilando.
- **Reglas por nombre**: «si el nombre contiene *factura* → carpeta *Facturas*» (en Organizar y en el Vigilante).
- **Subcarpetas por fecha**: `Fotos/2026/12`.
- **Fotos parecidas**: detecta ráfagas, copias redimensionadas o recomprimidas, con miniaturas y sensibilidad ajustable.
- **FFmpeg incluido**: extraer audio funciona sin instalar nada ni tocar el PATH.
- Unir PDFs: reordenar con flechas antes de unir. Renombrar: vista previa en vivo.
- Las preferencias se guardan en `~/.administrador_archivos/`.

### 🛡️ Seguridad
- Los duplicados se envían a la **Papelera de reciclaje** (antes se borraban para siempre) y se pide confirmación.
- **Nunca se sobrescribe** un archivo: si ya existe se guarda como `nombre (1).ext`.

### 🐛 Corregido
- Organizar sobrescribía sin avisar un archivo con el mismo nombre en la carpeta destino.
- Organizar creaba carpetas vacías (p. ej. «Videos» sin videos).
- `requirements.txt` pedía Flet 0.22.1, incompatible con el código.

### 🧰 Interno
- Código reorganizado: `core/` (lógica) y `app/` (interfaz, una vista por pantalla); `main.py` pasó de ~1400 a ~45 líneas.
- 18 pruebas automáticas (`python -m pytest`) y GitHub Actions: pruebas en cada push y `.exe` + Release automáticos al publicar una etiqueta.
- Se quitaron dependencias pesadas que ya no se usaban (matplotlib, numpy).

## [1.0.0] - 2025

- Primera versión: organizar por tipo, eliminar duplicados, redimensionar y convertir imágenes, renombrar en lote, unir PDFs y extraer audio.
