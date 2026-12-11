import os
import subprocess
import logging
from pathlib import Path
from typing import List, Tuple, Optional
import shutil

from .ffmpeg import ruta_ffmpeg

logger = logging.getLogger(__name__)

# Formatos de audio soportados
FORMATOS_AUDIO_SOPORTADOS = ['mp3', 'wav', 'flac', 'aac', 'ogg', 'm4a']

def verificar_ffmpeg() -> bool:
    """True si hay un FFmpeg utilizable (instalado o incluido con la app)."""
    return ruta_ffmpeg() is not None

def obtener_comando_ffmpeg() -> str:
    """Ruta del ejecutable de FFmpeg que se va a usar."""
    return ruta_ffmpeg() or 'ffmpeg'

def es_archivo_video_simple(ruta_archivo: str) -> bool:
    """
    Detecta videos por extensión y tamaño (método de respaldo).
    """
    try:
        # Extensiones de video comunes
        extensiones_video = {
            '.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm', 
            '.m4v', '.3gp', '.ogv', '.ts', '.mts', '.vob', '.f4v',
            '.mpg', '.mpeg', '.m2v', '.divx', '.xvid'
        }
        
        extension = Path(ruta_archivo).suffix.lower()
        tamaño_mb = os.path.getsize(ruta_archivo) / (1024 * 1024)
        
        # Si tiene extensión de video
        if extension in extensiones_video:
            return True
        
        # Si no tiene extensión pero es grande y contiene "video" en el nombre
        if extension == '' and tamaño_mb > 10:
            nombre = os.path.basename(ruta_archivo).lower()
            if 'video' in nombre or tamaño_mb > 100:  # Archivos grandes sin extensión
                return True
        
        return False
        
    except Exception:
        return False

