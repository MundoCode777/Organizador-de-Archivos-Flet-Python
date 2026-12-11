import os
import sys

import pytest

# Permite "import core..." y "import app..." desde las pruebas
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture(autouse=True)
def historial_temporal(tmp_path_factory, monkeypatch):
    """Cada prueba usa su propio historial (fuera de la carpeta de la prueba), nunca el del usuario."""
    import core.historial as historial
    ruta = tmp_path_factory.mktemp("historial") / "historial.json"
    monkeypatch.setattr(historial, "HISTORIAL_PATH", str(ruta))


@pytest.fixture
def carpetas():
    from core.organizador_archivos import obtener_carpetas_configuradas
    return obtener_carpetas_configuradas(
        [], {"Music": "Música", "Photos": "Fotos", "Docs": "Documentos", "Videos": "Videos"}
    )


def crear(directorio, *nombres, contenido="x"):
    os.makedirs(directorio, exist_ok=True)
    for n in nombres:
        with open(os.path.join(directorio, n), "w", encoding="utf-8") as f:
            f.write(contenido if isinstance(contenido, str) else contenido(n))


def listar(directorio):
    """Todos los archivos (rutas relativas con '/') dentro de un directorio."""
    return sorted(
        os.path.relpath(os.path.join(r, f), directorio).replace("\\", "/")
        for r, _, fs in os.walk(directorio) for f in fs
    )
