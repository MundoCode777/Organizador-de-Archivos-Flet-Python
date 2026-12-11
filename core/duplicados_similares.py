"""
Detección de FOTOS PARECIDAS (no solo idénticas): ráfagas, capturas repetidas,
la misma foto redimensionada o recomprimida, etc.

Usa un "hash perceptual" (dHash, hecho solo con Pillow): la imagen se reduce a 9x8 píxeles
en gris y se anota si cada píxel es más claro que el de su derecha (64 bits). Dos imágenes que
se ven casi iguales dan hashes casi iguales; la diferencia se mide en bits distintos (Hamming).
"""
from __future__ import annotations

import os
import io
import base64
import logging

from PIL import Image, ImageOps


logger = logging.getLogger(__name__)

EXTENSIONES_IMAGEN = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif'}

# Sensibilidad (distancia máxima permitida) para cada nivel del control deslizante
NIVELES_SENSIBILIDAD = {
    1: 2,   # Muy estricta: casi idénticas
    2: 5,   # Estricta
    3: 8,   # Normal (recomendada)
    4: 12,  # Amplia
    5: 16,  # Muy amplia: puede agrupar fotos solo similares
}


def disponible() -> bool:
    return True  # solo necesita Pillow


def dhash(img: Image.Image, lado: int = 8) -> int:
    """Hash perceptual de diferencias (64 bits por defecto)."""
    gris = img.convert("L").resize((lado + 1, lado), Image.LANCZOS)
    px = list(gris.getdata())
    bits = 0
    for fila in range(lado):
        for col in range(lado):
            izquierda = px[fila * (lado + 1) + col]
            derecha = px[fila * (lado + 1) + col + 1]
            bits = (bits << 1) | (izquierda > derecha)
    return bits


def distancia(a: int, b: int) -> int:
    """Número de bits distintos entre dos hashes."""
    return bin(a ^ b).count("1")


def _listar_imagenes(directorio: str) -> list[str]:
    rutas = []
    for raiz, _, archivos in os.walk(directorio):
        for archivo in archivos:
            if os.path.splitext(archivo)[1].lower() in EXTENSIONES_IMAGEN:
                rutas.append(os.path.join(raiz, archivo))
    return rutas


def _calidad(ruta: str) -> tuple[int, int]:
    """Clave para elegir la 'mejor' copia: más píxeles y, a igualdad, archivo más grande."""
    try:
        with Image.open(ruta) as img:
            pixeles = img.width * img.height
    except Exception:
        pixeles = 0
    try:
        tam = os.path.getsize(ruta)
    except OSError:
        tam = 0
    return pixeles, tam


def encontrar_imagenes_similares(directorio: str, nivel_sensibilidad: int = 3,
                                 en_progreso=None) -> dict[str, list[str]]:
    """
    Agrupa las imágenes que se ven parecidas.

    Returns:
        dict: {id_grupo: [ruta_mejor_calidad, otras_rutas...]}. La primera ruta de cada
        grupo es la de mejor calidad (más resolución), que se sugiere conservar.
    """
    if not os.path.isdir(directorio):
        return {}

    umbral = NIVELES_SENSIBILIDAD.get(nivel_sensibilidad, 8)
    rutas = _listar_imagenes(directorio)
    total = len(rutas)
    logger.info(f"Buscando imágenes similares entre {total} imágenes (umbral {umbral}).")

    hashes: list[tuple[str, int]] = []
    for i, ruta in enumerate(rutas):
        try:
            with Image.open(ruta) as img:
                img = ImageOps.exif_transpose(img)  # respetar la rotación de la cámara
                hashes.append((ruta, dhash(img)))
        except Exception as e:
            logger.warning(f"No se pudo analizar la imagen {ruta}: {e}")
        if en_progreso:
            en_progreso(i + 1, max(total, 1))

    # Agrupar con union-find: si A~B y B~C, A, B y C quedan en el mismo grupo
    padre = list(range(len(hashes)))

    def raiz(x: int) -> int:
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    for i in range(len(hashes)):
        hi = hashes[i][1]
        for j in range(i + 1, len(hashes)):
            if distancia(hi, hashes[j][1]) <= umbral:
                ri, rj = raiz(i), raiz(j)
                if ri != rj:
                    padre[rj] = ri

    grupos: dict[int, list[str]] = {}
    for i, (ruta, _) in enumerate(hashes):
        grupos.setdefault(raiz(i), []).append(ruta)

    resultado = {}
    for n, miembros in enumerate(g for g in grupos.values() if len(g) > 1):
        miembros.sort(key=_calidad, reverse=True)
        resultado[f"grupo_{n + 1}"] = miembros

    logger.info(f"Encontrados {len(resultado)} grupos de imágenes similares.")
    return resultado


def miniatura_base64(ruta: str, lado: int = 96) -> str:
    """Genera una miniatura PNG en base64 para mostrarla en la interfaz."""
    try:
        with Image.open(ruta) as img:
            img = ImageOps.exif_transpose(img)
            img.thumbnail((lado, lado))
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception:
        return ""
