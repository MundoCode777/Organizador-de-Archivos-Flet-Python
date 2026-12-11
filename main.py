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

# Que la ruta relativa assets/ funcione igual desde el código y desde el .exe
if getattr(sys, "frozen", False):
    os.chdir(getattr(sys, "_MEIPASS", os.path.dirname(sys.executable)))  # PyInstaller extrae aquí assets/
else:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

from core.config import LOG_FILE_PATH
from core.inicio_windows import iniciado_minimizado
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
    # Si Windows la inicia al encender el PC, arranca oculta en la bandeja del sistema
    vista = ft.AppView.FLET_APP_HIDDEN if iniciado_minimizado() else ft.AppView.FLET_APP
    ft.app(target=main, assets_dir="assets", view=vista)
