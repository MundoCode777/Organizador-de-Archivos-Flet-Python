"""
Icono en la bandeja del sistema (junto al reloj de Windows) y notificaciones.

Permite cerrar la ventana y seguir vigilando carpetas en segundo plano.
Menú: Abrir · Pausar/Reanudar vigilancia · Salir.
"""
from __future__ import annotations

import os
import logging
import threading

logger = logging.getLogger(__name__)

try:
    import pystray
    from PIL import Image
except ImportError:  # pragma: no cover
    pystray = None


def disponible() -> bool:
    return pystray is not None


class Bandeja:
    def __init__(self, titulo: str, al_abrir, al_salir, al_alternar_vigilancia, vigilando):
        """
        al_abrir(), al_salir(), al_alternar_vigilancia(): se llaman desde el menú.
        vigilando(): devuelve True si la vigilancia está activa (para el texto del menú).
        """
        self._titulo = titulo
        self._al_abrir = al_abrir
        self._al_salir = al_salir
        self._al_alternar = al_alternar_vigilancia
        self._vigilando = vigilando
        self._icono = None

    def _imagen(self):
        for ruta in ("assets/app.ico", "assets/Logo.png"):
            if os.path.isfile(ruta):
                try:
                    return Image.open(ruta)
                except Exception:
                    pass
        return Image.new("RGB", (64, 64), (63, 81, 181))

    def iniciar(self):
        if not pystray or self._icono:
            return
        menu = pystray.Menu(
            pystray.MenuItem("Abrir", lambda: self._al_abrir(), default=True),
            pystray.MenuItem(
                lambda item: "Pausar vigilancia" if self._vigilando() else "Reanudar vigilancia",
                lambda: self._al_alternar(),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Salir", lambda: self._al_salir()),
        )
        self._icono = pystray.Icon("administrador_archivos", self._imagen(), self._titulo, menu)
        threading.Thread(target=self._icono.run, daemon=True).start()
        logger.info("Icono de bandeja iniciado.")

    def notificar(self, mensaje: str, titulo: str | None = None):
        """Muestra una notificación de Windows."""
        if self._icono:
            try:
                self._icono.notify(mensaje, titulo or self._titulo)
            except Exception as e:
                logger.warning(f"No se pudo mostrar la notificación: {e}")

    def actualizar_menu(self):
        if self._icono:
            self._icono.update_menu()

    def detener(self):
        if self._icono:
            try:
                self._icono.stop()
            except Exception:
                pass
            self._icono = None
