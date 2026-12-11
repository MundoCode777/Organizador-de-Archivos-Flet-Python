import os
import time

from conftest import crear, listar
from core import historial
from core.organizador_archivos import organizar_archivos_en_directorio
from core.renombrador_archivos import realizar_renombrado_masivo


def test_organiza_por_extension(tmp_path, carpetas):
    crear(tmp_path, "a.pdf", "b.mp3", "c.jpg", "d.mp4", "e.xyz")
    n = organizar_archivos_en_directorio(str(tmp_path), carpetas)
    assert n == 5
    assert listar(tmp_path) == ["Documentos/a.pdf", "Fotos/c.jpg", "Música/b.mp3", "Otros/e.xyz", "Videos/d.mp4"]


def test_no_crea_carpetas_vacias(tmp_path, carpetas):
    crear(tmp_path, "a.pdf")
    organizar_archivos_en_directorio(str(tmp_path), carpetas)
    assert sorted(os.listdir(tmp_path)) == ["Documentos"]


def test_nunca_sobrescribe(tmp_path, carpetas):
    crear(tmp_path / "Documentos", "a.pdf", contenido="ORIGINAL")
    crear(tmp_path, "a.pdf", contenido="NUEVO")
    organizar_archivos_en_directorio(str(tmp_path), carpetas)
    assert (tmp_path / "Documentos" / "a.pdf").read_text() == "ORIGINAL"
    assert (tmp_path / "Documentos" / "a (1).pdf").read_text() == "NUEVO"


def test_reglas_por_nombre_tienen_prioridad(tmp_path, carpetas):
    crear(tmp_path, "Factura luz.pdf", "foto factura.jpg", "otro.pdf")
    organizar_archivos_en_directorio(str(tmp_path), carpetas, reglas=[["factura", "Facturas"]])
    assert listar(tmp_path) == ["Documentos/otro.pdf", "Facturas/Factura luz.pdf", "Facturas/foto factura.jpg"]


def test_subcarpetas_por_fecha(tmp_path, carpetas):
    crear(tmp_path, "vieja.jpg")
    marca = time.mktime((2024, 3, 5, 12, 0, 0, 0, 0, -1))
    os.utime(tmp_path / "vieja.jpg", (marca, marca))
    organizar_archivos_en_directorio(str(tmp_path), carpetas, por_fecha=True)
    assert listar(tmp_path) == ["Fotos/2024/03/vieja.jpg"]


def test_deshacer_organizacion_restaura_todo(tmp_path, carpetas):
    crear(tmp_path, "a.pdf", "b.mp3", "c.jpg")
    antes = listar(tmp_path)
    organizar_archivos_en_directorio(str(tmp_path), carpetas, por_fecha=True)
    op = historial.ultima_operacion_pendiente()
    assert op and op["tipo"] == "organizar"
    restaurados, omitidos = historial.deshacer_operacion(op["id"])
    assert (restaurados, omitidos) == (3, 0)
    assert listar(tmp_path) == antes
    assert sorted(os.listdir(tmp_path)) == ["a.pdf", "b.mp3", "c.jpg"]  # sin carpetas vacías


def test_deshacer_dos_veces_falla(tmp_path, carpetas):
    crear(tmp_path, "a.pdf")
    organizar_archivos_en_directorio(str(tmp_path), carpetas)
    op_id = historial.ultima_operacion_pendiente()["id"]
    historial.deshacer_operacion(op_id)
    try:
        historial.deshacer_operacion(op_id)
        assert False, "debería fallar"
    except ValueError:
        pass


def test_deshacer_omite_archivos_borrados_despues(tmp_path, carpetas):
    crear(tmp_path, "a.pdf", "b.pdf")
    organizar_archivos_en_directorio(str(tmp_path), carpetas)
    os.remove(tmp_path / "Documentos" / "a.pdf")
    restaurados, omitidos = historial.deshacer_operacion(historial.ultima_operacion_pendiente()["id"])
    assert (restaurados, omitidos) == (1, 1)


def test_renombrar_y_deshacer(tmp_path):
    crear(tmp_path, "x.txt", "y.txt")
    pares = [(str(tmp_path / "x.txt"), str(tmp_path / "doc_1.txt")),
             (str(tmp_path / "y.txt"), str(tmp_path / "doc_2.txt"))]
    assert realizar_renombrado_masivo(pares) == 2
    assert listar(tmp_path) == ["doc_1.txt", "doc_2.txt"]
    historial.deshacer_operacion(historial.ultima_operacion_pendiente()["id"])
    assert listar(tmp_path) == ["x.txt", "y.txt"]


def test_renombrar_no_sobrescribe(tmp_path):
    crear(tmp_path, "x.txt", "ocupado.txt")
    assert realizar_renombrado_masivo([(str(tmp_path / "x.txt"), str(tmp_path / "ocupado.txt"))]) == 0
    assert listar(tmp_path) == ["ocupado.txt", "x.txt"]
