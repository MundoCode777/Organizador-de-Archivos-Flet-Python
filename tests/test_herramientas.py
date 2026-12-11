import os
import time
import asyncio
import subprocess

import pytest
from PIL import Image

from conftest import crear, listar
from core import historial


def _imagen(ruta, tam=(300, 200)):
    img = Image.new("RGB", tam)
    px = img.load()
    for x in range(tam[0]):
        for y in range(tam[1]):
            px[x, y] = ((x * 3) % 256, (y * 5) % 256, ((x + y) * 2) % 256)
    img.save(ruta)
    return img


# ---------------------------------------------------------------- duplicados
def test_duplicados_exactos(tmp_path):
    from core.buscador_duplicados import encontrar_archivos_duplicados
    crear(tmp_path, "a.txt", "b.txt", contenido="igual")
    crear(tmp_path, "c.txt", contenido="distinto")
    grupos = asyncio.run(encontrar_archivos_duplicados(str(tmp_path)))
    assert len(grupos) == 1
    assert sorted(os.path.basename(p) for p in next(iter(grupos.values()))) == ["a.txt", "b.txt"]


def test_fotos_parecidas_y_mejor_calidad_primero(tmp_path):
    from core.duplicados_similares import encontrar_imagenes_similares
    img = _imagen(tmp_path / "original.png")
    img.resize((150, 100)).save(tmp_path / "chica.jpg", quality=70)
    Image.new("RGB", (300, 200), (10, 200, 30)).save(tmp_path / "verde.png")
    grupos = encontrar_imagenes_similares(str(tmp_path), 3)
    assert len(grupos) == 1
    grupo = next(iter(grupos.values()))
    assert [os.path.basename(p) for p in grupo] == ["original.png", "chica.jpg"]


# ---------------------------------------------------------------- imágenes
def test_redimensionar_y_convertir(tmp_path):
    from core.procesador_imagenes import redimensionar_imagenes, convertir_imagenes_formato
    _imagen(tmp_path / "foto.png")
    assert redimensionar_imagenes(str(tmp_path), str(tmp_path / "out"), None, None, 0.5) == 1
    with Image.open(tmp_path / "out" / "foto.png") as im:
        assert im.size == (150, 100)
    assert convertir_imagenes_formato(str(tmp_path), str(tmp_path / "webp"), "webp") == 1
    assert os.listdir(tmp_path / "webp") == ["foto.webp"]


# ---------------------------------------------------------------- vigilante
def test_vigilante_organiza_archivos_nuevos_y_se_deshace(tmp_path, carpetas):
    from core.vigilante import Vigilante
    v = Vigilante(str(tmp_path), carpetas, reglas=[["factura", "Facturas"]])
    v.iniciar()
    try:
        time.sleep(0.5)
        crear(tmp_path, "factura agua.pdf", "cancion.mp3")
        # simula una descarga del navegador: .crdownload y luego renombrado
        crear(tmp_path, "video.mp4.crdownload")
        time.sleep(0.5)
        os.rename(tmp_path / "video.mp4.crdownload", tmp_path / "video.mp4")
        limite = time.time() + 15
        while v.contador < 3 and time.time() < limite:
            time.sleep(0.2)
    finally:
        v.detener()
    assert listar(tmp_path) == ["Facturas/factura agua.pdf", "Música/cancion.mp3", "Videos/video.mp4"]
    historial.deshacer_operacion(historial.ultima_operacion_pendiente()["id"])
    assert sorted(os.listdir(tmp_path)) == ["cancion.mp3", "factura agua.pdf", "video.mp4"]


# ---------------------------------------------------------------- FFmpeg y audio
def test_ffmpeg_disponible_sin_instalar_nada():
    from core.ffmpeg import ruta_ffmpeg
    ruta = ruta_ffmpeg()
    assert ruta and os.path.isfile(ruta)


def test_extraer_audio(tmp_path):
    from core.ffmpeg import ruta_ffmpeg
    from core.audio import extraer_audio_videos
    videos = tmp_path / "videos"
    videos.mkdir()
    subprocess.run([ruta_ffmpeg(), "-loglevel", "error", "-f", "lavfi", "-i", "sine=duration=1",
                    "-f", "lavfi", "-i", "color=s=64x64:d=1", "-shortest", str(videos / "clip.mp4")], check=True)
    assert extraer_audio_videos(str(videos), str(tmp_path / "audio"), "mp3") == 1
    assert os.listdir(tmp_path / "audio") == ["clip.mp3"]


# ---------------------------------------------------------------- ajustes e inicio con Windows
def test_ajustes_se_guardan_y_migran(tmp_path):
    from app.ajustes import Ajustes
    ruta = str(tmp_path / "ajustes.json")
    a = Ajustes(ruta)
    a.set("tema", "oscuro")
    a.set("carpeta_vigilante", "C:/vieja")  # formato de la versión anterior
    b = Ajustes(ruta)
    assert b.get("tema") == "oscuro"
    assert b.get("carpetas_vigilante") == ["C:/vieja"]


def test_comando_inicio_windows_es_minimizado():
    from core.inicio_windows import comando_inicio, ARGUMENTO_MINIMIZADO
    assert comando_inicio().endswith(ARGUMENTO_MINIMIZADO)
    assert "main.py" in comando_inicio()
