"""
Genera la app de Windows y su instalador.

Uso:
    pip install -r requirements.txt pyinstaller flet-cli==0.28.3 flet-desktop==0.28.3
    python crear_exe.py                # app en dist/<NOMBRE>/ + instalador en dist/ (si hay Inno Setup)
    python crear_exe.py --un-archivo   # un solo .exe portable en dist/ (abre más lento)

El instalador se crea con Inno Setup 6 (https://jrsoftware.org/isinfo.php) usando instalador.iss.
Incluye FFmpeg (imageio-ffmpeg), así que la función de audio funciona sin instalar nada.
"""
import os
import shutil
import subprocess
import sys

NOMBRE = "Administrador de Archivos Inteligente"
VERSION = os.environ.get("VERSION", "2.1.0").lstrip("v")  # GitHub Actions la toma de la etiqueta
UN_ARCHIVO = "--un-archivo" in sys.argv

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
if not UN_ARCHIVO:
    comando.append("--onedir")  # una carpeta: abre mucho más rápido y es lo que empaqueta el instalador

print(" ".join(comando))
codigo = subprocess.call(comando)
if codigo or UN_ARCHIVO:
    sys.exit(codigo)


def buscar_iscc() -> str | None:
    """Ruta del compilador de Inno Setup (ISCC.exe), si está instalado."""
    encontrado = shutil.which("iscc")
    if encontrado:
        return encontrado
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
                 os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
        if base:
            ruta = os.path.join(base, "Inno Setup 6", "ISCC.exe")
            if os.path.isfile(ruta):
                return ruta
    return None


iscc = buscar_iscc()
if not iscc:
    print("\nInno Setup no está instalado: se creó la app en dist/ pero no el instalador.\n"
          "Instálalo con:  winget install JRSoftware.InnoSetup")
    sys.exit(0)

sys.exit(subprocess.call([iscc, f"/DVersion={VERSION}", "instalador.iss"]))
