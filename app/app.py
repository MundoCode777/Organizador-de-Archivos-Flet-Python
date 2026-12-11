"""
Ventana principal: menú lateral, cambio de pantallas, modo claro/oscuro,
selector de archivos compartido y notificaciones.
"""
from __future__ import annotations

import os
import logging

import flet as ft

from app import tema
from app.ajustes import Ajustes
from app.bandeja import Bandeja, disponible as bandeja_disponible
from app.vistas import VISTAS
from core.inicio_windows import iniciado_minimizado

logger = logging.getLogger(__name__)

ANCHO_VENTANA = 1280
ALTO_VENTANA = 800


class AplicacionGestorArchivos:
    def __init__(self, pagina: ft.Page):
        self.pagina = pagina
        self.ajustes = Ajustes()

        self._configurar_ventana()
        tema.aplicar_tema(pagina, self.ajustes.get("tema"))

        # Un único selector de archivos para toda la app
        self._al_elegir = None
        self._selector = ft.FilePicker(on_result=self._resultado_selector)
        pagina.overlay.append(self._selector)

        # Instanciar todas las pantallas
        self.vistas = [Clase(self) for Clase in VISTAS]
        self._indice = 0

        self._construir_layout()
        self._mostrar_vista(0)

        # Icono en la bandeja del sistema (para seguir vigilando con la ventana cerrada)
        self.bandeja = None
        if bandeja_disponible():
            from app.vistas.vigilante import VistaVigilante
            vigilante = self.vista(VistaVigilante)
            self.bandeja = Bandeja(
                "Administrador de Archivos",
                al_abrir=self.mostrar_ventana,
                al_salir=self.salir,
                al_alternar_vigilancia=vigilante.alternar_desde_bandeja,
                vigilando=lambda: vigilante.activo,
            )
            self.bandeja.iniciar()

        # Activar la vigilancia al abrir (si se configuró o si Windows inició la app minimizada)
        if self.ajustes.get("vigilar_al_iniciar") or iniciado_minimizado():
            from app.vistas.vigilante import VistaVigilante
            self.vista(VistaVigilante).iniciar_automatico()

    # ------------------------------------------------------------------ ventana
    def _configurar_ventana(self):
        p = self.pagina
        p.title = "Administrador de Archivos Inteligente"
        p.padding = 0
        p.spacing = 0
        p.window.width = ANCHO_VENTANA
        p.window.height = ALTO_VENTANA
        p.window.min_width = 1000
        p.window.min_height = 680
        p.window.icon = os.path.abspath("assets/app.ico")
        p.window.center()
        p.window.prevent_close = True  # decidimos nosotros si se cierra o se oculta en la bandeja
        if iniciado_minimizado():
            p.window.visible = False   # al iniciar con Windows: solo el icono de la bandeja
        p.window.on_event = self._evento_ventana

    def _evento_ventana(self, e):
        if e.type != ft.WindowEventType.CLOSE:
            return
        from app.vistas.vigilante import VistaVigilante
        vigilando = self.vista(VistaVigilante).activo
        if vigilando and self.bandeja and self.ajustes.get("bandeja"):
            self.ocultar_ventana()
            self.notificar_windows("Sigo vigilando tus carpetas. Haz clic en el icono junto al reloj para abrir.")
        else:
            self.salir()

    def ocultar_ventana(self):
        self.pagina.window.visible = False
        self.pagina.update()

    def mostrar_ventana(self):
        self.pagina.window.visible = True
        self.pagina.window.minimized = False
        self.pagina.update()
        self.pagina.window.to_front()

    def salir(self):
        for vista in self.vistas:
            if hasattr(vista, "al_cerrar_app"):
                vista.al_cerrar_app()
        if self.bandeja:
            self.bandeja.detener()
        self.pagina.window.prevent_close = False
        self.pagina.window.destroy()

    def notificar_windows(self, mensaje: str, titulo: str | None = None):
        """Notificación de Windows (si están activadas en los ajustes)."""
        if self.bandeja and self.ajustes.get("notificaciones"):
            self.bandeja.notificar(mensaje, titulo)

    # ------------------------------------------------------------------ layout
    def _construir_layout(self):
        self.boton_tema = ft.IconButton(
            on_click=self._alternar_tema,
            tooltip="Cambiar modo claro / oscuro",
        )
        self._actualizar_icono_tema()

        self.menu = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=tema.ANCHO_MENU,
            group_alignment=-0.85,
            leading=ft.Container(
                content=ft.Column(
                    [
                        ft.Image(src="Logo.png", width=44, height=44, fit=ft.ImageFit.CONTAIN,
                                 error_content=ft.Icon(ft.Icons.FOLDER_SPECIAL, size=36,
                                                       color=ft.Colors.PRIMARY)),
                        ft.Text("Archivos", size=11, weight=ft.FontWeight.BOLD),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=4,
                ),
                padding=ft.padding.only(top=16, bottom=8),
            ),
            trailing=ft.Container(
                content=ft.Column(
                    [
                        self.boton_tema,
                        ft.IconButton(ft.Icons.INFO_OUTLINE, tooltip="Acerca de", on_click=self._acerca_de),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=0,
                ),
                padding=ft.padding.only(top=12),
            ),
            destinations=[
                ft.NavigationRailDestination(
                    icon=v.icono, selected_icon=v.icono_activo, label=v.titulo_corto
                )
                for v in self.vistas
            ],
            on_change=lambda e: self._mostrar_vista(e.control.selected_index),
        )

        self.contenido = ft.AnimatedSwitcher(
            content=ft.Container(),
            transition=ft.AnimatedSwitcherTransition.FADE,
            duration=180,
            reverse_duration=120,
            expand=True,
        )

        self.pagina.add(
            ft.Row(
                [
                    self.menu,
                    ft.VerticalDivider(width=1),
                    ft.Container(
                        content=self.contenido,
                        padding=ft.padding.symmetric(horizontal=28, vertical=22),
                        expand=True,
                    ),
                ],
                expand=True,
                spacing=0,
            )
        )

    def _mostrar_vista(self, indice: int):
        self._indice = indice
        vista = self.vistas[indice]
        self.contenido.content = ft.Container(content=vista.control, expand=True, key=str(indice))
        self.pagina.update()
        vista.al_mostrar()

    def ir_a(self, clase_vista):
        """Navega a otra pantalla por su clase (ej. desde un botón)."""
        for i, vista in enumerate(self.vistas):
            if isinstance(vista, clase_vista):
                self.menu.selected_index = i
                self._mostrar_vista(i)
                return

    def vista(self, clase_vista):
        """Devuelve la instancia de una pantalla, para compartir estado entre pantallas."""
        return next((v for v in self.vistas if isinstance(v, clase_vista)), None)

    # ------------------------------------------------------------------ tema
    def _alternar_tema(self, e):
        nuevo = "claro" if tema.es_oscuro(self.pagina) else "oscuro"
        self.ajustes.set("tema", nuevo)
        tema.aplicar_tema(self.pagina, nuevo)
        self._actualizar_icono_tema()
        self.pagina.update()

    def _actualizar_icono_tema(self):
        oscuro = tema.es_oscuro(self.pagina)
        self.boton_tema.icon = ft.Icons.LIGHT_MODE_OUTLINED if oscuro else ft.Icons.DARK_MODE_OUTLINED
        self.boton_tema.tooltip = "Cambiar a modo claro" if oscuro else "Cambiar a modo oscuro"

    def _acerca_de(self, e):
        dialogo = ft.AlertDialog(
            title=ft.Text("Administrador de Archivos Inteligente"),
            content=ft.Column(
                [
                    ft.Text("Organiza, limpia y procesa tus archivos de forma segura: todo se puede deshacer."),
                    ft.Divider(),
                    ft.Text("Desarrolladores: SAVC16 (S.A.V.C16) y MundoCode777 (Andres.dev)"),
                    ft.Text("Autor: Steven Alexander Villamar Cevallos"),
                ],
                tight=True,
                spacing=8,
            ),
            actions=[ft.TextButton("Cerrar", on_click=lambda ev: self.pagina.close(dialogo))],
        )
        self.pagina.open(dialogo)

    # ------------------------------------------------------------------ servicios para las vistas
    def elegir_carpeta(self, al_elegir, titulo: str = "Seleccionar carpeta"):
        """Abre el explorador para elegir una carpeta. Llama al_elegir(ruta)."""
        self._al_elegir = al_elegir
        self._selector.get_directory_path(dialog_title=titulo)

    def elegir_archivos(self, al_elegir, extensiones: list[str] | None = None,
                        multiple: bool = True, titulo: str = "Seleccionar archivos"):
        """Abre el explorador para elegir archivos. Llama al_elegir([rutas])."""
        self._al_elegir = al_elegir
        self._selector.pick_files(dialog_title=titulo, allow_multiple=multiple,
                                  allowed_extensions=extensiones)

    def _resultado_selector(self, e: ft.FilePickerResultEvent):
        callback, self._al_elegir = self._al_elegir, None
        if not callback:
            return
        if e.path:
            callback(e.path)
        elif e.files:
            callback([f.path for f in e.files])

    def notificar(self, mensaje: str, tipo: str = "info"):
        """Muestra un aviso abajo de la ventana."""
        icono, color = tema.COLORES_ESTADO.get(tipo, tema.COLORES_ESTADO["info"])
        self.pagina.open(
            ft.SnackBar(
                content=ft.Row([ft.Icon(icono, color=color), ft.Text(mensaje, expand=True)], spacing=10),
                behavior=ft.SnackBarBehavior.FLOATING,
                show_close_icon=True,
                duration=4000,
            )
        )
