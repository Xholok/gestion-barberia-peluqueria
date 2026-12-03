import os
import sys

from PySide6.QtGui import QIcon


def ruta_recurso(nombre):
    """
    Devuelve la ruta completa de un archivo de la carpeta recursos/.
    Funciona igual al ejecutar con Python (python main.py) y desde el .exe:
    PyInstaller copia los recursos a una carpeta propia y guarda su ruta
    en sys._MEIPASS.
    """
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, "recursos", nombre)


def icono_aplicacion():
    """Icono del programa (logo de la barbería) para las ventanas."""
    return QIcon(ruta_recurso("logo.ico"))
