from __future__ import annotations

import os
import shutil
import logging
from datetime import datetime

from .config import DEFAULT_FOLDERS, LOG_FILE_PATH
from .historial import ruta_unica, registrar_operacion, crear_directorio_registrado

logger = logging.getLogger(__name__)


def obtener_carpetas_configuradas(carpetas_personalizadas: list[tuple[str, list[str]]], entradas_carpetas_por_defecto: dict) -> dict[str, list[str]]:
    """
    Recupera el mapeo de nombres de carpetas a sus extensiones de archivo asociadas,
    priorizando las carpetas personalizadas.
    
    Parámetros:
    - carpetas_personalizadas (list[tuple[str, list[str]]]): Lista de tuplas (nombre_carpeta, extensiones).
    - entradas_carpetas_por_defecto (dict): Diccionario con los valores de los TextField para carpetas por defecto.
                                    Ej: {'Music': 'Música', 'Photos': 'Fotos'}

    Retorna:
    dict: Un diccionario donde las claves son nombres de carpetas y los valores son sus extensiones.
    """
    carpetas_finales = {}
    
    # 1. Añadir carpetas personalizadas primero
    for nombre_carpeta, extensiones_carpeta in carpetas_personalizadas:
        carpetas_finales[nombre_carpeta] = extensiones_carpeta

    # 2. Añadir carpetas por defecto, asegurándose de que las personalizadas prevalezcan
    #    Las extensiones de carpetas por defecto que no estén en una carpeta personalizada existente se añaden.
    #    Las carpetas por defecto que no existan se añaden completamente.
    mapeo_por_defecto = {
        entradas_carpetas_por_defecto['Music']: DEFAULT_FOLDERS['Music'],
        entradas_carpetas_por_defecto['Photos']: DEFAULT_FOLDERS['Photos'],
        entradas_carpetas_por_defecto['Docs']: DEFAULT_FOLDERS['Docs'],
        entradas_carpetas_por_defecto['Videos']: DEFAULT_FOLDERS['Videos']
    }
    
    for nombre_defecto, extensiones_defecto in mapeo_por_defecto.items():
        if nombre_defecto in carpetas_finales:
            carpetas_finales[nombre_defecto].extend([ext for ext in extensiones_defecto if ext not in carpetas_finales[nombre_defecto]])
        else:
            carpetas_finales[nombre_defecto] = extensiones_defecto
    
    carpetas_finales["Otros"] = []
    return carpetas_finales

def crear_directorios_destino(directorio_base: str, carpetas: dict) -> list[str]:
    """
    Crea directorios de destino si no existen.
    Args:
        directorio_base (str): El directorio raíz donde se crearán las carpetas.
        carpetas (dict): Un diccionario de nombres de carpetas y sus extensiones.
    Returns:
        list[str]: Las carpetas que no existían y fueron creadas (para poder deshacer).
    """
    creadas = []
    for carpeta in carpetas.keys():
        ruta_carpeta = os.path.join(directorio_base, carpeta)
        try:
            if not os.path.isdir(ruta_carpeta):
                os.makedirs(ruta_carpeta, exist_ok=True)
                creadas.append(ruta_carpeta)
                logger.info(f"Directorio creado: {ruta_carpeta}")
        except OSError as e:
            logger.error(f"Error al crear el directorio {ruta_carpeta}: {e}")
            raise
    return creadas

def carpeta_para_archivo(nombre_archivo: str, carpetas: dict, reglas: list | None = None) -> str:
    """
    Devuelve la carpeta que corresponde a un archivo.
    1. Reglas por nombre: si el nombre contiene el texto de una regla (sin importar mayúsculas),
       va a la carpeta de esa regla. Ej: ["factura", "Facturas"].
    2. Si no, según su extensión.
    """
    nombre_min = nombre_archivo.lower()
    for texto, carpeta in reglas or []:
        if texto and texto.lower() in nombre_min:
            return carpeta
    extension_archivo = nombre_archivo.split('.')[-1].lower() if '.' in nombre_archivo else ''
    for carpeta, exts in carpetas.items():
        if extension_archivo in exts:
            return carpeta
    return "Otros"

def subcarpeta_fecha(ruta_archivo: str) -> str:
    """'2026/12' según la fecha de modificación del archivo."""
    fecha = datetime.fromtimestamp(os.path.getmtime(ruta_archivo))
    return os.path.join(f"{fecha.year}", f"{fecha.month:02d}")

def ruta_destino(ruta_archivo: str, directorio_base: str, carpetas: dict,
                 reglas: list | None = None, por_fecha: bool = False) -> tuple[str, str]:
    """Calcula (nombre_carpeta, ruta_final_sin_colisiones) para un archivo."""
    nombre = os.path.basename(ruta_archivo)
    carpeta = carpeta_para_archivo(nombre, carpetas, reglas)
    directorio = os.path.join(directorio_base, carpeta)
    if por_fecha:
        directorio = os.path.join(directorio, subcarpeta_fecha(ruta_archivo))
    # ruta_unica evita sobrescribir un archivo con el mismo nombre en la carpeta destino
    return carpeta, ruta_unica(os.path.join(directorio, nombre))