def obtener_todos_archivos_multimedia(directorio: str) -> List[str]:
    """
    Encuentra archivos multimedia con múltiples métodos.
    """
    videos_encontrados = []
    
    logger.info(f"\nBUSCANDO VIDEOS EN: {directorio}")
    
    try:
        # Verificar directorio
        if not os.path.exists(directorio):
            logger.info(f"ERROR: Directorio no existe: {directorio}")
            return []
        
        # Obtener archivos
        archivos = os.listdir(directorio)
        logger.info(f"Total de archivos: {len(archivos)}")
        
        # Verificar FFmpeg
        ffmpeg_disponible = verificar_ffmpeg()
        comando_ffmpeg = obtener_comando_ffmpeg()
        
        for archivo in archivos:
            ruta_completa = os.path.join(directorio, archivo)
            
            if os.path.isfile(ruta_completa):
                tamaño_mb = os.path.getsize(ruta_completa) / (1024 * 1024)
                extension = Path(archivo).suffix.lower()
                
                logger.info(f"\nANALIZANDO: {archivo}")
                logger.info(f"   Extension: {extension if extension else 'Sin extension'}")
                logger.info(f"   Tamaño: {tamaño_mb:.1f} MB")
                
                es_video = False
                
                # Método 1: Detección simple por extensión/tamaño
                if es_archivo_video_simple(ruta_completa):
                    logger.info("   DETECTADO como video (metodo simple)")
                    es_video = True
                
                # Método 2: Verificar con FFmpeg si está disponible
                elif ffmpeg_disponible:
                    try:
                        logger.info("   Verificando con FFmpeg...")
                        comando = [
                            comando_ffmpeg, '-i', ruta_completa, '-t', '1', '-f', 'null', '-'
                        ]
                        
                        resultado = subprocess.run(comando, capture_output=True, text=True, 
                                                 timeout=30,
                                                 creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
                        
                        # Si FFmpeg puede procesar el archivo, es multimedia
                        if 'Video:' in resultado.stderr or 'Audio:' in resultado.stderr:
                            logger.info("   CONFIRMADO como video (FFmpeg)")
                            es_video = True
                        else:
                            logger.info("   No es video segun FFmpeg")
                    
                    except Exception as e:
                        logger.info(f"   Error con FFmpeg: {e}")
                        # Fallback al método simple
                        if es_archivo_video_simple(ruta_completa):
                            logger.info("   DETECTADO como video (metodo simple - fallback)")
                            es_video = True
                
                if es_video:
                    videos_encontrados.append(ruta_completa)
                else:
                    logger.info("   No es video")
        
        logger.info(f"\nRESULTADO: {len(videos_encontrados)} videos encontrados")
        
        if videos_encontrados:
            logger.info("Videos detectados:")
            for video in videos_encontrados:
                logger.info(f"   - {os.path.basename(video)}")
        else:
            logger.info("NO SE ENCONTRARON VIDEOS")
            logger.info("Verificar:")
            logger.info("   - Que los archivos sean videos validos")
            logger.info("   - FFmpeg este instalado correctamente")
        
        return videos_encontrados
        
    except Exception as e:
        logger.info(f"ERROR: {e}")
        return []

def obtener_archivos_video(directorio: str) -> List[str]:
    """Alias para compatibilidad."""
    return obtener_todos_archivos_multimedia(directorio)

def extraer_audio_individual(ruta_video: str, ruta_audio: str, formato_audio: str = 'mp3', 
                           calidad: str = '192k') -> bool:
    """
    Extrae audio usando FFmpeg con manejo robusto.
    """
    try:
        logger.info(f"\nEXTRAYENDO AUDIO:")
        logger.info(f"Video: {os.path.basename(ruta_video)}")
        logger.info(f"Audio: {os.path.basename(ruta_audio)}")
        logger.info(f"Formato: {formato_audio}")
        
        # Obtener comando FFmpeg
        comando_ffmpeg = obtener_comando_ffmpeg()
        
        # Construir comando
        comando = [
            comando_ffmpeg,
            '-i', ruta_video,           # Archivo de entrada
            '-vn',                      # Sin video
            '-acodec', 'libmp3lame',    # Codec de audio (por defecto MP3)
            '-ab', calidad,             # Bitrate
            '-y',                       # Sobrescribir archivo de salida
            ruta_audio                  # Archivo de salida
        ]
        
        # Ajustar según formato
        if formato_audio == 'wav':
            comando[comando.index('-acodec') + 1] = 'pcm_s16le'
            # Remover bitrate para WAV
            if '-ab' in comando:
                idx = comando.index('-ab')
                comando.pop(idx)  # Remover -ab
                comando.pop(idx)  # Remover valor
        elif formato_audio == 'flac':
            comando[comando.index('-acodec') + 1] = 'flac'
        elif formato_audio == 'aac':
            comando[comando.index('-acodec') + 1] = 'aac'
        
        logger.info("Ejecutando FFmpeg...")
        
        # Ejecutar comando
        resultado = subprocess.run(comando, capture_output=True, text=True, 
                                 timeout=300,
                                 creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        
        if resultado.returncode == 0:
            # Verificar archivo creado
            if os.path.exists(ruta_audio) and os.path.getsize(ruta_audio) > 0:
                tamaño_audio = os.path.getsize(ruta_audio) / (1024 * 1024)
                logger.info(f"EXITO: Audio extraido ({tamaño_audio:.2f} MB)")
                return True
            else:
                logger.info("ERROR: Archivo no se creo")
                return False
        else:
            logger.info(f"ERROR FFmpeg:")
            logger.info(f"   Stderr: {resultado.stderr[:200]}...")
            return False
            
    except subprocess.TimeoutExpired:
        logger.info("ERROR: Timeout - archivo muy grande")
        return False
    except Exception as e:
        logger.info(f"ERROR: {e}")
        return False

def extraer_audio_videos(directorio_origen: str, directorio_destino: str, 
                        formato_audio: str = 'mp3', calidad: str = '192k',
                        callback_progreso: Optional[callable] = None) -> int:
    """
    Extrae audio con manejo robusto de errores.
    """
    logger.info(f"\nINICIANDO EXTRACCION")
    logger.info(f"Origen: {directorio_origen}")
    logger.info(f"Destino: {directorio_destino}")
    logger.info(f"Formato: {formato_audio}")
    
    # Buscar videos (sin requerir FFmpeg estrictamente)
    archivos_video = obtener_todos_archivos_multimedia(directorio_origen)
    
    if not archivos_video:
        logger.info("NO SE ENCONTRARON VIDEOS")
        return 0
    
    # Crear directorio destino
    try:
        os.makedirs(directorio_destino, exist_ok=True)
        logger.info(f"Directorio destino listo")
    except Exception as e:
        logger.info(f"Error creando directorio: {e}")
        return 0
    
    # Procesar videos
    extraidos_exitosamente = 0
    total_archivos = len(archivos_video)
    
    logger.info(f"\nPROCESANDO {total_archivos} VIDEO(S)")
    
    for indice, ruta_video in enumerate(archivos_video, 1):
        try:
            logger.info(f"\n[{indice}/{total_archivos}] Procesando:")
            
            # Generar nombre de audio
            nombre_base = Path(ruta_video).stem
            if not nombre_base:
                nombre_base = f"audio_{indice}"
            
            nombre_audio = f"{nombre_base}.{formato_audio}"
            ruta_audio = os.path.join(directorio_destino, nombre_audio)
            
            # Extraer audio
            if extraer_audio_individual(ruta_video, ruta_audio, formato_audio, calidad):
                extraidos_exitosamente += 1
                logger.info(f"COMPLETADO: {nombre_audio}")
            else:
                logger.info(f"FALLO: {os.path.basename(ruta_video)}")
            
            # Callback progreso
            if callback_progreso:
                callback_progreso(indice, total_archivos)
                
        except Exception as e:
            logger.info(f"ERROR: {e}")
    
    logger.info(f"\nEXTRACCION COMPLETADA")
    logger.info(f"Exitosos: {extraidos_exitosamente}")
    logger.info(f"Fallidos: {total_archivos - extraidos_exitosamente}")
    
    return extraidos_exitosamente

def obtener_info_video(ruta_video: str) -> dict:
    """Obtiene información básica."""
    try:
        return {
            'duracion': 0,
            'tamaño': os.path.getsize(ruta_video) if os.path.exists(ruta_video) else 0,
            'bitrate': 0,
            'codec_audio': 'Desconocido',
            'canales': 0,
            'sample_rate': 0
        }
    except:
        return {}

def validar_parametros_extraccion(directorio_origen: str, directorio_destino: str, 
                                 formato_audio: str) -> Tuple[bool, str]:
    """Valida parámetros básicos."""
    if not directorio_origen or not os.path.isdir(directorio_origen):
        return False, "Directorio de origen inválido"
    
    if not directorio_destino:
        return False, "Directorio de destino requerido"
    
    if formato_audio not in FORMATOS_AUDIO_SOPORTADOS:
        return False, f"Formato no soportado: {formato_audio}"
    
    return True, ""

def convertir_audio_con_pydub(ruta_entrada: str, ruta_salida: str, formato_salida: str) -> bool:
    """Función de compatibilidad."""
    return False