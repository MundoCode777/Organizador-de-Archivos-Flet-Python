"""Pantalla: Duplicados exactos y fotos parecidas."""
from __future__ import annotations

import os
import asyncio
import logging

import flet as ft

from app import tema
from app.componentes import SelectorCarpeta, TextoEstado, tarjeta, zona_lista, mensaje_vacio
from app.vistas.base import Vista
from core import duplicados_similares
from core.buscador_duplicados import encontrar_archivos_duplicados, eliminar_archivos

logger = logging.getLogger(__name__)


def _tamano_legible(ruta: str) -> str:
    try:
        b = os.path.getsize(ruta)
    except OSError:
        return ""
    for unidad in ("B", "KB", "MB", "GB"):
        if b < 1024:
            return f"{b:.0f} {unidad}" if unidad == "B" else f"{b:.1f} {unidad}"
        b /= 1024
    return f"{b:.1f} TB"


class VistaDuplicados(Vista):
    titulo = "Duplicados y fotos parecidas"
    titulo_corto = "Duplicados"
    descripcion = "Libera espacio: encuentra copias exactas o fotos casi iguales y envíalas a la papelera."
    icono = ft.Icons.FILTER_NONE_OUTLINED
    icono_activo = ft.Icons.FILTER_NONE
    con_scroll = False

    def construir(self):
        self.selector = SelectorCarpeta(self.app, "Carpeta donde buscar")
        self.modo = ft.SegmentedButton(
            segments=[
                ft.Segment("exactos", label=ft.Text("Archivos idénticos"), icon=ft.Icon(ft.Icons.FINGERPRINT)),
                ft.Segment("similares", label=ft.Text("Fotos parecidas"), icon=ft.Icon(ft.Icons.PHOTO_LIBRARY_OUTLINED)),
            ],
            selected={"exactos"},
            on_change=self._cambiar_modo,
        )
        self.sensibilidad = ft.Slider(min=1, max=5, divisions=4, value=3, label="{value}", width=220)
        self.fila_sensibilidad = ft.Row(
            [
                ft.Text("Sensibilidad", size=13),
                ft.Text("Casi idénticas", size=11, color=tema.TEXTO_SECUNDARIO),
                self.sensibilidad,
                ft.Text("Solo similares", size=11, color=tema.TEXTO_SECUNDARIO),
            ],
            visible=False,
            spacing=6,
        )
        self.boton_buscar = ft.FilledButton("Buscar duplicados", icon=ft.Icons.SEARCH, on_click=self._buscar, height=44)
        self.boton_borrar = ft.OutlinedButton("Enviar seleccionados a la papelera", icon=ft.Icons.DELETE_OUTLINE,
                                              on_click=self._borrar, disabled=True, height=44)
        self.progreso = ft.ProgressBar(visible=False, border_radius=4)
        self.estado = TextoEstado()

        self.lista = ft.ListView(expand=True, spacing=10)
        self.lista.controls.append(mensaje_vacio("Elige una carpeta y pulsa 'Buscar'.", ft.Icons.SEARCH))
        self.casillas: list[ft.Checkbox] = []

        return [
            tarjeta(
                [
                    self.selector,
                    ft.Row([self.modo, self.fila_sensibilidad], spacing=20, wrap=True),
                    ft.Row([self.boton_buscar, self.boton_borrar], spacing=10),
                    self.progreso,
                    self.estado,
                ],
            ),
            tarjeta([zona_lista(self.lista)], "Resultados", ft.Icons.LIST_ALT, expand=True),
        ]

    @property
    def _modo_similares(self) -> bool:
        return "similares" in (self.modo.selected or set())

    def _cambiar_modo(self, e):
        if self._modo_similares and not duplicados_similares.disponible():
            self.notificar("Falta la librería 'imagehash' (pip install imagehash).", "error")
            self.modo.selected = {"exactos"}
        self.fila_sensibilidad.visible = self._modo_similares
        self.boton_buscar.text = "Buscar fotos parecidas" if self._modo_similares else "Buscar duplicados"
        self._limpiar_resultados("Elige una carpeta y pulsa 'Buscar'.")
        self.actualizar()

    def _limpiar_resultados(self, texto: str):
        self.casillas = []
        self.lista.controls.clear()
        self.lista.controls.append(mensaje_vacio(texto, ft.Icons.SEARCH))
        self.boton_borrar.disabled = True

    def _progreso(self, actual, total):
        self.progreso.value = actual / total if total else 1
        self.progreso.update()

    # ------------------------------------------------------------------ búsqueda
    async def _buscar(self, e):
        carpeta = self.selector.valor
        if not carpeta or not os.path.isdir(carpeta):
            self.notificar("Elige una carpeta válida.", "aviso")
            return
        similares = self._modo_similares
        self.boton_buscar.disabled = self.boton_borrar.disabled = True
        self.progreso.value, self.progreso.visible = 0, True
        self.estado.mostrar("Analizando imágenes..." if similares else "Comparando archivos...", "trabajando",
                            actualizar=False)
        self.actualizar()

        miniaturas: dict[str, str] = {}
        try:
            if similares:
                nivel = int(self.sensibilidad.value or 3)

                def buscar():
                    grupos = duplicados_similares.encontrar_imagenes_similares(carpeta, nivel, self._progreso)
                    return grupos, {r: duplicados_similares.miniatura_base64(r) for g in grupos.values() for r in g}

                grupos, miniaturas = await asyncio.to_thread(buscar)
            else:
                grupos = await encontrar_archivos_duplicados(carpeta, self._progreso)

            self.casillas = []
            self.lista.controls.clear()
            if grupos:
                for i, rutas in enumerate(grupos.values(), start=1):
                    self.lista.controls.append(self._tarjeta_grupo(i, rutas, miniaturas))
                tipo = "fotos parecidas" if similares else "archivos duplicados"
                n = len(grupos)
                self.estado.mostrar(f"{n} {'grupo' if n == 1 else 'grupos'} de {tipo}. Revisa las casillas antes de borrar.",
                                    "ok", actualizar=False)
                self.boton_borrar.disabled = False
            else:
                self.lista.controls.append(mensaje_vacio("¡Todo limpio! No se encontraron duplicados.",
                                                         ft.Icons.CELEBRATION_OUTLINED))
                self.estado.mostrar("No se encontraron duplicados.", "ok", actualizar=False)
        except Exception as ex:
            logger.error(f"Error al buscar duplicados: {ex}")
            self.estado.mostrar(f"Error: {ex}", "error", actualizar=False)
        finally:
            self.boton_buscar.disabled = False
            self.progreso.visible = False
            self.actualizar()

    def _tarjeta_grupo(self, numero: int, rutas: list[str], miniaturas: dict[str, str]) -> ft.Control:
        def fila(ruta: str, conservar: bool) -> ft.Control:
            controles: list[ft.Control] = []
            if conservar:
                controles.append(ft.Container(
                    content=ft.Text("Se conserva", size=11, color=ft.Colors.ON_PRIMARY_CONTAINER),
                    bgcolor=ft.Colors.PRIMARY_CONTAINER, border_radius=8,
                    padding=ft.padding.symmetric(horizontal=8, vertical=3), width=96,
                    alignment=ft.alignment.center,
                ))
            else:
                casilla = ft.Checkbox(value=True, data=ruta, tooltip="Marcado = se envía a la papelera")
                self.casillas.append(casilla)
                controles.append(ft.Container(content=casilla, width=96, alignment=ft.alignment.center))
            if miniaturas.get(ruta):
                controles.append(ft.Image(src_base64=miniaturas[ruta], width=64, height=64,
                                          fit=ft.ImageFit.COVER, border_radius=8))
            controles.append(ft.Column(
                [
                    ft.Text(os.path.basename(ruta), weight=ft.FontWeight.W_500, no_wrap=True,
                            overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Text(f"{_tamano_legible(ruta)}  ·  {os.path.dirname(ruta)}", size=11,
                            color=tema.TEXTO_SECUNDARIO, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                ],
                spacing=2, expand=True,
            ))
            return ft.Row(controles, spacing=12)

        return ft.Container(
            content=ft.Column(
                [ft.Text(f"Grupo {numero}  ·  {len(rutas)} archivos", size=12, color=tema.TEXTO_SECUNDARIO)]
                + [fila(r, i == 0) for i, r in enumerate(rutas)],
                spacing=8,
            ),
            border=ft.border.all(1, tema.BORDE),
            border_radius=10,
            padding=12,
        )

    # ------------------------------------------------------------------ borrado
    def _borrar(self, e):
        rutas = [c.data for c in self.casillas if c.value]
        if not rutas:
            self.notificar("No hay archivos marcados.", "aviso")
            return

        async def confirmar(ev):
            self.pagina.close(dialogo)
            self.boton_borrar.disabled = self.boton_buscar.disabled = True
            self.actualizar()
            try:
                n = await asyncio.to_thread(eliminar_archivos, rutas)
                self.notificar(f"{n} archivos enviados a la papelera (puedes recuperarlos desde allí).", "ok")
            except Exception as ex:
                self.notificar(f"Error al borrar: {ex}", "error")
            await self._buscar(None)

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("¿Enviar a la papelera?"),
            content=ft.Text(f"Se enviarán {len(rutas)} archivos a la Papelera de reciclaje."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda ev: self.pagina.close(dialogo)),
                ft.FilledButton("Enviar a la papelera", on_click=confirmar),
            ],
        )
        self.pagina.open(dialogo)
