"""
Genera el ejecutable de Windows en dist/.

Uso:
    pip install -r requirements.txt pyinstaller flet-cli==0.28.3
    python crear_exe.py

Incluye FFmpeg (imageio-ffmpeg), así que la función de audio funciona sin instalar nada.
"""
import os
import subprocess
import sys

NOMBRE = "Administrador de Archivos Inteligente"
VERSION = os.environ.get("VERSION", "2.0.0").lstrip("v")  # GitHub Actions la toma de la etiqueta

os.chdir(os.path.dirname(os.path.abspath(__file__)))

comando = [
    sys.executable, "-m", "flet_cli.cli", "pack", "main.py",
    "--name", NOMBRE,
    "--icon", os.path.join("assets", "app.ico"),
    "--add-data", f"assets{os.pathsep}assets",
    "--hidden-import", "pystray._win32",
    "--product-name", NOMBRE,
    "--file-description", NOMBRE,
    "--product-version", VERSION,
    "--file-version", VERSION,
    "--copyright", "SAVC16 y MundoCode777",
    # Cada argumento extra de PyInstaller va en su propio --pyinstaller-build-args=
    "--pyinstaller-build-args=--collect-binaries=imageio_ffmpeg",
    "--pyinstaller-build-args=--exclude-module=numpy",
    "--pyinstaller-build-args=--exclude-module=matplotlib",
    "-y",
]
print(" ".join(comando))
sys.exit(subprocess.call(comando))
