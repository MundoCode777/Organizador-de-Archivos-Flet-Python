"""
Historial de operaciones para poder DESHACER organizaciones y renombrados.

Cada operación guarda la lista de movimientos (ruta_original -> ruta_nueva).
Deshacer consiste en devolver cada archivo a su ruta original, en orden inverso.
"""
from __future__ import annotations

import os
import json
import uuid
import shutil
import logging
import threading
from datetime import datetime

from .config import HISTORIAL_PATH, MAX_OPERACIONES_HISTORIAL

logger = logging.getLogger(__name__)
_lock = threading.RLock()


def ruta_unica(ruta: str) -> str:
    """Si la ruta ya existe devuelve 'nombre (1).ext', 'nombre (2).ext', ... para no sobrescribir."""
    if not os.path.exists(ruta):
        return ruta
    base, ext = os.path.splitext(ruta)
    i = 1
    while os.path.exists(f"{base} ({i}){ext}"):
        i += 1
    return f"{base} ({i}){ext}"


def crear_directorio_registrado(directorio: str) -> str | None:
    """
    Crea un directorio (y sus padres). Devuelve la carpeta de más arriba que NO existía
    (para poder borrarla al deshacer), o None si ya existía.
    """
    directorio = os.path.abspath(directorio)
    primera_nueva = None
    actual = directorio
    while not os.path.exists(actual):
        primera_nueva = actual
        padre = os.path.dirname(actual)
        if padre == actual:
            break
        actual = padre
    os.makedirs(directorio, exist_ok=True)
    return primera_nueva


def _borrar_vacias(carpeta: str) -> None:
    """Borra la carpeta y sus subcarpetas solo si están vacías (nunca borra archivos)."""
    if not os.path.isdir(carpeta):
        return
    for raiz, dirs, _ in os.walk(carpeta, topdown=False):
        for d in dirs:
            try:
                os.rmdir(os.path.join(raiz, d))
            except OSError:
                pass
    try:
        os.rmdir(carpeta)
    except OSError:
        pass


def _leer() -> list[dict]:
    try:
        with open(HISTORIAL_PATH, "r", encoding="utf-8") as f:
            datos = json.load(f)
            return datos if isinstance(datos, list) else []
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, OSError) as e:
        logger.error(f"No se pudo leer el historial: {e}")
        return []


def _guardar(operaciones: list[dict]) -> None:
    os.makedirs(os.path.dirname(HISTORIAL_PATH), exist_ok=True)
    tmp = HISTORIAL_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(operaciones[-MAX_OPERACIONES_HISTORIAL:], f, ensure_ascii=False, indent=2)
    os.replace(tmp, HISTORIAL_PATH)


def registrar_operacion(tipo: str, descripcion: str, movimientos: list[tuple[str, str]],
                        carpetas_creadas: list[str] | None = None) -> str | None:
    """
    Guarda una operación en el historial. Devuelve su id (o None si no hubo movimientos).
    """
    if not movimientos:
        return None
    op = {
        "id": uuid.uuid4().hex[:8],
        "tipo": tipo,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "descripcion": descripcion,
        "movimientos": [list(m) for m in movimientos],
        "carpetas_creadas": carpetas_creadas or [],
        "deshecha": False,
    }
    with _lock:
        ops = _leer()
        ops.append(op)
        _guardar(ops)
    logger.info(f"Operación registrada en historial: {tipo} ({len(movimientos)} archivos)")
    return op["id"]


def agregar_movimiento(op_id: str, origen: str, destino: str, carpeta_creada: str | None = None) -> None:
    """Añade un movimiento a una operación existente (usado por el Modo Vigilante)."""
    with _lock:
        ops = _leer()
        for op in ops:
            if op["id"] == op_id:
                op["movimientos"].append([origen, destino])
                if carpeta_creada:
                    op.setdefault("carpetas_creadas", []).append(carpeta_creada)
                _guardar(ops)
                return


def listar_operaciones() -> list[dict]:
    """Devuelve las operaciones, de la más reciente a la más antigua."""
    with _lock:
        return list(reversed(_leer()))


def deshacer_operacion(op_id: str) -> tuple[int, int]:
    """
    Devuelve los archivos de una operación a su ubicación original.
    Retorna (restaurados, omitidos). Un archivo se omite si ya no existe en su
    ruta nueva (se movió o borró después). Si la ruta original está ocupada,
    se restaura con un nombre alternativo para no sobrescribir nada.
    """
    with _lock:
        ops = _leer()
        op = next((o for o in ops if o["id"] == op_id), None)
        if op is None:
            raise ValueError("La operación no existe en el historial.")
        if op.get("deshecha"):
            raise ValueError("Esta operación ya fue deshecha.")

        restaurados, omitidos = 0, 0
        for origen, destino in reversed(op["movimientos"]):
            if not os.path.exists(destino):
                logger.warning(f"Deshacer: no se encontró '{destino}', se omite.")
                omitidos += 1
                continue
            try:
                os.makedirs(os.path.dirname(origen), exist_ok=True)
                final = ruta_unica(origen)
                shutil.move(destino, final)
                restaurados += 1
            except OSError as e:
                logger.error(f"Deshacer: error al mover '{destino}' a '{origen}': {e}")
                omitidos += 1

        # Borrar carpetas que creó la operación y que quedaron vacías (también año/mes)
        for carpeta in op.get("carpetas_creadas", []):
            _borrar_vacias(carpeta)

        op["deshecha"] = True
        _guardar(ops)

    logger.info(f"Operación {op_id} deshecha: {restaurados} restaurados, {omitidos} omitidos.")
    return restaurados, omitidos


def ultima_operacion_pendiente() -> dict | None:
    """La operación más reciente que aún se puede deshacer."""
    for op in listar_operaciones():
        if not op.get("deshecha"):
            return op
    return None


def limpiar_historial() -> None:
    with _lock:
        _guardar([])
