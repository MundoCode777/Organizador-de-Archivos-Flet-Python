"""Pantalla: Redimensionar y convertir imágenes por lotes."""
from __future__ import annotations

import os
import asyncio
import logging

import flet as ft

from app import tema
from app.componentes import SelectorCarpeta, TextoEstado, tarjeta, campo_numero, desplegable
from app.vistas.base import Vista
from core.procesador_imagenes import redimensionar_imagenes, convertir_imagenes_formato

logger = logging.getLogger(__name__)


class VistaImagenes(Vista):
    titulo = "Imágenes"
    titulo_corto = "Imágenes"
    descripcion = "Redimensiona o convierte de formato muchas imágenes a la vez."
    icono = ft.Icons.PHOTO_SIZE_SELECT_LARGE_OUTLINED
    icono_activo = ft.Icons.PHOTO_SIZE_SELECT_LARGE

    def construir(self):
        self.origen = SelectorCarpeta(self.app, "Carpeta con las imágenes")
        self.destino = SelectorCarpeta(self.app, "Carpeta donde guardar el resultado")

        self.accion = ft.SegmentedButton(
            segments=[
                ft.Segment("redimensionar", label=ft.Text("Redimensionar"), icon=ft.Icon(ft.Icons.ASPECT_RATIO)),
                ft.Segment("convertir", label=ft.Text("Convertir formato"), icon=ft.Icon(ft.Icons.TRANSFORM)),
            ],
            selected={"redimensionar"},
            on_change=self._cambiar_accion,
        )

        # Opciones de redimensionar
        self.ancho = campo_numero("Ancho", sufijo="px")
        self.alto = campo_numero("Alto", sufijo="px")
        self.porcentaje = campo_numero("Porcentaje", sufijo="%")
        self.opciones_redimensionar = ft.Column(
            [
                ft.Text("Rellena solo una opción: ancho, alto o porcentaje.", size=13, color=tema.TEXTO_SECUNDARIO),
                ft.Row([self.ancho, self.alto, ft.Text("o", color=tema.TEXTO_SECUNDARIO), self.porcentaje],
                       spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ],
            spacing=8,
        )

        # Opciones de convertir
        self.formato = desplegable(
            "Formato de destino",
            [("png", "PNG"), ("jpeg", "JPEG"), ("webp", "WebP"), ("gif", "GIF"), ("bmp", "BMP")],
            valor="png", ancho=200,
        )
        self.opciones_convertir = ft.Column([self.formato], visible=False)

        self.boton = ft.FilledButton("Redimensionar imágenes", icon=ft.Icons.PLAY_ARROW, on_click=self._ejecutar,
                                     height=44)
        self.estado = TextoEstado()
        self.progreso = ft.ProgressBar(visible=False, border_radius=4)

        return [
            tarjeta([self.origen, self.destino], "Carpetas", ft.Icons.FOLDER_OPEN),
            tarjeta([self.accion, self.opciones_redimensionar, self.opciones_convertir],
                    "¿Qué quieres hacer?", ft.Icons.TUNE),
            tarjeta([self.boton, self.progreso, self.estado]),
        ]

    @property
    def _es_convertir(self) -> bool:
        return "convertir" in (self.accion.selected or set())

    def _cambiar_accion(self, e):
        convertir = self._es_convertir
        self.opciones_redimensionar.visible = not convertir
        self.opciones_convertir.visible = convertir
        self.boton.text = "Convertir imágenes" if convertir else "Redimensionar imágenes"
        self.estado.mostrar("", actualizar=False)
        self.actualizar()

    async def _ejecutar(self, e):
        origen, destino = self.origen.valor, self.destino.valor
        if not origen or not os.path.isdir(origen):
            self.notificar("Elige la carpeta con las imágenes.", "aviso")
            return
        if not destino:
            self.notificar("Elige la carpeta donde guardar el resultado.", "aviso")
            return

        if self._es_convertir:
            funcion, args, texto = convertir_imagenes_formato, (origen, destino, self.formato.value), "convertidas"
        else:
            ancho = int(self.ancho.value) if self.ancho.value else None
            alto = int(self.alto.value) if self.alto.value else None
            porcentaje = float(self.porcentaje.value) / 100 if self.porcentaje.value else None
            if not (ancho or alto or porcentaje):
                self.notificar("Indica un ancho, un alto o un porcentaje.", "aviso")
                return
            funcion, args, texto = redimensionar_imagenes, (origen, destino, ancho, alto, porcentaje), "redimensionadas"

        self.boton.disabled = True
        self.progreso.value, self.progreso.visible = None, True  # barra indeterminada
        self.estado.mostrar("Procesando imágenes...", "trabajando", actualizar=False)
        self.actualizar()
        try:
            os.makedirs(destino, exist_ok=True)
            n = await asyncio.to_thread(funcion, *args)
            self.estado.mostrar(f"Listo: {n} imágenes {texto}.", "ok", actualizar=False)
            self.notificar(f"{n} imágenes {texto}.", "ok")
        except Exception as ex:
            logger.error(f"Error procesando imágenes: {ex}")
            self.estado.mostrar(f"Error: {ex}", "error", actualizar=False)
        finally:
            self.boton.disabled = False
            self.progreso.visible = False
            self.actualizar()
