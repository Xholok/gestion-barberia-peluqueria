from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QPainter, QPixmap, QLinearGradient, QColor

from vista.recursos import ruta_recurso

# Capa oscura encima de la foto para que los textos y tarjetas se lean bien.
# Va de más clara (arriba a la izquierda) a más oscura (abajo a la derecha).
# Los valores van de 0 (transparente) a 255 (negro total).
# Menús (inicio y módulos): se ve más la foto.
CAPA_MENU = (195, 230)
# Pantallas de trabajo (formularios y tablas): más oscura, para leer mejor.
CAPA_TRABAJO = (222, 242)
COLOR_CAPA = (18, 26, 32)

# Cada foto se carga del disco una sola vez y la comparten todas las
# pantallas que la usan.
_fotos_cargadas = {}


def _cargar_foto(nombre_archivo):
    if nombre_archivo not in _fotos_cargadas:
        _fotos_cargadas[nombre_archivo] = QPixmap(ruta_recurso("fondos/" + nombre_archivo))
    return _fotos_cargadas[nombre_archivo]


class FondoImagen:
    """
    Clase: FondoImagen
    Descripción: Pinta una foto de recursos/fondos/ como fondo de una
    pantalla, cubriéndola entera sin deformarla (recorta lo que sobra,
    centrado) y con una capa oscura encima para que se lea el texto.
    Guarda la foto ya ajustada al tamaño de la ventana, para no
    recalcularla cada vez que la pantalla se vuelve a dibujar.
    Si la foto no se encuentra, no pinta nada y la pantalla conserva su
    fondo de color.
    """

    def __init__(self, nombre_archivo, capa=CAPA_MENU):
        self.__original = _cargar_foto(nombre_archivo)
        self.__opacidad_inicio, self.__opacidad_final = capa
        self.__ajustada = None
        self.__tamano_ajustado = None

    def hay_imagen(self):
        return not self.__original.isNull()

    def pintar(self, pantalla):
        """
        Pinta el fondo en la pantalla. Devuelve False si no hay foto
        (para que la pantalla pinte su fondo de color normal).
        """
        if not self.hay_imagen():
            return False

        tamano = pantalla.size()
        if self.__tamano_ajustado != tamano:
            self.__ajustada = self.__ajustar(tamano)
            self.__tamano_ajustado = tamano

        pintor = QPainter(pantalla)
        pintor.drawPixmap(0, 0, self.__ajustada)

        capa = QLinearGradient(QPointF(0, 0), QPointF(tamano.width(), tamano.height()))
        capa.setColorAt(0, QColor(*COLOR_CAPA, self.__opacidad_inicio))
        capa.setColorAt(1, QColor(*COLOR_CAPA, self.__opacidad_final))
        pintor.fillRect(pantalla.rect(), capa)
        pintor.end()
        return True

    def __ajustar(self, tamano):
        escalada = self.__original.scaled(
            tamano,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation
        )
        x = (escalada.width() - tamano.width()) // 2
        y = (escalada.height() - tamano.height()) // 2
        return escalada.copy(x, y, tamano.width(), tamano.height())
