"""
Administrador de Archivos Inteligente — punto de entrada.

Estructura del proyecto:
  core/  -> lógica de cada herramienta (sin interfaz)
  app/   -> interfaz gráfica (tema, componentes y una vista por pantalla)
"""
import os
import sys
import logging

import flet as ft

# Que las rutas relativas (assets/, logs) funcionen igual desde el código y desde el .exe
if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(sys.executable))
else:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

from core.config import LOG_FILE_PATH
from app.app import AplicacionGestorArchivos


def configurar_logging():
    os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)
    logging.basicConfig(
        filename=LOG_FILE_PATH,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        encoding="utf-8",
    )


def main(pagina: ft.Page):
    AplicacionGestorArchivos(pagina)


if __name__ == "__main__":
    configurar_logging()
    ft.app(target=main, assets_dir="assets")
