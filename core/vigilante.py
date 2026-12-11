"""
MODO VIGILANTE: observa una carpeta (por ejemplo Descargas) y organiza
automáticamente cada archivo nuevo que llega, según su extensión.

- Espera a que la descarga termine (ignora .crdownload, .part, etc. y espera a
  que el tamaño del archivo deje de cambiar).
- Solo organiza archivos sueltos en la carpeta, no entra en subcarpetas.
- Todo lo que mueve queda en el historial, así que se puede deshacer.
"""
from __future__ import annotations

import os
import time
import queue
import shutil
import logging
import threading

from .config import EXTENSIONES_TEMPORALES
from .historial import registrar_operacion, agregar_movimiento, crear_directorio_registrado
from .organizador_archivos import ruta_destino

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:  # pragma: no cover
    Observer = None
    FileSystemEventHandler = object

logger = logging.getLogger(__name__)

SEGUNDOS_ESTABLE = 2.0      # tiempo sin cambios de tamaño para considerar el archivo terminado
ESPERA_MAXIMA = 60 * 60     # una descarga muy grande puede tardar; se espera hasta 1 hora


def disponible() -> bool:
    return Observer is not None


def _es_temporal(nombre: str) -> bool:
    if nombre.startswith(('~$', '.')):
        return True
    ext = nombre.rsplit('.', 1)[-1].lower() if '.' in nombre else ''
    return ext in EXTENSIONES_TEMPORALES


def _esperar_archivo_completo(ruta: str, detener: threading.Event) -> bool:
    """Espera hasta que el archivo deja de crecer y se puede abrir. False si desapareció."""
    inicio = time.time()
    ultimo_tam, desde = -1, time.time()
    while not detener.is_set() and time.time() - inicio < ESPERA_MAXIMA:
        if not os.path.isfile(ruta):
            return False
        try:
            tam = os.path.getsize(ruta)
        except OSError:
            return False
        if tam != ultimo_tam:
            ultimo_tam, desde = tam, time.time()
        elif time.time() - desde >= SEGUNDOS_ESTABLE:
            try:
                with open(ruta, 'rb'):
                    return True
            except OSError:
                pass  # otro programa lo tiene bloqueado, seguir esperando
        time.sleep(0.5)
    return False


class _Manejador(FileSystemEventHandler):
    def __init__(self, carpeta: str, cola: queue.Queue):
        self.carpeta = os.path.normcase(os.path.abspath(carpeta))
        self.cola = cola

    def _encolar(self, ruta: str):
        ruta = os.path.abspath(ruta)
        # Solo archivos directamente dentro de la carpeta vigilada
        if os.path.normcase(os.path.dirname(ruta)) != self.carpeta:
            return
        if _es_temporal(os.path.basename(ruta)):
            return
        self.cola.put(ruta)

    def on_created(self, event):
        if not event.is_directory:
            self._encolar(event.src_path)

    def on_moved(self, event):
        # Los navegadores descargan como .crdownload y al terminar lo RENOMBRAN
        if not event.is_directory:
            self._encolar(event.dest_path)


class Vigilante:
    """
    Uso:
        v = Vigilante(carpeta, carpetas_config, al_organizar=callback)
        v.iniciar()
        ...
        v.detener()
    `al_organizar(nombre_archivo, carpeta_destino)` se llama cada vez que se mueve un archivo.
    """

    def __init__(self, carpeta: str, carpetas: dict, al_organizar=None, al_error=None,
                 reglas: list | None = None, por_fecha: bool = False):
        if Observer is None:
            raise RuntimeError("Falta la librería 'watchdog'. Instálala con: pip install watchdog")
        if not os.path.isdir(carpeta):
            raise ValueError(f"La carpeta no existe: {carpeta}")
        self.carpeta = os.path.abspath(carpeta)
        self.carpetas = carpetas
        self.reglas = reglas or []
        self.por_fecha = por_fecha
        self.al_organizar = al_organizar
        self.al_error = al_error
        self._cola: queue.Queue = queue.Queue()
        self._detener = threading.Event()
        self._observer = None
        self._hilo = None
        self._op_id: str | None = None
        self._en_proceso: set[str] = set()
        self.contador = 0

    @property
    def activo(self) -> bool:
        return self._observer is not None

    def iniciar(self, organizar_existentes: bool = False):
        if self.activo:
            return
        self._detener.clear()
        self._observer = Observer()
        self._observer.schedule(_Manejador(self.carpeta, self._cola), self.carpeta, recursive=False)
        self._observer.daemon = True
        self._observer.start()
        self._hilo = threading.Thread(target=self._trabajar, daemon=True)
        self._hilo.start()
        logger.info(f"Modo vigilante iniciado en {self.carpeta}")

        if organizar_existentes:
            for nombre in os.listdir(self.carpeta):
                ruta = os.path.join(self.carpeta, nombre)
                if os.path.isfile(ruta) and not _es_temporal(nombre):
                    self._cola.put(ruta)

    def detener(self):
        if not self.activo:
            return
        self._detener.set()
        self._cola.put(None)
        try:
            self._observer.stop()
            self._observer.join(timeout=3)
        except Exception:
            pass
        self._observer = None
        logger.info(f"Modo vigilante detenido. Archivos organizados: {self.contador}")

    def _trabajar(self):
        while not self._detener.is_set():
            ruta = self._cola.get()
            if ruta is None:
                break
            clave = os.path.normcase(ruta)
            if clave in self._en_proceso:
                continue
            self._en_proceso.add(clave)
            try:
                self._organizar(ruta)
            except Exception as e:
                logger.error(f"Modo vigilante: error con {ruta}: {e}")
                if self.al_error:
                    self.al_error(f"{os.path.basename(ruta)}: {e}")
            finally:
                self._en_proceso.discard(clave)

    def _organizar(self, ruta: str):
        if not _esperar_archivo_completo(ruta, self._detener):
            return
        nombre = os.path.basename(ruta)
        carpeta_destino, destino = ruta_destino(ruta, self.carpeta, self.carpetas, self.reglas, self.por_fecha)
        creada = crear_directorio_registrado(os.path.dirname(destino))
        shutil.move(ruta, destino)
        self.contador += 1
        logger.info(f"Modo vigilante: '{nombre}' -> '{carpeta_destino}'")

        # Una sola entrada de historial por sesión del vigilante
        if self._op_id is None:
            self._op_id = registrar_operacion(
                "vigilante",
                f"Modo vigilante en {self.carpeta}",
                [(ruta, destino)],
                [creada] if creada else [],
            )
        else:
            agregar_movimiento(self._op_id, ruta, destino, creada)

        if self.al_organizar:
            self.al_organizar(nombre, carpeta_destino)
