"""
Componentes visuales reutilizables. Todas las vistas los usan para verse iguales.
"""
from __future__ import annotations

import flet as ft

from app import tema


def encabezado(titulo: str, descripcion: str, icono: str) -> ft.Control:
    """Título grande de cada pantalla con su icono y una descripción corta."""
    return ft.Row(
        [
            ft.Container(
                content=ft.Icon(icono, size=28, color=ft.Colors.ON_PRIMARY_CONTAINER),
                bgcolor=ft.Colors.PRIMARY_CONTAINER,
                border_radius=12,
                padding=12,
            ),
            ft.Column(
                [
                    ft.Text(titulo, size=24, weight=ft.FontWeight.BOLD),
                    ft.Text(descripcion, size=13, color=tema.TEXTO_SECUNDARIO),
                ],
                spacing=2,
                expand=True,
            ),
        ],
        spacing=tema.ESPACIO,
    )


def tarjeta(contenido: list[ft.Control], titulo: str | None = None, icono: str | None = None,
            expand: bool | int = False, acciones: list[ft.Control] | None = None) -> ft.Container:
    """Bloque con fondo suave y bordes redondeados que agrupa controles relacionados."""
    controles: list[ft.Control] = []
    if titulo:
        cabecera = [ft.Text(titulo, size=16, weight=ft.FontWeight.W_600, expand=True)]
        if icono:
            cabecera.insert(0, ft.Icon(icono, size=20, color=ft.Colors.PRIMARY))
        if acciones:
            cabecera.extend(acciones)
        controles.append(ft.Row(cabecera, spacing=8))
    controles.extend(contenido)
    return ft.Container(
        content=ft.Column(controles, spacing=12, expand=bool(expand)),
        bgcolor=tema.FONDO_TARJETA,
        border=ft.border.all(1, tema.BORDE),
        border_radius=tema.RADIO,
        padding=tema.ESPACIO,
        expand=expand,
    )


def zona_lista(control: ft.Control, alto: int | None = None, expand: bool | int = True) -> ft.Container:
    """Marco con scroll para listas de resultados."""
    return ft.Container(
        content=control,
        border=ft.border.all(1, tema.BORDE),
        border_radius=10,
        padding=10,
        height=alto,
        expand=expand if alto is None else False,
    )


def mensaje_vacio(texto: str, icono: str = ft.Icons.INBOX_OUTLINED) -> ft.Control:
    """Texto centrado para cuando una lista no tiene elementos."""
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(icono, size=40, color=tema.TEXTO_SECUNDARIO),
                ft.Text(texto, color=tema.TEXTO_SECUNDARIO, text_align=ft.TextAlign.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        alignment=ft.alignment.center,
        padding=30,
    )


class SelectorCarpeta(ft.Row):
    """Campo de texto + botón para elegir una carpeta con el explorador de Windows."""

    def __init__(self, app, etiqueta: str, valor: str = "", al_cambiar=None):
        self._app = app
        self._al_cambiar = al_cambiar
        self.campo = ft.TextField(
            label=etiqueta,
            value=valor,
            read_only=True,
            expand=True,
            dense=True,
            border_radius=10,
            prefix_icon=ft.Icons.FOLDER_OUTLINED,
            on_focus=lambda e: self.abrir(),
        )
        self.boton = ft.FilledTonalButton("Elegir", icon=ft.Icons.FOLDER_OPEN, on_click=lambda e: self.abrir())
        super().__init__([self.campo, self.boton], spacing=10)

    def abrir(self):
        if not self.campo.disabled:
            self._app.elegir_carpeta(self._seleccionada)

    def _seleccionada(self, ruta: str):
        self.campo.value = ruta
        self.campo.update()
        if self._al_cambiar:
            self._al_cambiar(ruta)

    @property
    def valor(self) -> str:
        return self.campo.value or ""

    def bloquear(self, bloqueado: bool):
        self.campo.disabled = bloqueado
        self.boton.disabled = bloqueado


class TextoEstado(ft.Row):
    """Línea de estado con icono y color según el tipo: info, ok, aviso, error, trabajando."""

    def __init__(self, texto: str = "", tipo: str = "info"):
        self._icono = ft.Icon(size=18)
        self._texto = ft.Text(size=13, expand=True)
        super().__init__([self._icono, self._texto], spacing=8)
        self.mostrar(texto, tipo, actualizar=False)

    def mostrar(self, texto: str, tipo: str = "info", actualizar: bool = True):
        icono, color = tema.COLORES_ESTADO.get(tipo, tema.COLORES_ESTADO["info"])
        self._icono.name = icono
        self._icono.color = color
        self._texto.value = texto
        self._texto.color = color if tipo in ("error", "aviso") else None
        self.visible = bool(texto)
        if actualizar and self.page:
            self.update()


def campo_numero(etiqueta: str, valor: str = "", ancho: int = 140, sufijo: str | None = None) -> ft.TextField:
    return ft.TextField(
        label=etiqueta,
        value=valor,
        width=ancho,
        dense=True,
        border_radius=10,
        keyboard_type=ft.KeyboardType.NUMBER,
        input_filter=ft.NumbersOnlyInputFilter(),
        suffix_text=sufijo,
    )


def desplegable(etiqueta: str, opciones: list[tuple[str, str]], valor: str | None = None,
                ancho: int = 200, al_cambiar=None) -> ft.Dropdown:
    return ft.Dropdown(
        label=etiqueta,
        options=[ft.dropdown.Option(clave, texto) for clave, texto in opciones],
        value=valor,
        width=ancho,
        dense=True,
        border_radius=10,
        on_change=al_cambiar,
    )
