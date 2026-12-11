"""
Iniciar la app con Windows (minimizada en la bandeja del sistema).

Usa la clave del registro del USUARIO (no requiere permisos de administrador):
HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run
"""
from __future__ import annotations

import os
import sys
import logging

logger = logging.getLogger(__name__)

CLAVE_RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
NOMBRE_VALOR = "AdministradorArchivosInteligente"
ARGUMENTO_MINIMIZADO = "--minimizado"

try:
    import winreg
except ImportError:  # no es Windows
    winreg = None


def disponible() -> bool:
    return winreg is not None


def comando_inicio() -> str:
    """Comando que Windows ejecutará al iniciar sesión."""
    if getattr(sys, "frozen", False):  # .exe generado con PyInstaller
        return f'"{sys.executable}" {ARGUMENTO_MINIMIZADO}'
    # Desde el código: pythonw.exe para que no aparezca una consola
    python = sys.executable
    pythonw = os.path.join(os.path.dirname(python), "pythonw.exe")
    if os.path.isfile(pythonw):
        python = pythonw
    main = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "main.py"))
    return f'"{python}" "{main}" {ARGUMENTO_MINIMIZADO}'


def esta_activado() -> bool:
    if not winreg:
        return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CLAVE_RUN) as clave:
            winreg.QueryValueEx(clave, NOMBRE_VALOR)
            return True
    except OSError:
        return False


def activar(activo: bool) -> None:
    """Activa o desactiva el inicio automático. Lanza OSError si no se puede."""
    if not winreg:
        raise OSError("Solo disponible en Windows.")
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CLAVE_RUN, 0, winreg.KEY_SET_VALUE) as clave:
        if activo:
            winreg.SetValueEx(clave, NOMBRE_VALOR, 0, winreg.REG_SZ, comando_inicio())
            logger.info("Inicio con Windows activado.")
        else:
            try:
                winreg.DeleteValue(clave, NOMBRE_VALOR)
            except FileNotFoundError:
                pass
            logger.info("Inicio con Windows desactivado.")


def iniciado_minimizado() -> bool:
    return ARGUMENTO_MINIMIZADO in sys.argv
