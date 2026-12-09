from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMessageBox
)

from vista.tarjeta_opcion import TarjetaOpcion
from vista.fondo_imagen import FondoImagen

SVG_CREAR = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="COLOR" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/>'
    '<path d="M3.5 10 H20.5 M8 3 V7 M16 3 V7"/>'
    '<path d="M12 12.5 V18 M9.25 15.25 H14.75"/>'
    '</svg>'
)
SVG_CANCELAR = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="COLOR" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/>'
    '<path d="M3.5 10 H20.5 M8 3 V7 M16 3 V7"/>'
    '<path d="M9.5 13 L14.5 18 M14.5 13 L9.5 18"/>'
    '</svg>'
)
COLORES_CREAR = ("#4D7C0F", "#5B8F12", "#3F6A0C")
COLORES_CANCELAR = ("#B45309", "#C2610C", "#9A4507")
ANCHO_TARJETA = 300


class GestionReservasVista(QWidget):
    """
    Clase: GestionReservasVista
    Descripción: Es la pantalla del módulo de reservas. Tiene Crear reserva
    y Cancelar o reprogramar. La agenda del día
    (ver y confirmar los turnos de hoy) está en el panel principal, y cerrar
    un turno no hace falta: el programa lo finaliza solo a su hora.
    Tiene un botón para volver al panel.
    """

    volver_solicitado = Signal()
    crear_reserva_solicitada = Signal()
    cancelar_reprogramar_solicitada = Signal()
    inicio_sesion_solicitado = Signal()

    def __init__(self):
        super().__init__()
        self.__fondo = FondoImagen("gestion_reservas.jpg")
        self.__controlador = None

        self.setObjectName("GestionReservas")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Gestión de reservas")
        self.resize(1020, 640)
        self.setMinimumSize(900, 560)

        boton_volver = QPushButton("←  Volver al panel")
        boton_volver.setObjectName("botonVolver")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)

        titulo = QLabel("Gestión de reservas")
        titulo.setObjectName("tituloPantalla")
        subtitulo = QLabel("Los turnos de hoy y su confirmación están en el panel principal.")
        subtitulo.setObjectName("subtituloPantalla")

        self.__tarjeta_crear = TarjetaOpcion(
            SVG_CREAR, "Crear reserva", "Apartar un turno sin cruces", True, COLORES_CREAR
        )
        self.__tarjeta_cancelar = TarjetaOpcion(
            SVG_CANCELAR, "Cancelar o reprogramar", "Mover o cancelar citas activas", True, COLORES_CANCELAR
        )
        self.__tarjeta_crear.setFixedWidth(ANCHO_TARJETA)
        self.__tarjeta_cancelar.setFixedWidth(ANCHO_TARJETA)

        fila_opciones = QHBoxLayout()
        fila_opciones.setSpacing(20)
        fila_opciones.addWidget(self.__tarjeta_crear)
        fila_opciones.addWidget(self.__tarjeta_cancelar)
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

        self.setStyleSheet("""
            #GestionReservas {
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

        boton_volver.clicked.connect(self.__al_presionar_volver)
        self.__tarjeta_crear.clicked.connect(self.__al_presionar_crear)
        self.__tarjeta_cancelar.clicked.connect(self.__al_presionar_cancelar)

    def paintEvent(self, evento):
        """Pinta la foto de fondo; si no la encuentra, queda el fondo de color."""
        if not self.__fondo.pintar(self):
            super().paintEvent(evento)

    def asignar_controlador(self, controlador):
        self.__controlador = controlador

    def __al_presionar_volver(self):
        self.__controlador.volver_al_panel()

    def __al_presionar_crear(self):
        self.__controlador.abrir_crear_reserva()

    def __al_presionar_cancelar(self):
        self.__controlador.abrir_cancelar_reprogramar()

    def volver_al_panel(self):
        self.volver_solicitado.emit()

    def abrir_crear_reserva(self):
        self.crear_reserva_solicitada.emit()

    def abrir_cancelar_reprogramar(self):
        self.cancelar_reprogramar_solicitada.emit()

    def solicitar_inicio_sesion(self):
        self.inicio_sesion_solicitado.emit()

    def mostrar_aviso(self, mensaje):
        QMessageBox.information(self, "Gestión de reservas", mensaje)
