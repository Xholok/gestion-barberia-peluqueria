from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMessageBox
)

from vista.tarjeta_opcion import TarjetaOpcion
from vista.fondo_imagen import FondoImagen

SVG_REGISTRAR = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="COLOR" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="9" cy="8" r="3.4"/>'
    '<path d="M2.5 20 C2.5 16.5 5.4 14.2 9 14.2 C12.6 14.2 15.5 16.5 15.5 20"/>'
    '<path d="M19 8 V14 M16 11 H22"/>'
    '</svg>'
)
SVG_CONSULTAR = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="COLOR" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="10.5" cy="10.5" r="6"/>'
    '<path d="M15 15 L20.5 20.5"/>'
    '</svg>'
)

COLORES_REGISTRAR = ("#15803D", "#16A34A", "#166534")
COLORES_CONSULTAR = ("#1D4ED8", "#2563EB", "#1E40AF")
ANCHO_TARJETA = 300


class GestionClientesVista(QWidget):
    """
    Clase: GestionClientesVista
    Descripción: Es la pantalla del módulo de clientes. Muestra dos opciones,
    cada una con su color: registrar cliente y consultar clientes. Modificar
    y eliminar no tienen botón propio: se hacen desde Consultar clientes,
    después de elegir al cliente (siempre hay que buscarlo primero).
    También tiene un botón para volver al panel.
    """

    volver_solicitado = Signal()
    registro_cliente_solicitado = Signal()
    inicio_sesion_solicitado = Signal()
    consulta_clientes_solicitada = Signal()

    def __init__(self):
        super().__init__()
        self.__fondo = FondoImagen("gestion_clientes.jpg")
        self.__controlador = None

        self.setObjectName("GestionClientes")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Gestión de clientes")
        self.resize(1020, 640)
        self.setMinimumSize(900, 560)

        boton_volver = QPushButton("←  Volver al panel")
        boton_volver.setObjectName("botonVolver")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)

        titulo = QLabel("Gestión de clientes")
        titulo.setObjectName("tituloPantalla")

        subtitulo = QLabel("Elija qué desea hacer con los clientes.")
        subtitulo.setObjectName("subtituloPantalla")

        self.__tarjeta_registrar = TarjetaOpcion(
            SVG_REGISTRAR, "Registrar cliente", "Agregar un cliente nuevo", True,
            COLORES_REGISTRAR
        )
        self.__tarjeta_consultar = TarjetaOpcion(
            SVG_CONSULTAR, "Consultar clientes", "Ver, modificar o eliminar un cliente", True,
            COLORES_CONSULTAR
        )
        self.__tarjeta_registrar.setFixedWidth(ANCHO_TARJETA)
        self.__tarjeta_consultar.setFixedWidth(ANCHO_TARJETA)

        fila_opciones = QHBoxLayout()
        fila_opciones.setSpacing(20)
        fila_opciones.addWidget(self.__tarjeta_registrar)
        fila_opciones.addWidget(self.__tarjeta_consultar)
        fila_opciones.addStretch()

        barra_superior = QHBoxLayout()
        barra_superior.addWidget(boton_volver)
        barra_superior.addStretch()

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(26, 26, 26, 26)
        diseno.addLayout(barra_superior)
        diseno.addStretch(1)
        diseno.addWidget(titulo)
        diseno.addWidget(subtitulo)
        diseno.addSpacing(24)
        diseno.addLayout(fila_opciones)
        diseno.addStretch(2)

        self.__aplicar_estilo()

        boton_volver.clicked.connect(self.__al_presionar_volver)
        self.__tarjeta_registrar.clicked.connect(self.__al_presionar_registrar)
        self.__tarjeta_consultar.clicked.connect(self.__al_presionar_consultar)

    def __aplicar_estilo(self):
        self.setStyleSheet("""
            #GestionClientes {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E2A32, stop:1 #31414D);
            }
            #botonVolver {
                background: transparent; color: #CBD5E1; border: none;
                font-size: 14px; padding: 8px 4px;
            }
            #botonVolver:hover { color: #FFFFFF; }
            #tituloPantalla {
                background: transparent; color: #FFFFFF;
                font-size: 28px; font-weight: bold;
            }
            #subtituloPantalla {
                background: transparent; color: #CBD5E1; font-size: 14px;
            }
        """)

    def paintEvent(self, evento):
        """Pinta la foto de fondo; si no la encuentra, queda el fondo de color."""
        if not self.__fondo.pintar(self):
            super().paintEvent(evento)

    def asignar_controlador(self, controlador):
        self.__controlador = controlador

    def __al_presionar_volver(self):
        self.__controlador.volver_al_panel()

    def __al_presionar_registrar(self):
        self.__controlador.abrir_registro_cliente()

    def __al_presionar_consultar(self):
        self.__controlador.abrir_consulta_clientes()

    def volver_al_panel(self):
        self.volver_solicitado.emit()

    def abrir_formulario_registro(self):
        self.registro_cliente_solicitado.emit()

    def solicitar_inicio_sesion(self):
        self.inicio_sesion_solicitado.emit()

    def abrir_consulta(self):
        self.consulta_clientes_solicitada.emit()

    def mostrar_aviso(self, mensaje):
        QMessageBox.information(self, "Gestión de clientes", mensaje)