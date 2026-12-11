"""Pantalla: Modo Vigilante (organiza automáticamente los archivos nuevos de una carpeta)."""
from __future__ import annotations

import os
import logging
from datetime import datetime

import flet as ft

from app import tema
from app.componentes import SelectorCarpeta, TextoEstado, tarjeta, zona_lista, mensaje_vacio
from app.vistas.base import Vista
from core.vigilante import Vigilante, disponible as vigilante_disponible

logger = logging.getLogger(__name__)

MAX_ACTIVIDAD = 200


class VistaVigilante(Vista):
    titulo = "Modo Vigilante"
    titulo_corto = "Vigilante"
    descripcion = "Organiza solo cada archivo nuevo que llega a una carpeta, como Descargas."
    icono = ft.Icons.VISIBILITY_OUTLINED
    icono_activo = ft.Icons.VISIBILITY
    con_scroll = False

    def __init__(self, app):
        super().__init__(app)
        self.vigilante: Vigilante | None = None

    @property
    def activo(self) -> bool:
        return bool(self.vigilante and self.vigilante.activo)

    def construir(self):
        carpeta = self.app.ajustes.get("carpeta_vigilante")
        if not carpeta or not os.path.isdir(carpeta):
            descargas = os.path.join(os.path.expanduser("~"), "Downloads")
            carpeta = descargas if os.path.isdir(descargas) else ""

        self.selector = SelectorCarpeta(
            self.app, "Carpeta a vigilar", carpeta,
            al_cambiar=lambda ruta: self.app.ajustes.set("carpeta_vigilante", ruta),
        )
        self.check_existentes = ft.Checkbox(label="Organizar también los archivos que ya están en la carpeta")
        self.interruptor = ft.Switch(
            label="Vigilancia desactivada",
            on_change=self._alternar,
            disabled=not vigilante_disponible(),
        )
        self.indicador = ft.Container(width=12, height=12, border_radius=6, bgcolor=ft.Colors.OUTLINE)
        self.estado = TextoEstado(
            "Usa las mismas carpetas que configuraste en 'Organizar'. Todo se puede deshacer desde 'Historial'."
            if vigilante_disponible() else "Falta la librería 'watchdog' (pip install watchdog).",
            "info" if vigilante_disponible() else "error",
        )
        self.contador = ft.Text("0", size=28, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY)

        self.actividad = ft.ListView(expand=True, spacing=6, auto_scroll=True)
        self._vacio = mensaje_vacio("Cuando llegue un archivo nuevo aparecerá aquí.", ft.Icons.RADAR)
        self.actividad.controls.append(self._vacio)

        return [
            ft.Row(
                [
                    tarjeta(
                        [
                            self.selector,
                            self.check_existentes,
                            ft.Row([self.indicador, self.interruptor], spacing=12),
                            self.estado,
                        ],
                        "Configuración", ft.Icons.SETTINGS_OUTLINED, expand=3,
                    ),
                    tarjeta(
                        [
                            ft.Text("Archivos organizados en esta sesión", color=tema.TEXTO_SECUNDARIO, size=13),
                            self.contador,
                        ],
                        "Contador", ft.Icons.INSIGHTS, expand=1,
                    ),
                ],
                spacing=tema.ESPACIO,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            tarjeta([zona_lista(self.actividad)], "Actividad", ft.Icons.TIMELINE, expand=True),
        ]

    # ------------------------------------------------------------------ acciones
    def _alternar(self, e):
        if self.interruptor.value:
            self._iniciar()
        else:
            self._detener()
        self.actualizar()

    def _iniciar(self):
        carpeta = self.selector.valor
        if not carpeta or not os.path.isdir(carpeta):
            self.interruptor.value = False
            self.notificar("Elige una carpeta válida para vigilar.", "aviso")
            return
        from app.vistas.organizar import VistaOrganizar
        carpetas = self.app.vista(VistaOrganizar).carpetas_configuradas()
        try:
            self.vigilante = Vigilante(carpeta, carpetas,
                                       al_organizar=self._al_organizar, al_error=self._al_error)
            self.vigilante.iniciar(organizar_existentes=bool(self.check_existentes.value))
        except Exception as ex:
            logger.error(f"No se pudo iniciar el modo vigilante: {ex}")
            self.vigilante = None
            self.interruptor.value = False
            self.notificar(f"No se pudo iniciar: {ex}", "error")
            return
        self.app.ajustes.set("carpeta_vigilante", carpeta)
        self.selector.bloquear(True)
        self.check_existentes.disabled = True
        self.interruptor.label = "Vigilancia activada"
        self.indicador.bgcolor = ft.Colors.GREEN
        self.estado.mostrar(f"Vigilando: {carpeta}", "ok", actualizar=False)
        self.contador.value = "0"
        self.actividad.controls.clear()
        self.actividad.controls.append(self._vacio)

    def _detener(self):
        total = self.vigilante.contador if self.vigilante else 0
        if self.vigilante:
            self.vigilante.detener()
        self.vigilante = None
        self.selector.bloquear(False)
        self.check_existentes.disabled = False
        self.interruptor.value = False
        self.interruptor.label = "Vigilancia desactivada"
        self.indicador.bgcolor = ft.Colors.OUTLINE
        self.estado.mostrar(f"Vigilancia detenida. Archivos organizados: {total}.", "info", actualizar=False)

    def al_cerrar_app(self):
        if self.vigilante:
            self.vigilante.detener()

    # ------------------------------------------------------------------ eventos del vigilante (otro hilo)
    def _agregar(self, icono: str, color: str, texto: str):
        if self._vacio in self.actividad.controls:
            self.actividad.controls.remove(self._vacio)
        self.actividad.controls.append(
            ft.Row(
                [
                    ft.Text(datetime.now().strftime("%H:%M:%S"), size=12, color=tema.TEXTO_SECUNDARIO, width=64),
                    ft.Icon(icono, size=18, color=color),
                    ft.Text(texto, size=13, expand=True),
                ],
                spacing=8,
            )
        )
        if len(self.actividad.controls) > MAX_ACTIVIDAD:
            del self.actividad.controls[0]
        if self.vigilante:
            self.contador.value = str(self.vigilante.contador)
        self.actualizar()

    def _al_organizar(self, nombre: str, carpeta_destino: str):
        self._agregar(ft.Icons.DRIVE_FILE_MOVE_OUTLINE, ft.Colors.PRIMARY, f"{nombre}  →  {carpeta_destino}")

    def _al_error(self, mensaje: str):
        self._agregar(ft.Icons.ERROR_OUTLINE, ft.Colors.ERROR, mensaje)
