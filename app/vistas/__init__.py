"""
Pantallas de la aplicación. El orden de VISTAS es el orden del menú lateral.
Para añadir una pantalla nueva: crea un archivo aquí con una clase que herede de Vista
y añádela a esta lista.
"""
from app.vistas.organizar import VistaOrganizar
from app.vistas.vigilante import VistaVigilante
from app.vistas.duplicados import VistaDuplicados
from app.vistas.imagenes import VistaImagenes
from app.vistas.renombrar import VistaRenombrar
from app.vistas.pdfs import VistaPdfs
from app.vistas.audio import VistaAudio
from app.vistas.historial import VistaHistorial

VISTAS = [
    VistaOrganizar,
    VistaVigilante,
    VistaDuplicados,
    VistaImagenes,
    VistaRenombrar,
    VistaPdfs,
    VistaAudio,
    VistaHistorial,
]
