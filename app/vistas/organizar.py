"""Pantalla: Organizar archivos por tipo."""
from __future__ import annotations

import asyncio
import logging

import flet as ft

from app import tema
from app.componentes import SelectorCarpeta, TextoEstado, tarjeta, mensaje_vacio
from app.vistas.base import Vista
from core import historial
from core.organizador_archivos import (
    obtener_carpetas_configuradas,
    organizar_archivos_en_directorio,
    resumir_archivos_directorio,
)

logger = logging.getLogger(__name__)

ETIQUETAS_DEFECTO = {
    "Music": ("Música", ft.Icons.MUSIC_NOTE),
    "Photos": ("Fotos", ft.Icons.IMAGE),
    "Docs": ("Documentos", ft.Icons.DESCRIPTION),
    "Videos": ("Videos", ft.Icons.MOVIE),
}


class VistaOrganizar(Vista):
    titulo = "Organizar archivos"
    titulo_corto = "Organizar"
    descripcion = "Ordena una carpeta moviendo cada archivo a la subcarpeta de su tipo."
    icono = ft.Icons.FOLDER_COPY_OUTLINED
    icono_activo = ft.Icons.FOLDER_COPY

    # ------------------------------------------------------------------ construcción
    def construir(self):
        ajustes = self.app.ajustes
        self.selector = SelectorCarpeta(self.app, "Carpeta a organizar")

        # Nombres de las carpetas por defecto (se guardan al escribir)
        self.campos_defecto = {}
        for clave, (etiqueta, icono) in ETIQUETAS_DEFECTO.items():
            self.campos_defecto[clave] = ft.TextField(
                label=etiqueta,
                value=ajustes.get("carpetas_defecto").get(clave, etiqueta),
                prefix_icon=icono,
                dense=True,
                border_radius=10,
                expand=True,
                on_blur=self._guardar_nombres,
            )

        # Carpetas personalizadas
        self.campo_nombre = ft.TextField(label="Nombre de carpeta", hint_text="Comprimidos",
                                         dense=True, border_radius=10, width=200)
        self.campo_ext = ft.TextField(label="Extensiones", hint_text="zip, rar, 7z",
                                      dense=True, border_radius=10, expand=True,
                                      on_submit=self._anadir_personalizada)
        self.chips = ft.Row(wrap=True, spacing=8, run_spacing=8)
        self._pintar_chips()

        # Reglas por nombre: "si el nombre contiene X -> carpeta Y"
        self.campo_regla_texto = ft.TextField(label="Si el nombre contiene", hint_text="factura",
                                              dense=True, border_radius=10, width=220)
        self.campo_regla_carpeta = ft.TextField(label="Mover a la carpeta", hint_text="Facturas",
                                                dense=True, border_radius=10, expand=True,
                                                on_submit=self._anadir_regla)
        self.chips_reglas = ft.Row(wrap=True, spacing=8, run_spacing=8)
        self._pintar_reglas()

        self.switch_fecha = ft.Switch(
            label="Crear subcarpetas por año y mes (ej. Fotos/2026/12)",
            value=bool(ajustes.get("por_fecha")),
            on_change=lambda e: self.app.ajustes.set("por_fecha", bool(e.control.value)),
        )

        self.boton_organizar = ft.FilledButton("Organizar ahora", icon=ft.Icons.AUTO_AWESOME,
                                               on_click=self._organizar, height=44)
        self.boton_deshacer = ft.OutlinedButton("Deshacer última operación", icon=ft.Icons.UNDO,
                                                on_click=self._deshacer, height=44)
        self.progreso = ft.ProgressBar(visible=False, border_radius=4)
        self.estado = TextoEstado()

        self.resumen = ft.Column(spacing=10)
        self.resumen.controls.append(mensaje_vacio("Aquí verás cuánto espacio ocupa cada tipo de archivo.",
                                                   ft.Icons.PIE_CHART_OUTLINE))

        return [
            tarjeta([self.selector], "1. Elige la carpeta", ft.Icons.FOLDER_OPEN),
            tarjeta(
                [
                    ft.Text("Nombres de las carpetas", size=13, color=tema.TEXTO_SECUNDARIO),
                    ft.Row(list(self.campos_defecto.values()), spacing=10),
                    ft.Text("Carpetas personalizadas (tienen prioridad)", size=13, color=tema.TEXTO_SECUNDARIO),
                    ft.Row([
                        self.campo_nombre, self.campo_ext,
                        ft.FilledTonalButton("Añadir", icon=ft.Icons.ADD, on_click=self._anadir_personalizada),
                    ], spacing=10),
                    self.chips,
                    ft.Text("Reglas por nombre (tienen prioridad sobre la extensión)", size=13,
                            color=tema.TEXTO_SECUNDARIO),
                    ft.Row([
                        self.campo_regla_texto, self.campo_regla_carpeta,
                        ft.FilledTonalButton("Añadir regla", icon=ft.Icons.RULE, on_click=self._anadir_regla),
                    ], spacing=10),
                    self.chips_reglas,
                    self.switch_fecha,
                ],
                "2. Ajusta las carpetas (opcional)", ft.Icons.TUNE,
            ),
            tarjeta(
                [
                    ft.Row([self.boton_organizar, self.boton_deshacer], spacing=10),
                    self.progreso,
                    self.estado,
                ],
                "3. Organiza", ft.Icons.PLAY_CIRCLE_OUTLINE,
            ),
            tarjeta([self.resumen], "Espacio por tipo de archivo", ft.Icons.PIE_CHART_OUTLINE),
        ]

    # ------------------------------------------------------------------ configuración compartida
    def carpetas_configuradas(self) -> dict:
        """Mapa carpeta -> extensiones. También lo usa el Modo Vigilante."""
        return obtener_carpetas_configuradas(
            self.app.ajustes.carpetas_personalizadas,
            dict(self.app.ajustes.get("carpetas_defecto")),
        )

    def opciones(self) -> dict:
        """Toda la configuración de organización (carpetas, reglas y fecha). La usa también el vigilante."""
        return {
            "carpetas": self.carpetas_configuradas(),
            "reglas": [list(r) for r in self.app.ajustes.get("reglas")],
            "por_fecha": bool(self.app.ajustes.get("por_fecha")),
        }

    def _pintar_reglas(self):
        self.chips_reglas.controls.clear()
        for texto, carpeta in self.app.ajustes.get("reglas"):
            self.chips_reglas.controls.append(
                ft.Chip(
                    label=ft.Text(f"«{texto}» → {carpeta}"),
                    leading=ft.Icon(ft.Icons.RULE, size=18),
                    on_delete=lambda e, t=texto: self._quitar_regla(t),
                )
            )

    def _anadir_regla(self, e):
        texto = (self.campo_regla_texto.value or "").strip()
        carpeta = (self.campo_regla_carpeta.value or "").strip()
        if not texto or not carpeta:
            self.notificar("Escribe el texto a buscar en el nombre y la carpeta de destino.", "aviso")
            return
        reglas = [r for r in self.app.ajustes.get("reglas") if r[0].lower() != texto.lower()]
        reglas.append([texto, carpeta])
        self.app.ajustes.set("reglas", reglas)
        self.campo_regla_texto.value = self.campo_regla_carpeta.value = ""
        self._pintar_reglas()
        self.actualizar()
        self.notificar(f"Regla añadida: archivos con «{texto}» irán a '{carpeta}'.", "ok")

    def _quitar_regla(self, texto: str):
        self.app.ajustes.set("reglas", [r for r in self.app.ajustes.get("reglas") if r[0] != texto])
        self._pintar_reglas()
        self.actualizar()

    def _guardar_nombres(self, e=None):
        nombres = {}
        for clave, campo in self.campos_defecto.items():
            valor = (campo.value or "").strip() or ETIQUETAS_DEFECTO[clave][0]
            campo.value = valor
            nombres[clave] = valor
        self.app.ajustes.set("carpetas_defecto", nombres)

    def _pintar_chips(self):
        self.chips.controls.clear()
        for nombre, exts in self.app.ajustes.carpetas_personalizadas:
            self.chips.controls.append(
                ft.Chip(
                    label=ft.Text(f"{nombre}: {', '.join(exts)}"),
                    leading=ft.Icon(ft.Icons.FOLDER_SPECIAL, size=18),
                    on_delete=lambda e, n=nombre: self._quitar_personalizada(n),
                )
            )

    def _anadir_personalizada(self, e):
        nombre = (self.campo_nombre.value or "").strip()
        exts = [x.strip().lower().lstrip(".") for x in (self.campo_ext.value or "").split(",") if x.strip()]
        if not nombre or not exts:
            self.notificar("Escribe el nombre de la carpeta y al menos una extensión.", "aviso")
            return
        lista = [[n, x] for n, x in self.app.ajustes.get("carpetas_personalizadas") if n != nombre]
        lista.append([nombre, exts])
        self.app.ajustes.set("carpetas_personalizadas", lista)
        self.campo_nombre.value = self.campo_ext.value = ""
        self._pintar_chips()
        self.actualizar()
        self.notificar(f"Carpeta '{nombre}' añadida.", "ok")

    def _quitar_personalizada(self, nombre: str):
        lista = [[n, x] for n, x in self.app.ajustes.get("carpetas_personalizadas") if n != nombre]
        self.app.ajustes.set("carpetas_personalizadas", lista)
        self._pintar_chips()
        self.actualizar()

    # ------------------------------------------------------------------ acciones
    async def _organizar(self, e):
        carpeta = self.selector.valor
        if not carpeta:
            self.notificar("Primero elige la carpeta a organizar.", "aviso")
            return
        self._guardar_nombres()
        self.boton_organizar.disabled = True
        self.progreso.value = 0
        self.progreso.visible = True
        self.estado.mostrar("Organizando archivos...", "trabajando", actualizar=False)
        self.actualizar()
        try:
            op = self.opciones()
            total = await asyncio.to_thread(
                organizar_archivos_en_directorio, carpeta, op["carpetas"], self._progreso,
                op["reglas"], op["por_fecha"],
            )
            self.estado.mostrar(f"Listo: {total} archivos organizados.", "ok", actualizar=False)
            self.notificar(f"{total} archivos organizados. Puedes deshacerlo cuando quieras.", "ok")
            self._pintar_resumen(await asyncio.to_thread(resumir_archivos_directorio, carpeta))
        except Exception as ex:
            logger.error(f"Error al organizar: {ex}")
            self.estado.mostrar(f"Error: {ex}", "error", actualizar=False)
        finally:
            self.boton_organizar.disabled = False
            self.progreso.visible = False
            self.actualizar()

    def _progreso(self, actual, total):
        self.progreso.value = actual / total if total else 1
        self.progreso.update()

    async def _deshacer(self, e):
        op = historial.ultima_operacion_pendiente()
        if not op:
            self.notificar("No hay operaciones para deshacer.", "info")
            return
        from app.vistas.historial import VistaHistorial
        await self.app.vista(VistaHistorial).deshacer(op["id"])

    def _pintar_resumen(self, tamanios: dict[str, float]):
        self.resumen.controls.clear()
        if not tamanios:
            self.resumen.controls.append(mensaje_vacio("La carpeta está vacía."))
            return
        ordenados = sorted(tamanios.items(), key=lambda x: x[1], reverse=True)
        total = sum(tamanios.values()) or 1
        for ext, mb in ordenados[:10]:
            self.resumen.controls.append(
                ft.Row(
                    [
                        ft.Text((ext[1:] or "sin ext.").upper(), width=80, weight=ft.FontWeight.W_500),
                        ft.ProgressBar(value=mb / total, expand=True, height=10, border_radius=5),
                        ft.Text(f"{mb:,.1f} MB", width=90, text_align=ft.TextAlign.RIGHT,
                                color=tema.TEXTO_SECUNDARIO),
                    ],
                    spacing=12,
                )
            )
        self.resumen.controls.append(
            ft.Text(f"Total: {total:,.1f} MB", weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.RIGHT)
        )
