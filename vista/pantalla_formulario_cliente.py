from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QMessageBox
)

from vista.formulario_cliente import FormularioCliente
from vista.fondo_imagen import FondoImagen, CAPA_TRABAJO

ANCHO_CONTENIDO = 820


class PantallaFormularioCliente(QWidget):
    """
    Clase: PantallaFormularioCliente
    Descripción: Es el marco común de las pantallas de registrar y de modificar
    cliente: botón para volver, título, el formulario (FormularioCliente), un
    mensaje de error general y los botones Cancelar y la acción principal.
    Cada pantalla hija solo dice sus textos, su color y qué hace su botón.
    """

    def __init__(self, nombre_objeto, titulo_ventana, texto_volver, texto_titulo,
                 texto_subtitulo, texto_boton, color_principal, color_hover,
                 color_presionado, pide_autorizacion):
        super().__init__()
        self.__fondo = FondoImagen("gestion_clientes.jpg", CAPA_TRABAJO)
        self._controlador = None

        self.setObjectName(nombre_objeto)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle(titulo_ventana)
        self.resize(1020, 640)
        self.setMinimumWidth(900)

        boton_volver = QPushButton("←  " + texto_volver)
        boton_volver.setObjectName("botonVolver")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)

        barra_superior = QHBoxLayout()
        barra_superior.addWidget(boton_volver)
        barra_superior.addStretch()

        titulo = QLabel(texto_titulo)
        titulo.setObjectName("tituloPantalla")
        self._subtitulo = QLabel(texto_subtitulo)
        self._subtitulo.setObjectName("subtituloPantalla")

        self._formulario = FormularioCliente(pide_autorizacion, color_principal)

        contenedor = QWidget()
        contenedor.setObjectName("contenedorFormulario")
        contenedor.setFixedWidth(ANCHO_CONTENIDO)
        diseno_contenedor = QVBoxLayout(contenedor)
        diseno_contenedor.setContentsMargins(0, 0, 0, 0)
        diseno_contenedor.setSpacing(4)
        diseno_contenedor.addWidget(titulo)
        diseno_contenedor.addWidget(self._subtitulo)
        diseno_contenedor.addSpacing(12)
        diseno_contenedor.addWidget(self._formulario)

        fila_centrada = QHBoxLayout()
        fila_centrada.addStretch()
        fila_centrada.addWidget(contenedor)
        fila_centrada.addStretch()

        contenido = QWidget()
        contenido.setObjectName("contenidoFormulario")
        diseno_contenido = QVBoxLayout(contenido)
        diseno_contenido.setContentsMargins(0, 0, 10, 0)
        diseno_contenido.addLayout(fila_centrada)
        diseno_contenido.addStretch()

        zona_desplazable = QScrollArea()
        zona_desplazable.setObjectName("zonaDesplazable")
        zona_desplazable.setWidgetResizable(True)
        zona_desplazable.setFrameShape(QFrame.Shape.NoFrame)
        zona_desplazable.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        zona_desplazable.setWidget(contenido)
        zona_desplazable.viewport().setObjectName("visorFormulario")

        self.__error_general = QLabel("")
        self.__error_general.setObjectName("textoErrorGeneral")
        self.__error_general.setTextFormat(Qt.TextFormat.PlainText)
        self.__error_general.setWordWrap(True)
        self.__error_general.setVisible(False)
        self.__error_general.setAlignment(Qt.AlignmentFlag.AlignRight)

        boton_cancelar = QPushButton("Cancelar")
        boton_cancelar.setObjectName("botonCancelar")
        boton_cancelar.setCursor(Qt.CursorShape.PointingHandCursor)

        boton_principal = QPushButton(texto_boton)
        boton_principal.setObjectName("botonPrincipal")
        boton_principal.setCursor(Qt.CursorShape.PointingHandCursor)

        fila_botones = QHBoxLayout()
        fila_botones.setSpacing(12)
        fila_botones.addWidget(self.__error_general, 1)
        fila_botones.addWidget(boton_cancelar)
        fila_botones.addWidget(boton_principal)

        contenedor_botones = QWidget()
        contenedor_botones.setFixedWidth(ANCHO_CONTENIDO)
        diseno_botones = QVBoxLayout(contenedor_botones)
        diseno_botones.setContentsMargins(0, 0, 0, 0)
        diseno_botones.addLayout(fila_botones)

        fila_botones_centrada = QHBoxLayout()
        fila_botones_centrada.addStretch()
        fila_botones_centrada.addWidget(contenedor_botones)
        fila_botones_centrada.addStretch()

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(26, 26, 16, 22)
        diseno.setSpacing(8)
        diseno.addLayout(barra_superior)
        diseno.addWidget(zona_desplazable, 1)
        diseno.addLayout(fila_botones_centrada)

        self.__aplicar_estilo(nombre_objeto, color_principal, color_hover, color_presionado)

        boton_volver.clicked.connect(self._al_presionar_cancelar)
        boton_cancelar.clicked.connect(self._al_presionar_cancelar)
        boton_principal.clicked.connect(self._al_presionar_principal)

    def __aplicar_estilo(self, nombre_objeto, color_principal, color_hover, color_presionado):
        estilo = """
            #NOMBRE_OBJETO {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E2A32, stop:1 #31414D);
            }
            #zonaDesplazable { background: transparent; border: none; }
            #visorFormulario { background: transparent; }
            #contenidoFormulario { background: transparent; }
            #contenedorFormulario { background: transparent; }
            #zonaDesplazable QScrollBar:vertical {
                background: transparent; width: 10px; margin: 0;
            }
            #zonaDesplazable QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 70); border-radius: 5px; min-height: 30px;
            }
            #zonaDesplazable QScrollBar::add-line:vertical,
            #zonaDesplazable QScrollBar::sub-line:vertical { height: 0; }
            #zonaDesplazable QScrollBar::add-page:vertical,
            #zonaDesplazable QScrollBar::sub-page:vertical { background: transparent; }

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
            #textoErrorGeneral { background: transparent; color: #FCA5A5; font-size: 12px; }

            #botonPrincipal {
                background-color: COLOR_PRINCIPAL; color: #FFFFFF; border: none;
                border-radius: 8px; padding: 11px 26px;
                font-size: 14px; font-weight: bold;
            }
            #botonPrincipal:hover { background-color: COLOR_HOVER; }
            #botonPrincipal:pressed { background-color: COLOR_PRESIONADO; }
            #botonCancelar {
                background-color: transparent; color: #E2E8F0;
                border: 1px solid rgba(255, 255, 255, 80); border-radius: 8px;
                padding: 11px 22px; font-size: 14px;
            }
            #botonCancelar:hover { background-color: rgba(255, 255, 255, 25); }
        """
        estilo = estilo.replace("NOMBRE_OBJETO", nombre_objeto)
        estilo = estilo.replace("COLOR_PRINCIPAL", color_principal)
        estilo = estilo.replace("COLOR_HOVER", color_hover)
        estilo = estilo.replace("COLOR_PRESIONADO", color_presionado)
        self.setStyleSheet(estilo)

    # ------------------------------------------------------------------
    # Lo que comparten las pantallas hijas
    # ------------------------------------------------------------------
    def paintEvent(self, evento):
        """Pinta la foto de fondo del módulo; si no la encuentra, queda el fondo de color."""
        if not self.__fondo.pintar(self):
            super().paintEvent(evento)

    def asignar_controlador(self, controlador):
        self._controlador = controlador

    def showEvent(self, evento):
        super().showEvent(evento)
        self._formulario.enfocar_nombre()

    def _al_presionar_principal(self):
        """Cada pantalla hija dice qué hace su botón principal."""
        raise NotImplementedError

    def _al_presionar_cancelar(self):
        """Cada pantalla hija dice qué pasa al cancelar o volver."""
        raise NotImplementedError

    def _limpiar_mensajes(self):
        self._formulario.limpiar_errores()
        self.__error_general.setText("")
        self.__error_general.setVisible(False)

    def cargar_paises(self, paises, codigo_elegido):
        self._formulario.cargar_paises(paises, codigo_elegido)

    def mostrar_errores(self, errores):
        self._formulario.mostrar_errores(errores)

    def mostrar_error_general(self, mensaje):
        self.__error_general.setText(mensaje)
        self.__error_general.setVisible(True)

    def mostrar_exito(self, mensaje):
        QMessageBox.information(self, self.windowTitle(), mensaje)

    def confirmar_descartar(self):
        respuesta = QMessageBox.question(
            self,
            "Descartar datos",
            "Hay datos escritos que no se han guardado.\n¿Desea descartarlos y salir?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        return respuesta == QMessageBox.StandardButton.Yes
