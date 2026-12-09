from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QButtonGroup

COLUMNAS = 6
COLOR_ELEGIDA = "#4D7C0F"


class SelectorHoras(QWidget):
    """
    Clase: SelectorHoras
    Descripción: Rejilla de botones de hora con su leyenda de colores:
    libre (blanco, se puede elegir), ocupado (rojo) y sin tiempo (gris).
    Las horas que no se pueden elegir explican el motivo al pasar el mouse.
    Avisa con la señal hora_elegida cuando se marca una hora libre.
    """

    hora_elegida = Signal(object)

    def __init__(self):
        super().__init__()
        self.setObjectName("selectorHoras")
        self.__horas_por_boton = {}
        self.__hora = None

        self.__grupo = QButtonGroup(self)
        self.__grupo.setExclusive(True)
        self.__rejilla = QGridLayout()
        self.__rejilla.setSpacing(8)

        self.__mensaje = QLabel("")
        self.__mensaje.setObjectName("mensajeHoras")
        self.__mensaje.setWordWrap(True)

        self.__leyenda = self.__crear_leyenda()

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(0, 0, 0, 0)
        diseno.setSpacing(8)
        diseno.addWidget(self.__mensaje)
        diseno.addLayout(self.__rejilla)
        diseno.addWidget(self.__leyenda)

        self.__aplicar_estilo()
        self.__grupo.buttonClicked.connect(self.__al_elegir)

    def mostrar(self, opciones, mensaje):
        """
        Dibuja un botón por hora. opciones: lista de {valor, texto, estado, detalle}.
        """
        for boton in list(self.__horas_por_boton.keys()):
            self.__grupo.removeButton(boton)
            self.__rejilla.removeWidget(boton)
            boton.setParent(None)
            boton.deleteLater()
        self.__horas_por_boton = {}
        self.__hora = None

        posicion = 0
        for opcion in opciones:
            boton = QPushButton(opcion["texto"])
            boton.setObjectName("botonHora")
            boton.setProperty("estado", opcion["estado"])
            if opcion["estado"] == "libre":
                boton.setCheckable(True)
                boton.setCursor(Qt.CursorShape.PointingHandCursor)
                self.__grupo.addButton(boton)
                self.__horas_por_boton[boton] = opcion["valor"]
            else:
                boton.setEnabled(False)
                boton.setToolTip(opcion["detalle"])
                self.__horas_por_boton[boton] = None
            self.__rejilla.addWidget(boton, posicion // COLUMNAS, posicion % COLUMNAS)
            posicion = posicion + 1
        self.__mensaje.setText(mensaje)
        self.__leyenda.setVisible(len(opciones) > 0)

    def hora(self):
        return self.__hora

    def __al_elegir(self, boton):
        self.__hora = self.__horas_por_boton.get(boton)
        self.hora_elegida.emit(self.__hora)

    def __crear_leyenda(self):
        leyenda = QWidget()
        leyenda.setObjectName("leyendaHoras")
        diseno = QHBoxLayout(leyenda)
        diseno.setContentsMargins(0, 2, 0, 0)
        diseno.setSpacing(14)
        for estado, texto in [("libre", "Libre"), ("ocupado", "Ocupado"), ("sin_tiempo", "No alcanza el tiempo")]:
            cuadro = QLabel("")
            cuadro.setObjectName("muestraHora")
            cuadro.setProperty("estado", estado)
            cuadro.setFixedSize(14, 14)
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("textoLeyenda")
            diseno.addWidget(cuadro)
            diseno.addWidget(etiqueta)
        diseno.addStretch()
        leyenda.setVisible(False)
        return leyenda

    def __aplicar_estilo(self):
        estilo = """
            #selectorHoras, #leyendaHoras { background: transparent; }
            #mensajeHoras, #textoLeyenda { background: transparent; color: #94A3B8; font-size: 12px; }
            #botonHora {
                background-color: rgba(255, 255, 255, 230); color: #1F2937;
                border: 2px solid transparent; border-radius: 8px;
                padding: 7px 4px; font-size: 13px;
            }
            #botonHora:hover { border: 2px solid #A3E635; }
            #botonHora[estado="ocupado"]:disabled {
                background-color: rgba(239, 68, 68, 70); color: #FECACA;
                border: 2px solid rgba(248, 113, 113, 110);
            }
            #botonHora[estado="sin_tiempo"]:disabled {
                background-color: rgba(255, 255, 255, 25); color: #94A3B8;
                border: 2px solid transparent;
            }
            #botonHora:checked { background-color: COLOR_ELEGIDA; color: #FFFFFF; font-weight: bold; }
            #muestraHora { border-radius: 3px; background-color: rgba(255, 255, 255, 230); }
            #muestraHora[estado="ocupado"] {
                background-color: rgba(239, 68, 68, 70); border: 1px solid rgba(248, 113, 113, 160);
            }
            #muestraHora[estado="sin_tiempo"] { background-color: rgba(255, 255, 255, 25); }
        """
        self.setStyleSheet(estilo.replace("COLOR_ELEGIDA", COLOR_ELEGIDA))
