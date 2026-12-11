"""
Ajustes del usuario que se conservan al cerrar la app:
tema, nombres de carpetas, carpetas personalizadas y carpeta del Modo Vigilante.
"""
from __future__ import annotations

import os
import json
import copy
import logging

from core.config import AJUSTES_PATH

logger = logging.getLogger(__name__)

AJUSTES_POR_DEFECTO = {
    "tema": "sistema",  # 'claro' | 'oscuro' | 'sistema'
    "carpetas_defecto": {
        "Music": "Música",
        "Photos": "Fotos",
        "Docs": "Documentos",
        "Videos": "Videos",
    },
    "carpetas_personalizadas": [],  # [[nombre, [extensiones]], ...]
    "reglas": [],                   # [[texto_en_el_nombre, carpeta], ...]
    "por_fecha": False,             # subcarpetas año/mes dentro de cada categoría
    "carpeta_vigilante": "",        # (versión anterior, se migra a carpetas_vigilante)
    "carpetas_vigilante": [],       # varias carpetas a vigilar
    "notificaciones": True,         # avisos de Windows cuando el vigilante mueve algo
    "bandeja": True,                # al cerrar, seguir vigilando en la bandeja del sistema
    "vigilar_al_iniciar": False,    # activar la vigilancia al abrir la app
}


class Ajustes:
    def __init__(self, ruta: str = AJUSTES_PATH):
        self.ruta = ruta
        self.datos = copy.deepcopy(AJUSTES_POR_DEFECTO)
        self.cargar()

    def cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as f:
                guardados = json.load(f)
            if isinstance(guardados, dict):
                for clave, valor in guardados.items():
                    if clave in self.datos and isinstance(valor, type(self.datos[clave])):
                        if isinstance(valor, dict):
                            self.datos[clave].update(valor)
                        else:
                            self.datos[clave] = valor
        except FileNotFoundError:
            pass
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"No se pudieron leer los ajustes, se usan los de por defecto: {e}")
        # Migración: antes solo había una carpeta vigilada
        if self.datos["carpeta_vigilante"] and not self.datos["carpetas_vigilante"]:
            self.datos["carpetas_vigilante"] = [self.datos["carpeta_vigilante"]]

    def guardar(self) -> None:
        try:
            os.makedirs(os.path.dirname(self.ruta), exist_ok=True)
            with open(self.ruta, "w", encoding="utf-8") as f:
                json.dump(self.datos, f, ensure_ascii=False, indent=2)
        except OSError as e:
            logger.error(f"No se pudieron guardar los ajustes: {e}")

    def get(self, clave: str):
        return self.datos[clave]

    def set(self, clave: str, valor) -> None:
        self.datos[clave] = valor
        self.guardar()

    # --- Atajos ---
    @property
    def carpetas_personalizadas(self) -> list[tuple[str, list[str]]]:
        return [(n, list(exts)) for n, exts in self.datos["carpetas_personalizadas"]]
