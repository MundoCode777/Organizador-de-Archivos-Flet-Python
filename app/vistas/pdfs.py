"""Pantalla: Unir varios PDFs en uno."""
from __future__ import annotations

import os
import asyncio
import logging

import flet as ft

from app import tema
from app.componentes import TextoEstado, tarjeta, zona_lista, mensaje_vacio
from app.vistas.base import Vista
from core.fusionador_pdfs import fusionar_pdfs

logger = logging.getLogger(__name__)


class VistaPdfs(Vista):
    titulo = "Unir PDFs"
    titulo_corto = "PDFs"
    descripcion = "Combina varios PDF en un solo documento. Ordénalos con las flechas."
    icono = ft.Icons.PICTURE_AS_PDF_OUTLINED
    icono_activo = ft.Icons.PICTURE_AS_PDF
    con_scroll = False

    def construir(self):
        self.archivos: list[str] = []
        self.lista = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=6)
        self.nombre = ft.TextField(label="Nombre del PDF final", hint_text="documento_unido", dense=True,
                                   border_radius=10, expand=True, suffix_text=".pdf")
        self.boton = ft.FilledButton("Unir PDFs", icon=ft.Icons.MERGE_TYPE, on_click=self._unir,
                                     disabled=True, height=44)
        self.estado = TextoEstado()
        self._pintar()

        return [
            tarjeta(
                [zona_lista(self.lista)],
                "Archivos", ft.Icons.LIST,
                expand=True,
                acciones=[
                    ft.FilledTonalButton("Añadir PDFs", icon=ft.Icons.ADD, on_click=self._elegir),
                    ft.TextButton("Vaciar", icon=ft.Icons.CLEAR_ALL, on_click=self._vaciar),
                ],
            ),
            tarjeta([ft.Row([self.nombre, self.boton], spacing=10), self.estado]),
        ]

    def _elegir(self, e):
        self.app.elegir_archivos(self._anadir, ["pdf"], titulo="Seleccionar PDFs")

    def _anadir(self, rutas):
        for r in rutas if isinstance(rutas, list) else [rutas]:
            if r not in self.archivos:
                self.archivos.append(r)
        self._pintar()
        self.actualizar()

    def _vaciar(self, e):
        self.archivos.clear()
        self._pintar()
        self.actualizar()

    def _mover(self, i: int, delta: int):
        j = i + delta
        if 0 <= j < len(self.archivos):
            self.archivos[i], self.archivos[j] = self.archivos[j], self.archivos[i]
            self._pintar()
            self.actualizar()

    def _quitar(self, i: int):
        self.archivos.pop(i)
        self._pintar()
        self.actualizar()

    def _pintar(self):
        self.lista.controls.clear()
        if not self.archivos:
            self.lista.controls.append(mensaje_vacio("Pulsa 'Añadir PDFs' para empezar.", ft.Icons.PICTURE_AS_PDF))
        for i, ruta in enumerate(self.archivos):
            self.lista.controls.append(
                ft.Row(
                    [
                        ft.Text(f"{i + 1}.", width=28, color=tema.TEXTO_SECUNDARIO),
                        ft.Icon(ft.Icons.PICTURE_AS_PDF, color=ft.Colors.RED_400),
                        ft.Column([
                            ft.Text(os.path.basename(ruta), weight=ft.FontWeight.W_500),
                            ft.Text(os.path.dirname(ruta), size=11, color=tema.TEXTO_SECUNDARIO, no_wrap=True,
                                    overflow=ft.TextOverflow.ELLIPSIS),
                        ], spacing=0, expand=True),
                        ft.IconButton(ft.Icons.ARROW_UPWARD, tooltip="Subir", disabled=i == 0,
                                      on_click=lambda e, i=i: self._mover(i, -1)),
                        ft.IconButton(ft.Icons.ARROW_DOWNWARD, tooltip="Bajar", disabled=i == len(self.archivos) - 1,
                                      on_click=lambda e, i=i: self._mover(i, 1)),
                        ft.IconButton(ft.Icons.CLOSE, tooltip="Quitar", on_click=lambda e, i=i: self._quitar(i)),
                    ],
                    spacing=8,
                )
            )
        self.boton.disabled = len(self.archivos) < 2

    async def _unir(self, e):
        nombre = (self.nombre.value or "").strip() or "documento_unido"
        if not nombre.lower().endswith(".pdf"):
            nombre += ".pdf"
        salida = os.path.join(os.path.dirname(self.archivos[0]), nombre)
        if os.path.exists(salida):
            self.notificar(f"Ya existe '{nombre}' en esa carpeta. Elige otro nombre.", "aviso")
            return
        self.boton.disabled = True
        self.estado.mostrar("Uniendo PDFs...", "trabajando", actualizar=False)
        self.actualizar()
        try:
            ok = await asyncio.to_thread(fusionar_pdfs, list(self.archivos), salida)
            if ok:
                self.estado.mostrar(f"PDF creado: {salida}", "ok", actualizar=False)
                self.notificar("PDFs unidos correctamente.", "ok")
                self.archivos.clear()
                self.nombre.value = ""
                self._pintar()
            else:
                self.estado.mostrar("No se pudieron unir los PDFs (revisa que no estén dañados).", "error",
                                    actualizar=False)
        except Exception as ex:
            logger.error(f"Error al unir PDFs: {ex}")
            self.estado.mostrar(f"Error: {ex}", "error", actualizar=False)
        finally:
            self.boton.disabled = len(self.archivos) < 2
            self.actualizar()
