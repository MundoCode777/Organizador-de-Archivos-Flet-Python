"""Clase base de todas las pantallas (vistas) de la aplicación."""
from __future__ import annotations

import flet as ft

from app import tema
from app.componentes import encabezado


class Vista:
    """
    Cada pantalla hereda de esta clase y define:
      - titulo, descripcion, icono, icono_activo (para el menú lateral)
      - construir(): devuelve los bloques (tarjetas) de la pantalla
      - al_mostrar(): opcional, se llama cada vez que el usuario entra a la pantalla
    """
    titulo = ""
    titulo_corto = ""  # texto bajo el icono en el menú lateral
    descripcion = ""
    icono = ft.Icons.CIRCLE_OUTLINED
    icono_activo = ft.Icons.CIRCLE
    con_scroll = True  # False en pantallas con listas que ocupan todo el alto

    def __init__(self, app):
        self.app = app
        self._control: ft.Control | None = None

    @property
    def pagina(self) -> ft.Page:
        return self.app.pagina

    @property
    def control(self) -> ft.Control:
        """La pantalla se construye una sola vez y se conserva su estado al cambiar de sección."""
        if self._control is None:
            self._control = ft.Column(
                [encabezado(self.titulo, self.descripcion, self.icono_activo), *self.construir()],
                spacing=tema.ESPACIO,
                expand=True,
                scroll=ft.ScrollMode.AUTO if self.con_scroll else None,
            )
        return self._control

    def construir(self) -> list[ft.Control]:
        raise NotImplementedError

    def al_mostrar(self) -> None:
        pass

    # Atajos
    def notificar(self, mensaje: str, tipo: str = "info") -> None:
        self.app.notificar(mensaje, tipo)

    def actualizar(self) -> None:
        self.pagina.update()
