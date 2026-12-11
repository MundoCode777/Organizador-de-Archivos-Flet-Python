"""Pantalla: Historial de operaciones con botón Deshacer."""
from __future__ import annotations

import asyncio
import logging

import flet as ft

from app import tema
from app.componentes import tarjeta, zona_lista, mensaje_vacio
from app.vistas.base import Vista
from core import historial

logger = logging.getLogger(__name__)

TIPOS = {
    "organizar": ("Organizar", ft.Icons.FOLDER_COPY),
    "renombrar": ("Renombrar", ft.Icons.DRIVE_FILE_RENAME_OUTLINE),
    "vigilante": ("Modo Vigilante", ft.Icons.VISIBILITY),
}


class VistaHistorial(Vista):
    titulo = "Historial"
    titulo_corto = "Historial"
    descripcion = "¿Te arrepentiste? Devuelve los archivos a donde estaban con un clic."
    icono = ft.Icons.HISTORY_OUTLINED
    icono_activo = ft.Icons.HISTORY
    con_scroll = False

    def construir(self):
        self.lista = ft.ListView(expand=True, spacing=10)
        return [
            tarjeta(
                [zona_lista(self.lista)],
                "Operaciones recientes", ft.Icons.LIST_ALT, expand=True,
                acciones=[
                    ft.IconButton(ft.Icons.REFRESH, tooltip="Actualizar", on_click=lambda e: self.refrescar()),
                    ft.TextButton("Vaciar historial", icon=ft.Icons.DELETE_SWEEP_OUTLINED, on_click=self._vaciar),
                ],
            )
        ]

    def al_mostrar(self):
        self.refrescar()

    def refrescar(self):
        self.lista.controls.clear()
        operaciones = historial.listar_operaciones()
        if not operaciones:
            self.lista.controls.append(
                mensaje_vacio("Todavía no hay operaciones. Cuando organices o renombres archivos aparecerán aquí.",
                              ft.Icons.HISTORY)
            )
        for op in operaciones:
            self.lista.controls.append(self._fila(op))
        self.actualizar()

    def _fila(self, op: dict) -> ft.Control:
        deshecha = op.get("deshecha", False)
        nombre_tipo, icono = TIPOS.get(op.get("tipo"), (op.get("tipo", ""), ft.Icons.HISTORY))
        n = len(op.get("movimientos", []))
        if deshecha:
            accion = ft.Container(
                content=ft.Text("Deshecha", size=12, color=tema.TEXTO_SECUNDARIO),
                border=ft.border.all(1, tema.BORDE), border_radius=8,
                padding=ft.padding.symmetric(horizontal=10, vertical=6),
            )
        else:
            accion = ft.FilledTonalButton(
                "Deshacer", icon=ft.Icons.UNDO,
                on_click=lambda e, op_id=op["id"]: self.pagina.run_task(self.deshacer, op_id),
            )
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(icono, color=ft.Colors.ON_SECONDARY_CONTAINER, size=20),
                        bgcolor=ft.Colors.SECONDARY_CONTAINER, border_radius=10, padding=10,
                    ),
                    ft.Column(
                        [
                            ft.Text(op.get("descripcion", ""), weight=ft.FontWeight.W_500, no_wrap=True,
                                    overflow=ft.TextOverflow.ELLIPSIS),
                            ft.Text(f"{nombre_tipo}  ·  {op.get('fecha', '')}  ·  {n} archivos", size=12,
                                    color=tema.TEXTO_SECUNDARIO),
                        ],
                        spacing=2, expand=True,
                    ),
                    accion,
                ],
                spacing=14,
            ),
            padding=12,
            border=ft.border.all(1, tema.BORDE),
            border_radius=12,
            opacity=0.55 if deshecha else 1,
        )

    async def deshacer(self, op_id: str):
        from app.vistas.vigilante import VistaVigilante
        vigilante = self.app.vista(VistaVigilante)
        if vigilante and vigilante.activo:
            self.notificar("Desactiva el Modo Vigilante antes de deshacer.", "aviso")
            return
        try:
            restaurados, omitidos = await asyncio.to_thread(historial.deshacer_operacion, op_id)
            mensaje = f"{restaurados} archivos devueltos a su lugar."
            if omitidos:
                mensaje += f" {omitidos} no se encontraron (se movieron o borraron después)."
            self.notificar(mensaje, "ok" if not omitidos else "aviso")
        except Exception as ex:
            logger.error(f"Error al deshacer: {ex}")
            self.notificar(f"No se pudo deshacer: {ex}", "error")
        if self._control is not None:
            self.refrescar()

    def _vaciar(self, e):
        def confirmar(ev):
            self.pagina.close(dialogo)
            historial.limpiar_historial()
            self.refrescar()

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("¿Vaciar historial?"),
            content=ft.Text("Ya no podrás deshacer las operaciones anteriores. Tus archivos no se modifican."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda ev: self.pagina.close(dialogo)),
                ft.FilledButton("Vaciar", on_click=confirmar),
            ],
        )
        self.pagina.open(dialogo)
