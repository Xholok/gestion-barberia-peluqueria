from PySide6.QtCore import Qt, Signal, QDate, QLocale
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QDateEdit,
    QMessageBox, QScrollArea
)

from vista.selector_horas import SelectorHoras
from vista.fondo_imagen import FondoImagen, CAPA_TRABAJO

COLOR_PRINCIPAL = "#4D7C0F"
CAMPOS_CITA = [
    ("codigo", "Código"),
    ("cliente", "Cliente"),
    ("telefono", "Teléfono"),
    ("servicio", "Servicio"),
    ("responsable", "Atiende"),
    ("fecha", "Fecha actual"),
    ("hora", "Hora actual")
]


class ReprogramarReservaVista(QWidget):
    """
    Clase: ReprogramarReservaVista
    Descripción: Pantalla Reprogramar cita. A la izquierda muestra la cita
    tal como está; a la derecha se elige la nueva fecha y una hora libre del
    mismo barbero (con los colores de Crear reserva). No decide nada: le
    pasa cada acción al controlador.
    """

    volver_solicitado = Signal()

    def __init__(self):
        super().__init__()
        self.__fondo = FondoImagen("gestion_reservas.jpg", CAPA_TRABAJO)
        self.__controlador = None
        self.__fecha_inicial = None

        self.setObjectName("ReprogramarReserva")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Reprogramar cita")
        self.resize(1100, 660)
        self.setMinimumSize(980, 580)

        boton_volver = QPushButton("←  Volver a la lista de citas")
        boton_volver.setObjectName("botonVolver")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)
        barra_superior = QHBoxLayout()
        barra_superior.addWidget(boton_volver)
        barra_superior.addStretch()

        titulo = QLabel("Reprogramar cita")
        titulo.setObjectName("tituloPantalla")
        subtitulo = QLabel(
            "Elija la nueva fecha y una hora libre. La cita sigue con el mismo barbero "
            "y vuelve a quedar Pendiente."
        )
        subtitulo.setObjectName("subtituloPantalla")
        subtitulo.setWordWrap(True)

        fila_tarjetas = QHBoxLayout()
        fila_tarjetas.setSpacing(16)
        fila_tarjetas.addWidget(self.__crear_panel_cita())
        fila_tarjetas.addWidget(self.__crear_tarjeta_horario(), 1)

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(26, 26, 26, 26)
        diseno.setSpacing(10)
        diseno.addLayout(barra_superior)
        diseno.addWidget(titulo)
        diseno.addWidget(subtitulo)
        diseno.addSpacing(4)
        diseno.addLayout(fila_tarjetas, 1)

        self.__aplicar_estilo()

        boton_volver.clicked.connect(self.__al_presionar_volver)
        self.__boton_volver_abajo.clicked.connect(self.__al_presionar_volver)
        self.__selector_fecha.dateChanged.connect(self.__al_cambiar_fecha)
        self.__selector_horas.hora_elegida.connect(self.__al_elegir_hora)
        self.__boton_guardar.clicked.connect(self.__al_presionar_guardar)

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------
    def __crear_panel_cita(self):
        titulo = QLabel("Cita actual")
        titulo.setObjectName("tituloTarjeta")

        self.__insignia_estado = QLabel("")
        self.__insignia_estado.setObjectName("insigniaEstado")
        fila_estado = QHBoxLayout()
        fila_estado.addWidget(self.__insignia_estado)
        fila_estado.addStretch()

        self.__valores = {}
        rejilla = QGridLayout()
        rejilla.setHorizontalSpacing(12)
        rejilla.setVerticalSpacing(10)
        for fila, (clave, texto) in enumerate(CAMPOS_CITA):
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("etiquetaDetalle")
            valor = QLabel("")
            valor.setObjectName("valorDetalle")
            valor.setTextFormat(Qt.TextFormat.PlainText)
            valor.setWordWrap(True)
            rejilla.addWidget(etiqueta, fila, 0, Qt.AlignmentFlag.AlignTop)
            rejilla.addWidget(valor, fila, 1)
            self.__valores[clave] = valor
        rejilla.setColumnStretch(1, 1)

        panel = QFrame()
        panel.setObjectName("tarjeta")
        panel.setFixedWidth(340)
        diseno = QVBoxLayout(panel)
        diseno.setContentsMargins(20, 20, 20, 20)
        diseno.setSpacing(10)
        diseno.addWidget(titulo)
        diseno.addLayout(fila_estado)
        diseno.addSpacing(4)
        diseno.addLayout(rejilla)
        diseno.addStretch()
        return panel

    def __crear_tarjeta_horario(self):
        titulo = QLabel("Nuevo horario")
        titulo.setObjectName("tituloTarjeta")

        etiqueta_fecha = QLabel("Nueva fecha *")
        etiqueta_fecha.setObjectName("etiquetaCampo")
        self.__selector_fecha = QDateEdit()
        self.__selector_fecha.setObjectName("campoFecha")
        self.__selector_fecha.setCalendarPopup(True)
        self.__selector_fecha.setLocale(QLocale(QLocale.Language.Spanish, QLocale.Country.Colombia))
        self.__selector_fecha.setDisplayFormat("dddd dd/MM/yyyy")
        self.__selector_fecha.setMaximumWidth(320)
        self.__error_fecha = self.__crear_etiqueta_error()

        etiqueta_hora = QLabel("Nueva hora *")
        etiqueta_hora.setObjectName("etiquetaCampo")
        self.__selector_horas = SelectorHoras()
        self.__error_hora = self.__crear_etiqueta_error()

        self.__etiqueta_turno = QLabel("")
        self.__etiqueta_turno.setObjectName("textoTurno")

        self.__error_general = self.__crear_etiqueta_error()

        contenido = QWidget()
        contenido.setObjectName("contenidoHorario")
        diseno_contenido = QVBoxLayout(contenido)
        diseno_contenido.setContentsMargins(0, 0, 6, 0)
        diseno_contenido.setSpacing(6)
        diseno_contenido.addWidget(etiqueta_fecha)
        diseno_contenido.addWidget(self.__selector_fecha)
        diseno_contenido.addWidget(self.__error_fecha)
        diseno_contenido.addSpacing(8)
        diseno_contenido.addWidget(etiqueta_hora)
        diseno_contenido.addWidget(self.__selector_horas)
        diseno_contenido.addWidget(self.__error_hora)
        diseno_contenido.addWidget(self.__etiqueta_turno)
        diseno_contenido.addStretch()

        zona = QScrollArea()
        zona.setObjectName("zonaDesplazable")
        zona.setWidgetResizable(True)
        zona.setFrameShape(QFrame.Shape.NoFrame)
        zona.setWidget(contenido)

        self.__boton_guardar = QPushButton("Guardar nuevo horario")
        self.__boton_guardar.setObjectName("botonPrincipal")
        self.__boton_guardar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.__boton_volver_abajo = QPushButton("Volver")
        self.__boton_volver_abajo.setObjectName("botonSecundario")
        self.__boton_volver_abajo.setCursor(Qt.CursorShape.PointingHandCursor)
        fila_botones = QHBoxLayout()
        fila_botones.addWidget(self.__error_general, 1)
        fila_botones.addWidget(self.__boton_volver_abajo)
        fila_botones.addWidget(self.__boton_guardar)

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjeta")
        diseno = QVBoxLayout(tarjeta)
        diseno.setContentsMargins(20, 20, 20, 18)
        diseno.setSpacing(10)
        diseno.addWidget(titulo)
        diseno.addWidget(zona, 1)
        diseno.addLayout(fila_botones)
        return tarjeta

    def __crear_etiqueta_error(self):
        etiqueta = QLabel("")
        etiqueta.setObjectName("textoError")
        etiqueta.setWordWrap(True)
        etiqueta.setVisible(False)
        return etiqueta

    def __aplicar_estilo(self):
        estilo = """
            #ReprogramarReserva {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E2A32, stop:1 #31414D);
            }
            #zonaDesplazable, #contenidoHorario { background: transparent; border: none; }
            #zonaDesplazable > QWidget > QWidget { background: transparent; }
            #botonVolver {
                background: transparent; color: #CBD5E1; border: none;
                font-size: 14px; padding: 8px 4px;
            }
            #botonVolver:hover { color: #FFFFFF; }
            #tituloPantalla { background: transparent; color: #FFFFFF; font-size: 28px; font-weight: bold; }
            #subtituloPantalla { background: transparent; color: #CBD5E1; font-size: 14px; }
            #tarjeta {
                background-color: rgba(255, 255, 255, 18);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 14px;
            }
            #tituloTarjeta { background: transparent; color: #FFFFFF; font-size: 17px; font-weight: bold; }
            #etiquetaCampo { background: transparent; color: #E2E8F0; font-size: 13px; font-weight: bold; }
            #etiquetaDetalle { background: transparent; color: #94A3B8; font-size: 12px; font-weight: bold; }
            #valorDetalle { background: transparent; color: #F1F5F9; font-size: 13px; }
            #textoError { background: transparent; color: #FCA5A5; font-size: 12px; }
            #textoTurno { background: transparent; color: #BEF264; font-size: 14px; font-weight: bold; }
            #insigniaEstado {
                border-radius: 9px; padding: 3px 10px; font-size: 12px; font-weight: bold;
                background-color: rgba(251, 191, 36, 50); color: #FDE68A;
            }
            #insigniaEstado[estado="Confirmada"] { background-color: rgba(34, 197, 94, 50); color: #86EFAC; }
            #campoFecha {
                background-color: #FFFFFF; color: #1F2937;
                border: 2px solid transparent; border-radius: 8px;
                padding: 7px 10px; font-size: 14px;
            }
            #campoFecha:focus { border: 2px solid COLOR_PRINCIPAL; }
            #campoFecha[conError="true"] { border: 2px solid #F87171; }
            #botonPrincipal {
                background-color: COLOR_PRINCIPAL; color: #FFFFFF; border: none;
                border-radius: 8px; padding: 11px 26px; font-size: 14px; font-weight: bold;
            }
            #botonPrincipal:hover { background-color: #5B8F12; }
            #botonPrincipal:pressed { background-color: #3F6A0C; }
            #botonSecundario {
                background-color: transparent; color: #E2E8F0;
                border: 1px solid rgba(255, 255, 255, 80); border-radius: 8px;
                padding: 11px 22px; font-size: 14px;
            }
            #botonSecundario:hover { background-color: rgba(255, 255, 255, 25); }
        """
        self.setStyleSheet(estilo.replace("COLOR_PRINCIPAL", COLOR_PRINCIPAL))

    # ------------------------------------------------------------------
    # Eventos de la pantalla
    # ------------------------------------------------------------------
    def paintEvent(self, evento):
        """Pinta la foto de fondo del módulo; si no la encuentra, queda el fondo de color."""
        if not self.__fondo.pintar(self):
            super().paintEvent(evento)

    def asignar_controlador(self, controlador):
        self.__controlador = controlador

    def __al_cambiar_fecha(self):
        self.__limpiar_errores()
        self.__controlador.actualizar_horarios(self.__fecha_elegida())

    def __al_elegir_hora(self, hora):
        self.__limpiar_errores()
        self.__controlador.elegir_hora(hora)

    def __al_presionar_guardar(self):
        self.__limpiar_errores()
        self.__controlador.guardar(self.__fecha_elegida(), self.__selector_horas.hora())

    def __al_presionar_volver(self):
        hay_cambios = (
            self.__selector_horas.hora() is not None
            or self.__fecha_elegida() != self.__fecha_inicial
        )
        self.__controlador.cancelar(hay_cambios)

    def __fecha_elegida(self):
        return self.__selector_fecha.date().toPython()

    # ------------------------------------------------------------------
    # Lo que el controlador le pide a la vista
    # ------------------------------------------------------------------
    def mostrar_cita(self, cita):
        for clave in self.__valores:
            self.__valores[clave].setText(cita[clave])
        self.__insignia_estado.setText(cita["estado"])
        self.__insignia_estado.setProperty("estado", cita["estado"])
        self.__refrescar_estilo(self.__insignia_estado)

    def establecer_fecha_minima(self, fecha):
        self.__selector_fecha.blockSignals(True)
        self.__selector_fecha.setMinimumDate(QDate(fecha.year, fecha.month, fecha.day))
        self.__selector_fecha.blockSignals(False)

    def fijar_fecha(self, fecha):
        self.__selector_fecha.blockSignals(True)
        self.__selector_fecha.setDate(QDate(fecha.year, fecha.month, fecha.day))
        self.__selector_fecha.blockSignals(False)
        self.__fecha_inicial = fecha

    def mostrar_horarios(self, opciones, mensaje):
        self.__selector_horas.mostrar(opciones, mensaje)

    def mostrar_turno(self, texto):
        self.__etiqueta_turno.setText(texto)

    def mostrar_errores(self, errores):
        self.__limpiar_errores()
        if "fecha" in errores:
            self.__error_fecha.setText(errores["fecha"])
            self.__error_fecha.setVisible(True)
            self.__selector_fecha.setProperty("conError", True)
            self.__refrescar_estilo(self.__selector_fecha)
        if "hora" in errores:
            self.__error_hora.setText(errores["hora"])
            self.__error_hora.setVisible(True)

    def mostrar_error_general(self, mensaje):
        QMessageBox.warning(self, "Reprogramar cita", mensaje)

    def mostrar_exito(self, mensaje):
        QMessageBox.information(self, "Reprogramar cita", mensaje)

    def confirmar_descartar(self):
        respuesta = QMessageBox.question(
            self,
            "Descartar cambios",
            "Eligió un horario nuevo que no se ha guardado.\n¿Desea salir sin reprogramar la cita?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        return respuesta == QMessageBox.StandardButton.Yes

    def volver_a_lista(self):
        self.volver_solicitado.emit()

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __limpiar_errores(self):
        for etiqueta in (self.__error_fecha, self.__error_hora, self.__error_general):
            etiqueta.setText("")
            etiqueta.setVisible(False)
        self.__selector_fecha.setProperty("conError", False)
        self.__refrescar_estilo(self.__selector_fecha)

    def __refrescar_estilo(self, elemento):
        elemento.style().unpolish(elemento)
        elemento.style().polish(elemento)
