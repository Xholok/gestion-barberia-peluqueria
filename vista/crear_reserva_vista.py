from PySide6.QtCore import Qt, Signal, QTimer, QDate, QLocale
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QDateEdit, QListWidget, QListWidgetItem, QButtonGroup,
    QScrollArea, QMessageBox, QAbstractItemView
)

from vista.login_vista import crear_imagen
from vista.fondo_imagen import FondoImagen, CAPA_TRABAJO

SVG_LUPA = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="#6B7280" stroke-width="2" stroke-linecap="round">'
    '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15 L20.5 20.5"/>'
    '</svg>'
)

ESPERA_BUSQUEDA = 300
COLUMNAS_HORAS = 6
COLOR_PRINCIPAL = "#4D7C0F"


class CrearReservaVista(QWidget):
    """
    Clase: CrearReservaVista
    Descripción: Pantalla para crear una reserva. A la izquierda está el
    formulario: a quién es la reserva (cliente o usuario del sistema),
    barbero o peluquero, servicio, fecha y hora. A la derecha, el panel
    lateral muestra la reserva recién creada y la agenda del barbero ese día.
    Solo muestra datos y avisa al controlador; no decide nada.
    """

    volver_solicitado = Signal()
    registro_cliente_solicitado = Signal()

    def __init__(self):
        super().__init__()
        self.__fondo = FondoImagen("gestion_reservas.jpg", CAPA_TRABAJO)
        self.__controlador = None
        self.__id_persona = None
        self.__hora_elegida = None
        self.__horas_por_boton = {}

        self.setObjectName("CrearReserva")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Crear reserva")
        self.resize(1180, 720)
        self.setMinimumSize(1060, 640)

        boton_volver = QPushButton("←  Volver a Gestión de reservas")
        boton_volver.setObjectName("botonVolver")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)

        barra_superior = QHBoxLayout()
        barra_superior.addWidget(boton_volver)
        barra_superior.addStretch()

        titulo = QLabel("Crear reserva")
        titulo.setObjectName("tituloPantalla")
        subtitulo = QLabel("Los campos marcados con * son obligatorios.")
        subtitulo.setObjectName("subtituloPantalla")

        zona_formulario = QScrollArea()
        zona_formulario.setObjectName("zonaDesplazable")
        zona_formulario.setWidgetResizable(True)
        zona_formulario.setFrameShape(QFrame.Shape.NoFrame)
        zona_formulario.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        zona_formulario.setWidget(self.__crear_formulario())
        zona_formulario.viewport().setObjectName("visorFormulario")

        self.__error_general = self.__crear_etiqueta_error()
        self.__error_general.setAlignment(Qt.AlignmentFlag.AlignRight)

        boton_cancelar = QPushButton("Cancelar")
        boton_cancelar.setObjectName("botonCancelar")
        boton_cancelar.setCursor(Qt.CursorShape.PointingHandCursor)
        boton_crear = QPushButton("Crear reserva")
        boton_crear.setObjectName("botonPrincipal")
        boton_crear.setCursor(Qt.CursorShape.PointingHandCursor)

        fila_botones = QHBoxLayout()
        fila_botones.setSpacing(12)
        fila_botones.addWidget(self.__error_general, 1)
        fila_botones.addWidget(boton_cancelar)
        fila_botones.addWidget(boton_crear)

        columna_izquierda = QVBoxLayout()
        columna_izquierda.setSpacing(4)
        columna_izquierda.addWidget(titulo)
        columna_izquierda.addWidget(subtitulo)
        columna_izquierda.addSpacing(10)
        columna_izquierda.addWidget(zona_formulario, 1)
        columna_izquierda.addSpacing(6)
        columna_izquierda.addLayout(fila_botones)

        fila_principal = QHBoxLayout()
        fila_principal.setSpacing(18)
        fila_principal.addLayout(columna_izquierda, 1)
        fila_principal.addWidget(self.__crear_panel_lateral())

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(26, 22, 26, 22)
        diseno.setSpacing(8)
        diseno.addLayout(barra_superior)
        diseno.addLayout(fila_principal, 1)

        self.__aplicar_estilo()

        self.__temporizador = QTimer(self)
        self.__temporizador.setSingleShot(True)
        self.__temporizador.setInterval(ESPERA_BUSQUEDA)
        self.__temporizador.timeout.connect(self.__buscar_ahora)

        boton_volver.clicked.connect(self.__al_presionar_cancelar)
        boton_cancelar.clicked.connect(self.__al_presionar_cancelar)
        boton_crear.clicked.connect(self.__al_presionar_crear)
        self.__campo_busqueda.textChanged.connect(self.__temporizador.start)
        self.__campo_busqueda.returnPressed.connect(self.__buscar_ahora)
        self.__lista_personas.itemClicked.connect(self.__al_elegir_persona)
        self.__boton_cambiar_persona.clicked.connect(self.__al_cambiar_persona)
        self.__boton_cliente_nuevo.clicked.connect(self.__al_presionar_cliente_nuevo)
        self.__selector_responsable.currentIndexChanged.connect(self.__al_cambiar_responsable)
        self.__selector_servicio.currentIndexChanged.connect(self.__al_cambiar_servicio)
        self.__selector_fecha.dateChanged.connect(self.__pedir_horarios)

    # ------------------------------------------------------------------
    # Construcción del formulario
    # ------------------------------------------------------------------
    def __crear_formulario(self):
        self.__campo_busqueda = QLineEdit()
        self.__campo_busqueda.setPlaceholderText("Nombre o teléfono")
        self.__campo_busqueda.setClearButtonEnabled(True)
        self.__campo_busqueda.setMaxLength(60)
        self.__campo_busqueda.addAction(
            QIcon(crear_imagen(SVG_LUPA, 18)), QLineEdit.ActionPosition.LeadingPosition
        )

        self.__boton_cliente_nuevo = QPushButton("+ Cliente nuevo")
        self.__boton_cliente_nuevo.setObjectName("botonSecundario")
        self.__boton_cliente_nuevo.setCursor(Qt.CursorShape.PointingHandCursor)

        fila_busqueda = QHBoxLayout()
        fila_busqueda.setSpacing(8)
        fila_busqueda.addWidget(self.__campo_busqueda, 1)
        fila_busqueda.addWidget(self.__boton_cliente_nuevo)

        self.__estado_busqueda = QLabel("Escriba al menos 2 letras del nombre o 3 números del teléfono.")
        self.__estado_busqueda.setObjectName("textoAyuda")
        self.__estado_busqueda.setWordWrap(True)

        self.__lista_personas = QListWidget()
        self.__lista_personas.setObjectName("listaPersonas")
        self.__lista_personas.setFixedHeight(150)
        self.__lista_personas.setCursor(Qt.CursorShape.PointingHandCursor)

        self.__texto_persona = QLabel("")
        self.__texto_persona.setObjectName("textoPersonaElegida")
        self.__texto_persona.setWordWrap(True)
        self.__texto_persona.setTextFormat(Qt.TextFormat.PlainText)
        self.__boton_cambiar_persona = QPushButton("Cambiar")
        self.__boton_cambiar_persona.setObjectName("botonEnlace")
        self.__boton_cambiar_persona.setCursor(Qt.CursorShape.PointingHandCursor)

        self.__ficha_persona = QFrame()
        self.__ficha_persona.setObjectName("fichaPersona")
        diseno_ficha = QHBoxLayout(self.__ficha_persona)
        diseno_ficha.setContentsMargins(12, 8, 8, 8)
        diseno_ficha.addWidget(self.__texto_persona, 1)
        diseno_ficha.addWidget(self.__boton_cambiar_persona)
        self.__ficha_persona.setVisible(False)

        self.__error_persona = self.__crear_etiqueta_error()

        columna_persona = QVBoxLayout()
        columna_persona.setSpacing(5)
        columna_persona.addWidget(self.__crear_etiqueta_campo("¿Para quién es la reserva? *"))
        columna_persona.addLayout(fila_busqueda)
        columna_persona.addWidget(self.__estado_busqueda)
        columna_persona.addWidget(self.__lista_personas)
        columna_persona.addWidget(self.__ficha_persona)
        columna_persona.addWidget(self.__error_persona)
        columna_persona.addStretch()

        self.__selector_responsable = QComboBox()
        self.__etiqueta_responsable = self.__crear_etiqueta_campo("Barbero o peluquero *")
        self.__texto_responsable_fijo = QLabel("")
        self.__texto_responsable_fijo.setObjectName("textoResponsableFijo")
        self.__texto_responsable_fijo.setTextFormat(Qt.TextFormat.PlainText)
        self.__texto_responsable_fijo.setVisible(False)
        self.__error_responsable = self.__crear_etiqueta_error()

        self.__selector_servicio = QComboBox()
        self.__etiqueta_duracion = QLabel("")
        self.__etiqueta_duracion.setObjectName("textoAyuda")
        self.__error_servicio = self.__crear_etiqueta_error()

        self.__selector_fecha = QDateEdit()
        self.__selector_fecha.setCalendarPopup(True)
        self.__selector_fecha.setLocale(QLocale(QLocale.Language.Spanish, QLocale.Country.Colombia))
        self.__selector_fecha.setDisplayFormat("dddd dd/MM/yyyy")
        self.__selector_fecha.setDate(QDate.currentDate())
        self.__error_fecha = self.__crear_etiqueta_error()

        columna_datos = QVBoxLayout()
        columna_datos.setSpacing(5)
        columna_datos.addWidget(self.__etiqueta_responsable)
        columna_datos.addWidget(self.__selector_responsable)
        columna_datos.addWidget(self.__texto_responsable_fijo)
        columna_datos.addWidget(self.__error_responsable)
        columna_datos.addSpacing(4)
        columna_datos.addWidget(self.__crear_etiqueta_campo("Servicio *"))
        columna_datos.addWidget(self.__selector_servicio)
        columna_datos.addWidget(self.__etiqueta_duracion)
        columna_datos.addWidget(self.__error_servicio)
        columna_datos.addSpacing(4)
        columna_datos.addWidget(self.__crear_etiqueta_campo("Fecha *"))
        columna_datos.addWidget(self.__selector_fecha)
        columna_datos.addWidget(self.__error_fecha)
        columna_datos.addStretch()

        fila_campos = QHBoxLayout()
        fila_campos.setSpacing(24)
        fila_campos.addLayout(columna_persona, 1)
        fila_campos.addLayout(columna_datos, 1)

        self.__estado_horarios = QLabel("")
        self.__estado_horarios.setObjectName("textoAyuda")
        self.__estado_horarios.setWordWrap(True)

        self.__grupo_horas = QButtonGroup(self)
        self.__grupo_horas.setExclusive(True)
        self.__grupo_horas.buttonClicked.connect(self.__al_elegir_hora)
        self.__rejilla_horas = QGridLayout()
        self.__rejilla_horas.setHorizontalSpacing(8)
        self.__rejilla_horas.setVerticalSpacing(8)

        self.__leyenda_horas = self.__crear_leyenda_horas()

        self.__etiqueta_turno = QLabel("")
        self.__etiqueta_turno.setObjectName("textoTurno")
        self.__error_hora = self.__crear_etiqueta_error()

        fila_titulo_horas = QHBoxLayout()
        fila_titulo_horas.addWidget(self.__crear_etiqueta_campo("Hora *"))
        fila_titulo_horas.addSpacing(10)
        fila_titulo_horas.addWidget(self.__estado_horarios, 1)

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaFormulario")
        diseno_tarjeta = QVBoxLayout(tarjeta)
        diseno_tarjeta.setContentsMargins(22, 18, 22, 18)
        diseno_tarjeta.setSpacing(8)
        diseno_tarjeta.addLayout(fila_campos)
        diseno_tarjeta.addSpacing(6)
        diseno_tarjeta.addLayout(fila_titulo_horas)
        diseno_tarjeta.addLayout(self.__rejilla_horas)
        diseno_tarjeta.addWidget(self.__leyenda_horas)
        diseno_tarjeta.addWidget(self.__etiqueta_turno)
        diseno_tarjeta.addWidget(self.__error_hora)

        contenido = QWidget()
        contenido.setObjectName("contenidoFormulario")
        diseno_contenido = QVBoxLayout(contenido)
        diseno_contenido.setContentsMargins(0, 0, 8, 0)
        diseno_contenido.addWidget(tarjeta)
        diseno_contenido.addStretch()
        return contenido

    def __crear_panel_lateral(self):
        self.__titulo_creada = QLabel("Reserva creada")
        self.__titulo_creada.setObjectName("tituloCreada")
        self.__codigo_creada = QLabel("")
        self.__codigo_creada.setObjectName("codigoCreada")
        self.__estado_creada = QLabel("")
        self.__estado_creada.setObjectName("insigniaEstado")
        self.__estado_creada.setProperty("estado", "Pendiente")

        fila_codigo = QHBoxLayout()
        fila_codigo.addWidget(self.__codigo_creada)
        fila_codigo.addStretch()
        fila_codigo.addWidget(self.__estado_creada)

        self.__valores_creada = {}
        rejilla = QGridLayout()
        rejilla.setHorizontalSpacing(10)
        rejilla.setVerticalSpacing(5)
        campos = [
            ("cliente", "Cliente"), ("telefono", "Teléfono"), ("servicio", "Servicio"),
            ("responsable", "Atiende"), ("fecha", "Fecha"), ("hora", "Hora"), ("creada", "Creada")
        ]
        fila = 0
        for clave, texto in campos:
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("etiquetaDetalle")
            valor = QLabel("")
            valor.setObjectName("valorDetalle")
            valor.setWordWrap(True)
            valor.setTextFormat(Qt.TextFormat.PlainText)
            rejilla.addWidget(etiqueta, fila, 0, Qt.AlignmentFlag.AlignTop)
            rejilla.addWidget(valor, fila, 1)
            self.__valores_creada[clave] = valor
            fila = fila + 1
        rejilla.setColumnStretch(1, 1)

        nota_confirmar = QLabel("Se confirma el mismo día de la reserva, desde la agenda del inicio.")
        nota_confirmar.setObjectName("textoAyuda")
        nota_confirmar.setWordWrap(True)

        self.__bloque_creada = QFrame()
        self.__bloque_creada.setObjectName("bloqueCreada")
        diseno_creada = QVBoxLayout(self.__bloque_creada)
        diseno_creada.setContentsMargins(14, 12, 14, 12)
        diseno_creada.setSpacing(6)
        diseno_creada.addWidget(self.__titulo_creada)
        diseno_creada.addLayout(fila_codigo)
        diseno_creada.addLayout(rejilla)
        diseno_creada.addWidget(nota_confirmar)
        self.__bloque_creada.setVisible(False)

        self.__titulo_agenda = QLabel("Agenda")
        self.__titulo_agenda.setObjectName("tituloAgenda")
        self.__titulo_agenda.setWordWrap(True)

        self.__lista_agenda = QListWidget()
        self.__lista_agenda.setObjectName("listaAgenda")
        self.__lista_agenda.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.__lista_agenda.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.__lista_agenda.setWordWrap(True)

        self.__agenda_vacia = QLabel("")
        self.__agenda_vacia.setObjectName("textoAyuda")
        self.__agenda_vacia.setWordWrap(True)

        panel = QFrame()
        panel.setObjectName("panelLateral")
        panel.setFixedWidth(340)
        diseno = QVBoxLayout(panel)
        diseno.setContentsMargins(16, 16, 16, 16)
        diseno.setSpacing(10)
        diseno.addWidget(self.__bloque_creada)
        diseno.addWidget(self.__titulo_agenda)
        diseno.addWidget(self.__agenda_vacia)
        diseno.addWidget(self.__lista_agenda, 1)
        return panel

    def __crear_leyenda_horas(self):
        """
        Explica los colores de los botones de hora.
        """
        leyenda = QWidget()
        leyenda.setObjectName("leyendaHoras")
        diseno = QHBoxLayout(leyenda)
        diseno.setContentsMargins(0, 2, 0, 0)
        diseno.setSpacing(14)
        muestras = [
            ("libre", "Libre"),
            ("ocupado", "Ocupado"),
            ("sin_tiempo", "No alcanza el tiempo")
        ]
        for estado, texto in muestras:
            cuadro = QLabel("")
            cuadro.setObjectName("muestraHora")
            cuadro.setProperty("estado", estado)
            cuadro.setFixedSize(14, 14)
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("textoAyuda")
            diseno.addWidget(cuadro)
            diseno.addWidget(etiqueta)
        diseno.addStretch()
        leyenda.setVisible(False)
        return leyenda

    def __crear_etiqueta_campo(self, texto):
        etiqueta = QLabel(texto)
        etiqueta.setObjectName("etiquetaCampo")
        return etiqueta

    def __crear_etiqueta_error(self):
        etiqueta = QLabel("")
        etiqueta.setObjectName("textoError")
        etiqueta.setTextFormat(Qt.TextFormat.PlainText)
        etiqueta.setWordWrap(True)
        etiqueta.setVisible(False)
        return etiqueta

    def __aplicar_estilo(self):
        estilo = """
            #CrearReserva {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E2A32, stop:1 #31414D);
            }
            #zonaDesplazable, #visorFormulario, #contenidoFormulario { background: transparent; border: none; }
            #zonaDesplazable QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
            #zonaDesplazable QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 70); border-radius: 5px; min-height: 30px;
            }
            #zonaDesplazable QScrollBar::add-line:vertical,
            #zonaDesplazable QScrollBar::sub-line:vertical { height: 0; }
            #botonVolver {
                background: transparent; color: #CBD5E1; border: none;
                font-size: 14px; padding: 8px 4px;
            }
            #botonVolver:hover { color: #FFFFFF; }
            #tituloPantalla { background: transparent; color: #FFFFFF; font-size: 28px; font-weight: bold; }
            #subtituloPantalla { background: transparent; color: #CBD5E1; font-size: 14px; }

            #tarjetaFormulario, #panelLateral {
                background-color: rgba(255, 255, 255, 18);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 14px;
            }
            #etiquetaCampo { background: transparent; color: #E2E8F0; font-size: 13px; font-weight: bold; }
            #textoAyuda { background: transparent; color: #94A3B8; font-size: 12px; }
            #textoError { background: transparent; color: #FCA5A5; font-size: 12px; }
            #textoResponsableFijo {
                background-color: rgba(255, 255, 255, 30); color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 60); border-radius: 8px;
                padding: 8px 10px; font-size: 14px; font-weight: bold;
            }
            #textoTurno { background: transparent; color: #BEF264; font-size: 14px; font-weight: bold; }

            #tarjetaFormulario QLineEdit, #tarjetaFormulario QComboBox, #tarjetaFormulario QDateEdit {
                background-color: #FFFFFF; color: #1F2937;
                border: 2px solid transparent; border-radius: 8px;
                padding: 7px 10px; font-size: 14px;
                placeholder-text-color: #9CA3AF; selection-background-color: #D9F99D;
                selection-color: #1F2937;
            }
            #tarjetaFormulario QLineEdit:focus, #tarjetaFormulario QComboBox:focus,
            #tarjetaFormulario QDateEdit:focus { border: 2px solid COLOR_PRINCIPAL; }
            #tarjetaFormulario QComboBox[conError="true"], #tarjetaFormulario QLineEdit[conError="true"],
            #tarjetaFormulario QDateEdit[conError="true"] { border: 2px solid #F87171; }
            #tarjetaFormulario QComboBox[vacio="true"] { color: #9CA3AF; }
            #tarjetaFormulario QComboBox QAbstractItemView {
                background-color: #FFFFFF; color: #1F2937;
                selection-background-color: #D9F99D; selection-color: #1F2937;
            }

            #listaPersonas {
                background-color: rgba(15, 23, 30, 90); color: #F1F5F9;
                border: none; border-radius: 8px; font-size: 13px; outline: none;
            }
            #listaPersonas::item { padding: 6px 10px; border-bottom: 1px solid rgba(255, 255, 255, 18); }
            #listaPersonas::item:hover { background-color: rgba(255, 255, 255, 22); }
            #listaPersonas::item:selected { background-color: rgba(132, 204, 22, 90); color: #FFFFFF; }
            #fichaPersona {
                background-color: rgba(132, 204, 22, 40);
                border: 1px solid rgba(190, 242, 100, 120); border-radius: 8px;
            }
            #textoPersonaElegida { background: transparent; color: #FFFFFF; font-size: 13px; font-weight: bold; }
            #botonEnlace {
                background: transparent; color: #BEF264; border: none;
                font-size: 13px; text-decoration: underline; padding: 4px;
            }
            #botonSecundario {
                background-color: transparent; color: #E2E8F0;
                border: 1px solid rgba(255, 255, 255, 90); border-radius: 8px;
                padding: 8px 12px; font-size: 13px;
            }
            #botonSecundario:hover { background-color: rgba(255, 255, 255, 25); }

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
            #leyendaHoras { background: transparent; }
            #muestraHora { border-radius: 3px; background-color: rgba(255, 255, 255, 230); }
            #muestraHora[estado="ocupado"] {
                background-color: rgba(239, 68, 68, 70); border: 1px solid rgba(248, 113, 113, 160);
            }
            #muestraHora[estado="sin_tiempo"] { background-color: rgba(255, 255, 255, 25); }
            #botonHora:checked { background-color: COLOR_PRINCIPAL; color: #FFFFFF; font-weight: bold; }

            #botonPrincipal {
                background-color: COLOR_PRINCIPAL; color: #FFFFFF; border: none;
                border-radius: 8px; padding: 11px 26px; font-size: 14px; font-weight: bold;
            }
            #botonPrincipal:hover { background-color: #5B8F12; }
            #botonPrincipal:pressed { background-color: #3F6A0C; }
            #botonCancelar {
                background-color: transparent; color: #E2E8F0;
                border: 1px solid rgba(255, 255, 255, 80); border-radius: 8px;
                padding: 11px 22px; font-size: 14px;
            }
            #botonCancelar:hover { background-color: rgba(255, 255, 255, 25); }

            #bloqueCreada {
                background-color: rgba(132, 204, 22, 30);
                border: 1px solid rgba(190, 242, 100, 110); border-radius: 10px;
            }
            #tituloCreada { background: transparent; color: #BEF264; font-size: 13px; font-weight: bold; }
            #codigoCreada { background: transparent; color: #FFFFFF; font-size: 20px; font-weight: bold; }
            #insigniaEstado {
                border-radius: 9px; padding: 3px 10px; font-size: 12px; font-weight: bold;
                background-color: rgba(251, 191, 36, 50); color: #FDE68A;
            }
            #insigniaEstado[estado="Confirmada"] { background-color: rgba(34, 197, 94, 50); color: #86EFAC; }
            #etiquetaDetalle { background: transparent; color: #94A3B8; font-size: 12px; font-weight: bold; }
            #valorDetalle { background: transparent; color: #F1F5F9; font-size: 13px; }

            #tituloAgenda { background: transparent; color: #FFFFFF; font-size: 15px; font-weight: bold; }
            #listaAgenda {
                background: transparent; color: #E2E8F0; border: none; font-size: 13px; outline: none;
            }
            #listaAgenda::item {
                background-color: rgba(15, 23, 30, 90); border-radius: 8px;
                padding: 8px 10px; margin-bottom: 6px;
            }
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

    def showEvent(self, evento):
        super().showEvent(evento)
        if self.__id_persona is None:
            self.__campo_busqueda.setFocus()

    def __buscar_ahora(self):
        self.__temporizador.stop()
        self.__controlador.buscar_personas(self.__campo_busqueda.text())

    def __al_elegir_persona(self, item):
        self.__controlador.elegir_persona(item.data(Qt.ItemDataRole.UserRole))

    def __al_cambiar_persona(self):
        self.__id_persona = None
        self.__ficha_persona.setVisible(False)
        self.__lista_personas.clearSelection()
        self.__campo_busqueda.setFocus()

    def __al_presionar_cliente_nuevo(self):
        self.__controlador.registrar_cliente_nuevo()

    def __al_cambiar_servicio(self):
        self.__marcar_vacio(self.__selector_servicio)
        self.__controlador.cambiar_servicio(self.__selector_servicio.currentData())
        self.__pedir_horarios()

    def __pedir_horarios(self):
        self.__hora_elegida = None
        self.__controlador.actualizar_horarios(
            self.__selector_responsable.currentData(),
            self.__selector_servicio.currentData(),
            self.__fecha_elegida()
        )

    def __al_elegir_hora(self, boton):
        self.__hora_elegida = self.__horas_por_boton.get(boton)
        self.__controlador.elegir_hora(self.__selector_servicio.currentData(), self.__hora_elegida)

    def __al_presionar_crear(self):
        self.__limpiar_errores()
        self.__controlador.crear_reserva(
            self.__id_persona,
            self.__selector_responsable.currentData(),
            self.__selector_servicio.currentData(),
            self.__fecha_elegida(),
            self.__hora_elegida
        )

    def __al_presionar_cancelar(self):
        self.__controlador.cancelar(self.__hay_datos())

    def __hay_datos(self):
        if self.__id_persona is not None:
            return True
        if self.__campo_busqueda.text().strip() != "":
            return True
        if self.__selector_servicio.currentData() is not None:
            return True
        return self.__hora_elegida is not None

    def __fecha_elegida(self):
        return self.__selector_fecha.date().toPython()

    # ------------------------------------------------------------------
    # Lo que el controlador le pide a la vista
    # ------------------------------------------------------------------
    def establecer_fecha_minima(self, fecha):
        self.__selector_fecha.blockSignals(True)
        minima = QDate(fecha.year, fecha.month, fecha.day)
        self.__selector_fecha.setMinimumDate(minima)
        self.__selector_fecha.setDate(minima)
        self.__selector_fecha.blockSignals(False)

    def cargar_responsables(self, opciones):
        """
        Para el administrador: lista de barberos y peluqueros para elegir.
        """
        self.__llenar_selector(self.__selector_responsable, "Elija el barbero o peluquero", opciones)

    def fijar_responsable(self, id_responsable, texto):
        """
        Para un barbero o peluquero: la reserva es para su propia agenda,
        así que en vez de la lista se muestra su nombre, sin poder cambiarlo.
        """
        self.__llenar_selector(self.__selector_responsable, "", [{"id": id_responsable, "nombre": texto}])
        self.__selector_responsable.blockSignals(True)
        self.__selector_responsable.setCurrentIndex(0)
        self.__selector_responsable.blockSignals(False)
        self.__selector_responsable.setVisible(False)
        self.__etiqueta_responsable.setText("Atiende")
        self.__texto_responsable_fijo.setText(texto)
        self.__texto_responsable_fijo.setVisible(True)

    def cargar_servicios(self, opciones):
        self.__llenar_selector(self.__selector_servicio, "Elija el servicio", opciones)
        self.__pedir_horarios()

    def mostrar_personas(self, personas, mensaje):
        self.__lista_personas.clear()
        for persona in personas:
            item = QListWidgetItem(persona["nombre"] + "\n" + persona["detalle"])
            item.setData(Qt.ItemDataRole.UserRole, persona["id_persona"])
            self.__lista_personas.addItem(item)
        self.__estado_busqueda.setText(mensaje)

    def mostrar_persona_elegida(self, id_persona, texto):
        self.__id_persona = id_persona
        self.__texto_persona.setText("✓  " + texto)
        self.__ficha_persona.setVisible(True)
        self.__error_persona.setVisible(False)

    def mostrar_duracion(self, texto):
        self.__etiqueta_duracion.setText(texto)

    def mostrar_horarios(self, opciones, mensaje):
        """
        Dibuja un botón por cada hora del día, con un color según su estado:
        libre (blanco, se puede elegir), ocupado (rojo) o sin tiempo (gris).
        Las ocupadas y sin tiempo no se pueden elegir; al pasar el mouse
        explican por qué. Solo se puede marcar una hora libre.
        """
        for boton in list(self.__horas_por_boton.keys()):
            self.__grupo_horas.removeButton(boton)
            self.__rejilla_horas.removeWidget(boton)
            boton.setParent(None)
            boton.deleteLater()
        self.__horas_por_boton = {}
        self.__hora_elegida = None

        posicion = 0
        for opcion in opciones:
            boton = QPushButton(opcion["texto"])
            boton.setObjectName("botonHora")
            boton.setProperty("estado", opcion["estado"])
            if opcion["estado"] == "libre":
                boton.setCheckable(True)
                boton.setCursor(Qt.CursorShape.PointingHandCursor)
                self.__grupo_horas.addButton(boton)
                self.__horas_por_boton[boton] = opcion["valor"]
            else:
                boton.setEnabled(False)
                boton.setToolTip(opcion["detalle"])
                self.__horas_por_boton[boton] = None
            self.__rejilla_horas.addWidget(boton, posicion // COLUMNAS_HORAS, posicion % COLUMNAS_HORAS)
            posicion = posicion + 1
        self.__estado_horarios.setText(mensaje)
        self.__leyenda_horas.setVisible(len(opciones) > 0)

    def mostrar_turno(self, texto):
        self.__etiqueta_turno.setText(texto)

    def mostrar_agenda(self, titulo, filas, mensaje_vacio):
        self.__titulo_agenda.setText(titulo)
        self.__lista_agenda.clear()
        for fila in filas:
            self.__lista_agenda.addItem(
                fila["hora"] + "\n" + fila["cliente"] + "\n" + fila["servicio"] + " · " + fila["estado"]
            )
        self.__agenda_vacia.setText(mensaje_vacio)
        self.__agenda_vacia.setVisible(len(filas) == 0 and mensaje_vacio != "")

    def mostrar_errores(self, errores):
        self.__limpiar_errores()
        if "persona" in errores:
            self.__poner_error(self.__error_persona, errores["persona"], self.__campo_busqueda)
        if "responsable" in errores:
            self.__poner_error(self.__error_responsable, errores["responsable"], self.__selector_responsable)
        if "servicio" in errores:
            self.__poner_error(self.__error_servicio, errores["servicio"], self.__selector_servicio)
        if "fecha" in errores:
            self.__poner_error(self.__error_fecha, errores["fecha"], self.__selector_fecha)
        if "hora" in errores:
            self.__poner_error(self.__error_hora, errores["hora"], None)

    def mostrar_error_general(self, mensaje):
        self.__error_general.setText(mensaje)
        self.__error_general.setVisible(True)

    def mostrar_exito(self, mensaje):
        QMessageBox.information(self, "Reservas", mensaje)

    def mostrar_aviso(self, mensaje):
        QMessageBox.information(self, "Reservas", mensaje)

    def mostrar_reserva_creada(self, reserva):
        self.__codigo_creada.setText(reserva["codigo"])
        self.__estado_creada.setText(reserva["estado"])
        self.__estado_creada.setProperty("estado", reserva["estado"])
        self.__estado_creada.style().unpolish(self.__estado_creada)
        self.__estado_creada.style().polish(self.__estado_creada)
        for clave in self.__valores_creada:
            self.__valores_creada[clave].setText(reserva[clave])
        self.__bloque_creada.setVisible(True)

    def limpiar_despues_de_crear(self):
        """
        Deja listo el formulario para otra reserva: quita la persona y la hora,
        y conserva barbero, servicio y fecha (suelen repetirse).
        """
        self.__id_persona = None
        self.__ficha_persona.setVisible(False)
        self.__campo_busqueda.clear()
        self.__temporizador.stop()
        self.__lista_personas.clear()
        self.__estado_busqueda.setText("Busque a la persona de la siguiente reserva.")
        self.__hora_elegida = None
        self.__etiqueta_turno.setText("")
        self.__limpiar_errores()

    def confirmar_descartar(self):
        respuesta = QMessageBox.question(
            self,
            "Descartar reserva",
            "Hay datos elegidos que no se han guardado.\n¿Desea descartar la reserva y salir?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        return respuesta == QMessageBox.StandardButton.Yes

    def abrir_registro_cliente(self):
        self.registro_cliente_solicitado.emit()

    def volver_a_gestion(self):
        self.volver_solicitado.emit()

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __llenar_selector(self, selector, texto_ayuda, opciones):
        """
        Llena la lista sin opción "Elija...": el texto de ayuda se ve en gris
        dentro del campo (como en el teléfono del registro) mientras no se elija nada.
        """
        selector.blockSignals(True)
        selector.clear()
        for opcion in opciones:
            selector.addItem(opcion["nombre"], opcion["id"])
        selector.setPlaceholderText(texto_ayuda)
        selector.setCurrentIndex(-1)
        selector.blockSignals(False)
        self.__marcar_vacio(selector)

    def __marcar_vacio(self, selector):
        """
        Mientras no se elija nada, el texto de ayuda se ve gris (regla
        QComboBox[vacio="true"] del estilo).
        """
        selector.setProperty("vacio", selector.currentIndex() == -1)
        self.__refrescar_estilo(selector)

    def __al_cambiar_responsable(self):
        self.__marcar_vacio(self.__selector_responsable)
        self.__pedir_horarios()

    def __poner_error(self, etiqueta, mensaje, campo):
        etiqueta.setText(mensaje)
        etiqueta.setVisible(True)
        if campo is not None:
            campo.setProperty("conError", True)
            self.__refrescar_estilo(campo)

    def __limpiar_errores(self):
        etiquetas = [
            self.__error_persona, self.__error_responsable, self.__error_servicio,
            self.__error_fecha, self.__error_hora, self.__error_general
        ]
        for etiqueta in etiquetas:
            etiqueta.setText("")
            etiqueta.setVisible(False)
        campos = [
            self.__campo_busqueda, self.__selector_responsable,
            self.__selector_servicio, self.__selector_fecha
        ]
        for campo in campos:
            campo.setProperty("conError", False)
            self.__refrescar_estilo(campo)

    def __refrescar_estilo(self, elemento):
        elemento.style().unpolish(elemento)
        elemento.style().polish(elemento)
