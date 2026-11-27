from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout, QLabel, QPushButton

from vista.login_vista import crear_imagen

ESTILO_TARJETA = """
    #tarjetaOpcion {
        background-color: COLOR_NORMAL; border: none; border-radius: 12px;
    }
    #tarjetaOpcion:hover { background-color: COLOR_HOVER; }
    #tarjetaOpcion:pressed { background-color: COLOR_PRESIONADO; }
    #tarjetaOpcion:disabled {
        background-color: rgba(255, 255, 255, 22);
        border: 1px solid rgba(255, 255, 255, 40);
    }
    #tituloOpcion {
        background: transparent; color: #FFFFFF;
        font-size: 18px; font-weight: bold;
    }
    #descripcionOpcion {
        background: transparent; color: rgba(255, 255, 255, 215); font-size: 13px;
    }
    #tituloOpcionApagado {
        background: transparent; color: #94A3B8;
        font-size: 18px; font-weight: bold;
    }
    #descripcionOpcionApagada {
        background: transparent; color: #7C8A9C; font-size: 13px;
    }
"""


class TarjetaOpcion(QPushButton):
    """
    Clase: TarjetaOpcion
    Descripción: Es un botón grande con un icono, un título y una descripción.
    Cada tarjeta recibe sus colores (normal, al pasar el mouse y al presionar)
    para que cada opción se distinga. Si no está habilitada se ve apagada y no
    responde a los clics. La usan las pantallas de gestión de cada módulo.
    """

    def __init__(self, codigo_svg, titulo, descripcion, habilitada, colores):
        super().__init__()
        self.setObjectName("tarjetaOpcion")
        self.setFixedHeight(230)
        self.setMinimumWidth(200)
        self.setEnabled(habilitada)

        estilo = ESTILO_TARJETA.replace("COLOR_NORMAL", colores[0])
        estilo = estilo.replace("COLOR_HOVER", colores[1])
        estilo = estilo.replace("COLOR_PRESIONADO", colores[2])
        self.setStyleSheet(estilo)

        if habilitada:
            color_icono = "#FFFFFF"
            nombre_titulo = "tituloOpcion"
            nombre_descripcion = "descripcionOpcion"
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            color_icono = "#94A3B8"
            nombre_titulo = "tituloOpcionApagado"
            nombre_descripcion = "descripcionOpcionApagada"

        icono = QLabel()
        icono.setPixmap(crear_imagen(codigo_svg.replace("COLOR", color_icono), 56))

        etiqueta_titulo = QLabel(titulo)
        etiqueta_titulo.setObjectName(nombre_titulo)
        etiqueta_titulo.setWordWrap(True)

        etiqueta_descripcion = QLabel(descripcion)
        etiqueta_descripcion.setObjectName(nombre_descripcion)
        etiqueta_descripcion.setWordWrap(True)

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(20, 20, 20, 20)
        diseno.setSpacing(10)
        diseno.addStretch()
        for elemento in (icono, etiqueta_titulo, etiqueta_descripcion):
            elemento.setAlignment(Qt.AlignmentFlag.AlignCenter)
            elemento.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            diseno.addWidget(elemento)
        diseno.addStretch()
