"""
Tema visual de la aplicación: colores, modo claro/oscuro y medidas comunes.
Cambiando COLOR_SEMILLA se recolorea toda la app de forma coherente (Material 3).
"""
import flet as ft

COLOR_SEMILLA = ft.Colors.INDIGO

# Medidas comunes para que todo se vea alineado
RADIO = 14          # bordes redondeados de tarjetas
ESPACIO = 16        # separación entre bloques
ANCHO_MENU = 96     # ancho del menú lateral

MODOS = {
    "claro": ft.ThemeMode.LIGHT,
    "oscuro": ft.ThemeMode.DARK,
    "sistema": ft.ThemeMode.SYSTEM,
}


def _crear_tema() -> ft.Theme:
    return ft.Theme(
        color_scheme_seed=COLOR_SEMILLA,
        use_material3=True,
        visual_density=ft.VisualDensity.COMFORTABLE,
    )


def aplicar_tema(pagina: ft.Page, modo: str) -> None:
    """Configura los temas claro y oscuro y activa el modo indicado ('claro', 'oscuro' o 'sistema')."""
    pagina.theme = _crear_tema()
    pagina.dark_theme = _crear_tema()
    pagina.theme_mode = MODOS.get(modo, ft.ThemeMode.SYSTEM)


def es_oscuro(pagina: ft.Page) -> bool:
    if pagina.theme_mode == ft.ThemeMode.DARK:
        return True
    if pagina.theme_mode == ft.ThemeMode.LIGHT:
        return False
    return pagina.platform_brightness == ft.Brightness.DARK


# Colores semánticos (se adaptan solos al modo claro/oscuro)
FONDO_TARJETA = ft.Colors.with_opacity(0.45, ft.Colors.SURFACE_CONTAINER_HIGHEST)
BORDE = ft.Colors.OUTLINE_VARIANT
TEXTO_SECUNDARIO = ft.Colors.ON_SURFACE_VARIANT

COLORES_ESTADO = {
    "info": (ft.Icons.INFO_OUTLINE, ft.Colors.ON_SURFACE_VARIANT),
    "ok": (ft.Icons.CHECK_CIRCLE_OUTLINE, ft.Colors.GREEN),
    "aviso": (ft.Icons.WARNING_AMBER_ROUNDED, ft.Colors.AMBER),
    "error": (ft.Icons.ERROR_OUTLINE, ft.Colors.ERROR),
    "trabajando": (ft.Icons.HOURGLASS_TOP, ft.Colors.PRIMARY),
}
