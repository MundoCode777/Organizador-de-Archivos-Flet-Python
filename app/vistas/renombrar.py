"""Pantalla: Renombrar archivos en lote con previsualización."""
from __future__ import annotations

import os
import asyncio
import logging

import flet as ft

from app import tema
from app.componentes import SelectorCarpeta, TextoEstado, tarjeta, zona_lista, mensaje_vacio, campo_numero
from app.vistas.base import Vista
from core.renombrador_archivos import previsualizar_renombrado_archivos, realizar_renombrado_masivo

logger = logging.getLogger(__name__)


class VistaRenombrar(Vista):
    titulo = "Renombrar en lote"
    titulo_corto = "Renombrar"
    descripcion = "Añade prefijo, sufijo y numeración a todos los archivos de una carpeta."
    icono = ft.Icons.DRIVE_FILE_RENAME_OUTLINE
    icono_activo = ft.Icons.DRIVE_FILE_RENAME_OUTLINE_ROUNDED
    con_scroll = False

    def construir(self):
        self.selector = SelectorCarpeta(self.app, "Carpeta con los archivos", al_cambiar=lambda r: self._previsualizar())
        self.prefijo = ft.TextField(label="Prefijo", hint_text="vacaciones", dense=True, border_radius=10,
                                    width=200, on_change=lambda e: self._previsualizar())
        self.sufijo = ft.TextField(label="Sufijo", hint_text="2026", dense=True, border_radius=10,
                                   width=200, on_change=lambda e: self._previsualizar())
        self.inicio = campo_numero("Empezar en", "1", ancho=120)
        self.inicio.on_change = lambda e: self._previsualizar()

        self.boton = ft.FilledButton("Renombrar", icon=ft.Icons.CHECK, on_click=self._renombrar,
                                     disabled=True, height=44)
        self.estado = TextoEstado("La vista previa se actualiza mientras escribes.")
        self.lista = ft.ListView(expand=True, spacing=4)
        self.lista.controls.append(mensaje_vacio("Elige una carpeta para ver la vista previa.",
                                                 ft.Icons.PREVIEW_OUTLINED))
        self._pares: list[tuple[str, str]] = []

        return [
            tarjeta(
                [
                    self.selector,
                    ft.Row([self.prefijo, self.sufijo, self.inicio], spacing=10),
                    ft.Row([self.boton, self.estado], spacing=16),
                ],
            ),
            tarjeta([zona_lista(self.lista)], "Vista previa", ft.Icons.PREVIEW, expand=True),
        ]

    def _previsualizar(self):
        carpeta = self.selector.valor
        self._pares = []
        self.lista.controls.clear()
        if not carpeta or not os.path.isdir(carpeta):
            self.lista.controls.append(mensaje_vacio("Elige una carpeta para ver la vista previa."))
            self.boton.disabled = True
            self.actualizar()
            return
        try:
            inicio = int(self.inicio.value or 1)
        except ValueError:
            inicio = 1
        previas, rutas = previsualizar_renombrado_archivos(
            carpeta, (self.prefijo.value or "").strip(), (self.sufijo.value or "").strip(), inicio
        )
        for (original, nuevo), ruta in zip(previas, rutas):
            self._pares.append((ruta, os.path.join(carpeta, nuevo)))
        for original, nuevo in previas[:500]:
            self.lista.controls.append(
                ft.Row(
                    [
                        ft.Text(original, expand=True, color=tema.TEXTO_SECUNDARIO, no_wrap=True,
                                overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Icon(ft.Icons.ARROW_FORWARD, size=16, color=ft.Colors.PRIMARY),
                        ft.Text(nuevo, expand=True, weight=ft.FontWeight.W_500, no_wrap=True,
                                overflow=ft.TextOverflow.ELLIPSIS),
                    ],
                    spacing=10,
                )
            )
        if not previas:
            self.lista.controls.append(mensaje_vacio("La carpeta no tiene archivos."))
        elif len(previas) > 500:
            self.lista.controls.append(ft.Text(f"... y {len(previas) - 500} más", color=tema.TEXTO_SECUNDARIO))
        self.boton.disabled = not previas
        self.boton.text = f"Renombrar {len(previas)} archivos" if previas else "Renombrar"
        self.actualizar()

    async def _renombrar(self, e):
        if not self._pares:
            return
        self.boton.disabled = True
        self.estado.mostrar("Renombrando...", "trabajando", actualizar=False)
        self.actualizar()
        try:
            n = await asyncio.to_thread(realizar_renombrado_masivo, list(self._pares))
            self.estado.mostrar(f"{n} archivos renombrados. Puedes deshacerlo desde 'Historial'.", "ok",
                                actualizar=False)
            self.notificar(f"{n} archivos renombrados.", "ok")
        except Exception as ex:
            logger.error(f"Error al renombrar: {ex}")
            self.estado.mostrar(f"Error: {ex}", "error", actualizar=False)
        self._previsualizar()