def mover_archivo_unico(ruta_archivo: str, directorio_base_destino: str, carpetas: dict,
                        movimientos: list | None = None, reglas: list | None = None,
                        por_fecha: bool = False, carpetas_creadas: list | None = None):
    """
    Mueve un solo archivo a su carpeta de categoría designada.
    Si ninguna regla ni categoría coincide, lo mueve a la carpeta "Otros".
    
    Args:
        ruta_archivo (str): La ruta completa del archivo a mover.
        directorio_base_destino (str): El directorio base donde se encuentran las carpetas de destino.
        carpetas (dict): El diccionario que mapea nombres de carpetas a extensiones.
        movimientos (list, optional): Si se pasa, se añade (origen, destino) al mover (para Deshacer).
        reglas (list, optional): Reglas por nombre [[texto, carpeta], ...].
        por_fecha (bool): Crear subcarpetas año/mes dentro de cada categoría.
        carpetas_creadas (list, optional): Se añaden las carpetas nuevas que se creen (para Deshacer).
    Returns:
        bool: True si el archivo fue movido exitosamente, False en caso contrario.
    """
    nombre_archivo = os.path.basename(ruta_archivo)
    try:
        nombre_carpeta_destino, destino = ruta_destino(ruta_archivo, directorio_base_destino, carpetas,
                                                       reglas, por_fecha)
        creada = crear_directorio_registrado(os.path.dirname(destino))
        if creada and carpetas_creadas is not None:
            carpetas_creadas.append(creada)
        shutil.move(ruta_archivo, destino)
        if movimientos is not None:
            movimientos.append((ruta_archivo, destino))
        logger.info(f"Movido '{nombre_archivo}' a '{nombre_carpeta_destino}'")
        return True
    except FileNotFoundError:
        logger.warning(f"Archivo no encontrado, omitiendo: {nombre_archivo}")
        return False
    except Exception as e:
        logger.error(f"Error al mover {nombre_archivo}: {e}")
        return False

def organizar_archivos_en_directorio(dir_origen: str, carpetas: dict, en_progreso=None,
                                     reglas: list | None = None, por_fecha: bool = False):
    """
    Orquesta el proceso de organización de archivos para un directorio dado.
    
    Args:
        dir_origen (str): El directorio a organizar.
        carpetas (dict): El diccionario que mapea nombres de carpetas a extensiones.
        en_progreso (callable, optional): Una función de callback para actualizar el progreso.
                                         Se llamará con (progreso_actual, total).
        reglas (list, optional): Reglas por nombre [[texto, carpeta], ...].
        por_fecha (bool): Crear subcarpetas año/mes dentro de cada categoría.
    Retorna:
        int: Número de archivos organizados.
    """
    archivos_a_procesar = [f for f in os.listdir(dir_origen) if os.path.isfile(os.path.join(dir_origen, f))]
    total_archivos = len(archivos_a_procesar)
    logger.info(f"Iniciando organización de {total_archivos} archivos en {dir_origen}")

    contador_organizados = 0
    movimientos: list[tuple[str, str]] = []
    carpetas_creadas: list[str] = []  # solo se crean las carpetas que de verdad se usan
    try:
        for i, nombre_archivo in enumerate(archivos_a_procesar):
            ruta_archivo = os.path.join(dir_origen, nombre_archivo)
            if mover_archivo_unico(ruta_archivo, dir_origen, carpetas, movimientos,
                                   reglas, por_fecha, carpetas_creadas):
                contador_organizados += 1
            if en_progreso:
                en_progreso((i + 1), total_archivos)
    finally:
        # Se registra aunque el proceso se interrumpa, para poder deshacer lo ya movido
        registrar_operacion(
            "organizar",
            f"Organizar {contador_organizados} archivos en {dir_origen}",
            movimientos,
            carpetas_creadas,
        )

    logger.info("Organización de archivos completada.")
    return contador_organizados

def resumir_archivos_directorio(dir_origen: str) -> dict[str, float]:
    """
    Calcula el tamaño total de los archivos agrupados por sus extensiones dentro de un directorio.
    Args:
        dir_origen (str): El directorio a resumir.
    Returns:
        dict: Un diccionario donde las claves son extensiones de archivo y los valores son sus tamaños totales en MB.
    """
    tamanios_archivos = {}
    for raiz, _, archivos in os.walk(dir_origen):
        for archivo in archivos:
            ruta_archivo = os.path.join(raiz, archivo)
            if os.path.isfile(ruta_archivo):
                try:
                    ext = os.path.splitext(archivo)[1].lower()
                    tamanio = os.path.getsize(ruta_archivo) / (1024 * 1024)
                    tamanios_archivos[ext] = tamanios_archivos.get(ext, 0) + tamanio
                except OSError as e:
                    logger.warning(f"No se pudo obtener el tamaño para {ruta_archivo}: {e}")
    return tamanios_archivos
