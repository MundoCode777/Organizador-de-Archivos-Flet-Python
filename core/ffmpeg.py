"""
Localiza FFmpeg AUTOMÁTICAMENTE, sin que el usuario tenga que instalarlo ni tocar el PATH.

Orden de búsqueda:
  1. FFmpeg instalado por el usuario (PATH o rutas típicas de Windows).
  2. FFmpeg incluido en el paquete 'imageio-ffmpeg' (se instala con requirements.txt
     y va dentro del .exe), así funciona siempre "de fábrica".
"""
from __future__ import annotations

import os
import shutil
import logging
import subprocess
from functools import lru_cache

logger = logging.getLogger(__name__)

SIN_VENTANA = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

RUTAS_COMUNES = [
    r"C:\ffmpeg\bin\ffmpeg.exe",
    r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
    r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
    os.path.expanduser(r"~\AppData\Local\ffmpeg\bin\ffmpeg.exe"),
    os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"),
    os.path.expanduser(r"~\scoop\shims\ffmpeg.exe"),
    r"C:\ProgramData\chocolatey\bin\ffmpeg.exe",
]


def _funciona(ruta: str) -> bool:
    try:
        r = subprocess.run([ruta, "-version"], capture_output=True, timeout=10, creationflags=SIN_VENTANA)
        return r.returncode == 0
    except Exception:
        return False


def _incluido() -> str | None:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:
        logger.warning(f"FFmpeg incluido (imageio-ffmpeg) no disponible: {e}")
        return None


@lru_cache(maxsize=1)
def ruta_ffmpeg() -> str | None:
    """Ruta a un ffmpeg que funciona, o None si no hay ninguno."""
    candidatos = [shutil.which("ffmpeg"), *RUTAS_COMUNES, _incluido()]
    for ruta in candidatos:
        if ruta and os.path.isfile(ruta) and _funciona(ruta):
            logger.info(f"FFmpeg encontrado: {ruta}")
            return ruta
    logger.warning("No se encontró FFmpeg.")
    return None


def origen_ffmpeg() -> str:
    """Texto para mostrar al usuario de dónde viene FFmpeg."""
    ruta = ruta_ffmpeg()
    if not ruta:
        return "no disponible"
    return "incluido en la app" if "imageio_ffmpeg" in ruta else "instalado en tu PC"
