# Define los tipo de archivos predeterminados en las carpetas
# y la ruta del archivo de log centralizado.

DEFAULT_FOLDERS = {
    'Music': ['mp3', 'wav', 'flac', 'ogg', 'aac', 'wma', 'opus','acc'],
    'Photos': ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp', 'svg', 'raw', 'heic','eps'],
    'Docs': ['txt', 'pdf', 'docx', 'xlsx', 'pptx', 'csv', 'odt', 'rtf', 'md', 'epub','psd'],
    'Videos': ['mp4', 'mkv', 'mov', 'avi', 'wmv', 'flv', 'webm', 'mpeg', '3gp', 'm4v'],
}


# Historial de operaciones (para "Deshacer"). Se guarda en la carpeta del usuario
# para que funcione igual desde el código y desde el .exe.
import os as _os
CARPETA_DATOS_USUARIO = _os.path.join(_os.path.expanduser("~"), ".administrador_archivos")
HISTORIAL_PATH = _os.path.join(CARPETA_DATOS_USUARIO, "historial.json")
AJUSTES_PATH = _os.path.join(CARPETA_DATOS_USUARIO, "ajustes.json")

# Registro de actividad (en la carpeta del usuario: dentro del .exe no se puede escribir)
LOG_FILE_PATH = _os.path.join(CARPETA_DATOS_USUARIO, "registro.log")
MAX_OPERACIONES_HISTORIAL = 50

# Extensiones de archivos temporales de descargas que el Modo Vigilante ignora
EXTENSIONES_TEMPORALES = {'crdownload', 'part', 'partial', 'tmp', 'download', 'opdownload', '!ut'}