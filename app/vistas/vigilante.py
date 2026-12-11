"""Pantalla: Modo Vigilante (organiza automáticamente los archivos nuevos de varias carpetas)."""
from __future__ import annotations

import os
import logging
from datetime import datetime

import flet as ft

from app import tema
from app.componentes import TextoEstado, tarjeta, zona_lista, mensaje_vacio
from app.vistas.base import Vista
from core import inicio_windows
from core.vigilante import Vigilante, disponible as vigilante_disponible

logger = logging.getLogger(__name__)

MAX_ACTIVIDAD = 200


class VistaVigilante(Vista):
    titulo = "Modo Vigilante"
    titulo_corto = "Vigilante"
    descripcion = "Organiza solo cada archivo nuevo que llega a tus carpetas, como Descargas."
    icono = ft.Icons.VISIBILITY_OUTLINED
    icono_activo = ft.Icons.VISIBILITY
    con_scroll = True

    def __init__(self, app):
        super().__init__(app)
        self.vigilantes: list[Vigilante] = []

    @property
    def activo(self) -> bool:
        return any(v.activo for v in self.vigilantes)

    @property
    def total_organizados(self) -> int:
        return sum(v.contador for v in self.vigilantes)

    # ------------------------------------------------------------------ construcción
    def construir(self):
        ajustes = self.app.ajustes
        if not ajustes.get("carpetas_vigilante"):
            descargas = os.path.join(os.path.expanduser("~"), "Downloads")
            if os.path.isdir(descargas):
                ajustes.set("carpetas_vigilante", [descargas])

        # Carpetas vigiladas
        self.lista_carpetas = ft.Column(spacing=6)
        self.boton_anadir = ft.FilledTonalButton("Añadir carpeta", icon=ft.Icons.CREATE_NEW_FOLDER_OUTLINED,
                                                 on_click=lambda e: self.app.elegir_carpeta(self._anadir_carpeta))
        self.check_existentes = ft.Checkbox(label="Al activar, organizar también los archivos que ya están")
        self._pintar_carpetas()

        # Interruptor principal
        self.interruptor = ft.Switch(label="Vigilancia desactivada", on_change=self._alternar,
                                     disabled=not vigilante_disponible())
        self.indicador = ft.Container(width=12, height=12, border_radius=6, bgcolor=ft.Colors.OUTLINE)
        self.estado = TextoEstado(
            "Usa las carpetas, reglas y opciones de fecha de 'Organizar'. Todo se puede deshacer."
            if vigilante_disponible() else "Falta la librería 'watchdog' (pip install watchdog).",
            "info" if vigilante_disponible() else "error",
        )
        self.contador = ft.Text("0", size=28, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY)

        # Opciones
        bandeja_ok = self.app_tiene_bandeja()
        self.sw_notificaciones = self._switch("Mostrar notificaciones de Windows al mover un archivo",
                                              "notificaciones", disabled=not bandeja_ok)
        self.sw_bandeja = self._switch("Al cerrar la ventana, seguir vigilando en la bandeja (junto al reloj)",
                                       "bandeja", disabled=not bandeja_ok)
        self.sw_auto = self._switch("Activar la vigilancia automáticamente al abrir la app", "vigilar_al_iniciar")
        self.sw_windows = ft.Switch(
            label="Iniciar con Windows (minimizada y vigilando)",
            value=inicio_windows.esta_activado(),
            disabled=not inicio_windows.disponible(),
            on_change=self._alternar_inicio_windows,
        )

        self.actividad = ft.ListView(spacing=6, auto_scroll=True, height=220)
        self._vacio = mensaje_vacio("Cuando llegue un archivo nuevo aparecerá aquí.", ft.Icons.RADAR)
        self.actividad.controls.append(self._vacio)

        return [
            ft.Row(
                [
                    tarjeta(
                        [
                            self.lista_carpetas,
                            ft.Row([self.boton_anadir], spacing=10),
                            self.check_existentes,
                            ft.Divider(height=1),
                            ft.Row([self.indicador, self.interruptor], spacing=12),
                            self.estado,
                        ],
                        "Carpetas vigiladas", ft.Icons.FOLDER_SPECIAL_OUTLINED, expand=3,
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
            tarjeta([zona_lista(self.actividad, alto=240)], "Actividad", ft.Icons.TIMELINE),
            tarjeta([self.sw_notificaciones, self.sw_bandeja, self.sw_auto, self.sw_windows],
                    "Segundo plano", ft.Icons.SETTINGS_OUTLINED),
        ]

    def app_tiene_bandeja(self) -> bool:
        from app.bandeja import disponible
        return disponible()

    def _switch(self, etiqueta: str, clave: str, disabled: bool = False) -> ft.Switch:
        return ft.Switch(
            label=etiqueta,
            value=bool(self.app.ajustes.get(clave)),
            disabled=disabled,
            on_change=lambda e: self.app.ajustes.set(clave, bool(e.control.value)),
        )

    # ------------------------------------------------------------------ carpetas
    @property
    def carpetas(self) -> list[str]:
        return list(self.app.ajustes.get("carpetas_vigilante"))

    def _pintar_carpetas(self):
        self.lista_carpetas.controls.clear()
        if not self.carpetas:
            self.lista_carpetas.controls.append(
                ft.Text("Añade al menos una carpeta para vigilar.", color=tema.TEXTO_SECUNDARIO))
        for carpeta in self.carpetas:
            existe = os.path.isdir(carpeta)
            self.lista_carpetas.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.FOLDER if existe else ft.Icons.FOLDER_OFF,
                                    color=ft.Colors.PRIMARY if existe else ft.Colors.ERROR),
                            ft.Text(carpeta + ("" if existe else "  (no existe)"), expand=True, no_wrap=True,
                                    overflow=ft.TextOverflow.ELLIPSIS),
                            ft.IconButton(ft.Icons.CLOSE, tooltip="Quitar", disabled=self.activo,
                                          on_click=lambda e, c=carpeta: self._quitar_carpeta(c)),
                        ],
                        spacing=10,
                    ),
                    border=ft.border.all(1, tema.BORDE),
                    border_radius=10,
                    padding=ft.padding.only(left=12, right=4, top=2, bottom=2),
                )
            )

    def _anadir_carpeta(self, ruta: str):
        if ruta and ruta not in self.carpetas:
            self.app.ajustes.set("carpetas_vigilante", self.carpetas + [ruta])
            self._pintar_carpetas()
            self.actualizar()

    def _quitar_carpeta(self, ruta: str):
        self.app.ajustes.set("carpetas_vigilante", [c for c in self.carpetas if c != ruta])
        self._pintar_carpetas()
        self.actualizar()

    # ------------------------------------------------------------------ activar / desactivar
    def _alternar(self, e):
        if self.interruptor.value:
            self._iniciar(bool(self.check_existentes.value))
        else:
            self._detener()
        self._refrescar_ui()

    def alternar_desde_bandeja(self):
        """Pausar/Reanudar desde el menú del icono de la bandeja."""
        if self._control is None:
            _ = self.control
        if self.activo:
            self._detener()
            self.app.notificar_windows("Vigilancia pausada.")
        else:
            self._iniciar(False)
            if self.activo:
                self.app.notificar_windows(f"Vigilando {len(self.vigilantes)} carpeta(s).")
        self._refrescar_ui()

    def iniciar_automatico(self):
        """Al abrir la app (o al iniciar Windows) si está configurado."""
        _ = self.control
        self._iniciar(False)
        self._refrescar_ui()
        if self.activo:
            self.app.notificar_windows(f"Vigilando {len(self.vigilantes)} carpeta(s) en segundo plano.")

    def _iniciar(self, organizar_existentes: bool):
        carpetas = [c for c in self.carpetas if os.path.isdir(c)]
        if not carpetas:
            self.notificar("Añade una carpeta válida para vigilar.", "aviso")
            return
        from app.vistas.organizar import VistaOrganizar
        vista_org = self.app.vista(VistaOrganizar)
        _ = vista_org.control
        op = vista_org.opciones()
        errores = []
        for carpeta in carpetas:
            try:
                v = Vigilante(carpeta, op["carpetas"], reglas=op["reglas"], por_fecha=op["por_fecha"],
                              al_organizar=self._al_organizar, al_error=self._al_error)
                v.iniciar(organizar_existentes=organizar_existentes)
                self.vigilantes.append(v)
            except Exception as ex:
                logger.error(f"No se pudo vigilar {carpeta}: {ex}")
                errores.append(f"{carpeta}: {ex}")
        if errores:
            self.notificar("No se pudo vigilar: " + "; ".join(errores), "error")
        if self.activo:
            self.actividad.controls.clear()
            self.actividad.controls.append(self._vacio)

    def _detener(self):
        total = self.total_organizados
        for v in self.vigilantes:
            v.detener()
        self.vigilantes = []
        if total:
            self.estado.mostrar(f"Vigilancia detenida. Archivos organizados: {total}.", "info", actualizar=False)

    def _refrescar_ui(self):
        activo = self.activo
        self.interruptor.value = activo
        self.interruptor.label = "Vigilancia activada" if activo else "Vigilancia desactivada"
        self.indicador.bgcolor = ft.Colors.GREEN if activo else ft.Colors.OUTLINE
        self.boton_anadir.disabled = activo
        self.check_existentes.disabled = activo
        if activo:
            n = len(self.vigilantes)
            self.estado.mostrar(f"Vigilando {n} carpeta{'s' if n != 1 else ''}.", "ok", actualizar=False)
            self.contador.value = str(self.total_organizados)
        self._pintar_carpetas()
        if self.app.bandeja:
            self.app.bandeja.actualizar_menu()
        self.actualizar()

    def _alternar_inicio_windows(self, e):
        try:
            inicio_windows.activar(bool(e.control.value))
            if e.control.value:
                self.notificar("La app se abrirá minimizada al iniciar Windows y empezará a vigilar.", "ok")
        except OSError as ex:
            e.control.value = inicio_windows.esta_activado()
            self.notificar(f"No se pudo cambiar: {ex}", "error")
            self.actualizar()

    def al_cerrar_app(self):
        for v in self.vigilantes:
            v.detener()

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
        self.contador.value = str(self.total_organizados)
        self.actualizar()

    def _al_organizar(self, nombre: str, carpeta_destino: str):
        self._agregar(ft.Icons.DRIVE_FILE_MOVE_OUTLINE, ft.Colors.PRIMARY, f"{nombre}  →  {carpeta_destino}")
        self.app.notificar_windows(f"{nombre} → {carpeta_destino}", "Archivo organizado")

    def _al_error(self, mensaje: str):
        self._agregar(ft.Icons.ERROR_OUTLINE, ft.Colors.ERROR, mensaje)
