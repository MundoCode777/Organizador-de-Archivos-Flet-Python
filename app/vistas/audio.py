"""Pantalla: Extraer el audio de videos (requiere FFmpeg)."""
from __future__ import annotations

import os
import asyncio
import logging

import flet as ft

from app.componentes import SelectorCarpeta, TextoEstado, tarjeta, desplegable
from app.vistas.base import Vista
from core.audio import extraer_audio_videos, validar_parametros_extraccion, verificar_ffmpeg
from core.ffmpeg import origen_ffmpeg

logger = logging.getLogger(__name__)


class VistaAudio(Vista):
    titulo = "Extraer audio"
    titulo_corto = "Audio"
    descripcion = "Saca la pista de audio de tus videos en MP3, WAV, FLAC o AAC."
    icono = ft.Icons.AUDIOTRACK_OUTLINED
    icono_activo = ft.Icons.AUDIOTRACK

    def construir(self):
        self.ffmpeg_ok = verificar_ffmpeg()
        self.origen = SelectorCarpeta(self.app, "Carpeta con los videos")
        self.destino = SelectorCarpeta(self.app, "Carpeta donde guardar el audio")
        self.formato = desplegable("Formato", [("mp3", "MP3"), ("wav", "WAV"), ("flac", "FLAC"), ("aac", "AAC")],
                                   "mp3", ancho=160)
        self.calidad = desplegable("Calidad", [("128k", "128 kbps"), ("192k", "192 kbps"),
                                               ("256k", "256 kbps"), ("320k", "320 kbps")], "192k", ancho=160)
        self.boton = ft.FilledButton("Extraer audio", icon=ft.Icons.PLAY_ARROW, on_click=self._extraer,
                                     disabled=not self.ffmpeg_ok, height=44)
        self.progreso = ft.ProgressBar(visible=False, border_radius=4)
        self.estado = TextoEstado(f"FFmpeg: {origen_ffmpeg()}." if self.ffmpeg_ok else "")

        bloques = []
        if not self.ffmpeg_ok:
            bloques.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.ON_ERROR_CONTAINER),
                            ft.Text("No se encontró FFmpeg. Ejecuta 'pip install -r requirements.txt' "
                                    "(incluye FFmpeg) y reinicia la app.",
                                    color=ft.Colors.ON_ERROR_CONTAINER, expand=True),
                        ],
                        spacing=10,
                    ),
                    bgcolor=ft.Colors.ERROR_CONTAINER,
                    border_radius=12,
                    padding=14,
                )
            )
        bloques += [
            tarjeta([self.origen, self.destino], "Carpetas", ft.Icons.FOLDER_OPEN),
            tarjeta([ft.Row([self.formato, self.calidad], spacing=10)], "Configuración", ft.Icons.TUNE),
            tarjeta([self.boton, self.progreso, self.estado]),
        ]
        return bloques

    def _progreso(self, actual, total):
        self.progreso.value = actual / total if total else 1
        self.progreso.update()

    async def _extraer(self, e):
        origen, destino, formato = self.origen.valor, self.destino.valor, self.formato.value
        valido, error = validar_parametros_extraccion(origen, destino, formato)
        if not valido:
            self.notificar(error, "aviso")
            return
        self.boton.disabled = True
        self.progreso.value, self.progreso.visible = 0, True
        self.estado.mostrar(f"Extrayendo audio en {formato.upper()}...", "trabajando", actualizar=False)
        self.actualizar()
        try:
            os.makedirs(destino, exist_ok=True)
            n = await asyncio.to_thread(extraer_audio_videos, origen, destino, formato,
                                        self.calidad.value or "192k", self._progreso)
            self.estado.mostrar(f"Listo: audio extraído de {n} videos.", "ok", actualizar=False)
            self.notificar(f"Audio extraído de {n} videos.", "ok")
        except Exception as ex:
            logger.error(f"Error al extraer audio: {ex}")
            self.estado.mostrar(f"Error: {ex}", "error", actualizar=False)
        finally:
            self.boton.disabled = False
            self.progreso.visible = False
            self.actualizar()
