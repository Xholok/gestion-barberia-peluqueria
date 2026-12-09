from PySide6.QtCore import Qt, Signal, QTimer, QDate, QLocale
from PySide6.QtGui import QIcon, QColor
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox,
    QDateEdit, QCheckBox, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QMessageBox
)

from vista.login_vista import crear_imagen
from vista.dialogo_motivo_cancelacion import DialogoMotivoCancelacion
from vista.fondo_imagen import FondoImagen, CAPA_TRABAJO

SVG_LUPA = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="#6B7280" stroke-width="2" stroke-linecap="round">'
    '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15 L20.5 20.5"/>'
    '</svg>'
)
ESPERA_BUSQUEDA = 300
COLUMNA_MARCA = 0
COLUMNA_RESPONSABLE = 6
ENCABEZADOS = ["", "Fecha", "Hora", "Cliente", "Teléfono", "Servicio", "Atiende", "Estado"]
CLAVES = [None, "fecha", "hora", "cliente", "telefono", "servicio", "responsable", "estado"]
COLORES_ESTADO = {"Pendiente": "#FDE68A", "Confirmada": "#86EFAC"}


class CancelarReprogramarVista(QWidget):
    """
    Clase: CancelarReprogramarVista
    Descripción: Pantalla Cancelar o reprogramar citas. Arriba están los
    filtros (cliente, desde, hasta y, para el administrador, barbero); en
    el centro la tabla de citas Pendientes y Confirmadas con una casilla
    para marcarlas; abajo los botones Reprogramar (una cita) y Cancelar
    citas (una o varias). No decide nada: le pasa cada acción al controlador.
    """

    volver_solicitado = Signal()
    reprogramar_solicitado = Signal(int)

    def __init__(self):
        super().__init__()
        self.__fondo = FondoImagen("gestion_reservas.jpg", CAPA_TRABAJO)
        self.__controlador = None
        self.__llenando_tabla = False

        self.setObjectName("CancelarReprogramar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Cancelar o reprogramar citas")
        self.resize(1100, 660)
        self.setMinimumSize(980, 580)

        boton_volver = QPushButton("←  Volver a Gestión de reservas")
        boton_volver.setObjectName("botonVolver")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)
        barra_superior = QHBoxLayout()
        barra_superior.addWidget(boton_volver)
        barra_superior.addStretch()

        titulo = QLabel("Cancelar o reprogramar citas")
        titulo.setObjectName("tituloPantalla")
        subtitulo = QLabel(
            "Busque las citas pendientes y confirmadas por cliente o por fechas. "
            "Marque una para reprogramarla, o varias para cancelarlas de una vez."
        )
        subtitulo.setObjectName("subtituloPantalla")
        subtitulo.setWordWrap(True)

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(26, 26, 26, 26)
        diseno.setSpacing(10)
        diseno.addLayout(barra_superior)
        diseno.addWidget(titulo)
        diseno.addWidget(subtitulo)
        diseno.addSpacing(4)
        diseno.addWidget(self.__crear_tarjeta(), 1)

        self.__aplicar_estilo()

        self.__temporizador = QTimer(self)
        self.__temporizador.setSingleShot(True)
        self.__temporizador.setInterval(ESPERA_BUSQUEDA)
        self.__temporizador.timeout.connect(self.__buscar_ahora)

        boton_volver.clicked.connect(self.__al_presionar_volver)
        self.__campo_busqueda.textChanged.connect(self.__temporizador.start)
        self.__campo_busqueda.returnPressed.connect(self.__buscar_ahora)
        self.__fecha_desde.dateChanged.connect(self.__buscar_ahora)
        self.__fecha_hasta.dateChanged.connect(self.__buscar_ahora)
        self.__selector_responsable.currentIndexChanged.connect(self.__buscar_ahora)
        self.__tabla.itemChanged.connect(self.__al_cambiar_marca)
        self.__tabla.cellClicked.connect(self.__al_tocar_fila)
        self.__casilla_todas.clicked.connect(self.__al_marcar_todas)
        self.__boton_reprogramar.clicked.connect(self.__al_presionar_reprogramar)
        self.__boton_cancelar.clicked.connect(self.__al_presionar_cancelar)

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------
    def __crear_tarjeta(self):
        self.__campo_busqueda = QLineEdit()
        self.__campo_busqueda.setObjectName("campoFiltro")
        self.__campo_busqueda.setPlaceholderText("Nombre o teléfono del cliente")
        self.__campo_busqueda.setClearButtonEnabled(True)
        self.__campo_busqueda.setMaxLength(60)
        self.__campo_busqueda.addAction(
            QIcon(crear_imagen(SVG_LUPA, 18)), QLineEdit.ActionPosition.LeadingPosition
        )

        self.__fecha_desde = self.__crear_selector_fecha()
        self.__fecha_hasta = self.__crear_selector_fecha()

        self.__selector_responsable = QComboBox()
        self.__selector_responsable.setObjectName("campoFiltro")
        self.__selector_responsable.addItem("Todos", None)

        fila_filtros = QHBoxLayout()
        fila_filtros.setSpacing(12)
        fila_filtros.addLayout(self.__columna("Cliente", self.__campo_busqueda), 3)
        fila_filtros.addLayout(self.__columna("Desde", self.__fecha_desde), 2)
        fila_filtros.addLayout(self.__columna("Hasta", self.__fecha_hasta), 2)
        self.__columna_responsable = self.__columna("Barbero o peluquero", self.__selector_responsable)
        fila_filtros.addLayout(self.__columna_responsable, 2)

        self.__etiqueta_estado = QLabel("")
        self.__etiqueta_estado.setObjectName("etiquetaEstado")
        self.__etiqueta_estado.setTextFormat(Qt.TextFormat.PlainText)
        self.__etiqueta_estado.setWordWrap(True)

        self.__tabla = QTableWidget(0, len(ENCABEZADOS))
        self.__tabla.setObjectName("tablaCitas")
        self.__tabla.setHorizontalHeaderLabels(ENCABEZADOS)
        self.__tabla.verticalHeader().setVisible(False)
        self.__tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.__tabla.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.__tabla.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.__tabla.setShowGrid(False)
        self.__tabla.setAlternatingRowColors(True)
        self.__tabla.setWordWrap(False)
        self.__tabla.setCursor(Qt.CursorShape.PointingHandCursor)
        self.__tabla.verticalHeader().setDefaultSectionSize(40)
        encabezado = self.__tabla.horizontalHeader()
        encabezado.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        encabezado.setHighlightSections(False)
        anchos = {0: 36, 1: 122, 2: 178, 4: 132, 5: 124, 6: 140, 7: 100}
        for columna in range(len(ENCABEZADOS)):
            if columna in anchos:
                encabezado.setSectionResizeMode(columna, QHeaderView.ResizeMode.Interactive)
                encabezado.resizeSection(columna, anchos[columna])
            else:
                encabezado.setSectionResizeMode(columna, QHeaderView.ResizeMode.Stretch)
        encabezado.setSectionResizeMode(COLUMNA_MARCA, QHeaderView.ResizeMode.Fixed)

        self.__casilla_todas = QCheckBox("Marcar todas")
        self.__casilla_todas.setObjectName("casillaTodas")
        self.__casilla_todas.setCursor(Qt.CursorShape.PointingHandCursor)
        self.__etiqueta_marcadas = QLabel("")
        self.__etiqueta_marcadas.setObjectName("etiquetaEstado")
        self.__boton_reprogramar = QPushButton("Reprogramar")
        self.__boton_reprogramar.setObjectName("botonReprogramar")
        self.__boton_reprogramar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.__boton_reprogramar.setToolTip("Marque una sola cita para moverla a otra fecha u hora.")
        self.__boton_cancelar = QPushButton("Cancelar citas")
        self.__boton_cancelar.setObjectName("botonCancelarCitas")
        self.__boton_cancelar.setCursor(Qt.CursorShape.PointingHandCursor)

        fila_acciones = QHBoxLayout()
        fila_acciones.setSpacing(12)
        fila_acciones.addWidget(self.__casilla_todas)
        fila_acciones.addWidget(self.__etiqueta_marcadas)
        fila_acciones.addStretch()
        fila_acciones.addWidget(self.__boton_reprogramar)
        fila_acciones.addWidget(self.__boton_cancelar)

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaLista")
        diseno_tarjeta = QVBoxLayout(tarjeta)
        diseno_tarjeta.setContentsMargins(20, 18, 20, 18)
        diseno_tarjeta.setSpacing(10)
        diseno_tarjeta.addLayout(fila_filtros)
        diseno_tarjeta.addWidget(self.__etiqueta_estado)
        diseno_tarjeta.addWidget(self.__tabla, 1)
        diseno_tarjeta.addLayout(fila_acciones)
        self.__actualizar_botones()
        return tarjeta

    def __crear_selector_fecha(self):
        selector = QDateEdit()
        selector.setObjectName("campoFiltro")
        selector.setCalendarPopup(True)
        selector.setLocale(QLocale(QLocale.Language.Spanish, QLocale.Country.Colombia))
        selector.setDisplayFormat("ddd dd/MM/yyyy")
        return selector

    def __columna(self, texto, campo):
        etiqueta = QLabel(texto)
        etiqueta.setObjectName("etiquetaCampo")
        columna = QVBoxLayout()
        columna.setSpacing(4)
        columna.addWidget(etiqueta)
        columna.addWidget(campo)
        return columna

    def __aplicar_estilo(self):
        self.setStyleSheet("""
            #CancelarReprogramar {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E2A32, stop:1 #31414D);
            }
            #botonVolver {
                background: transparent; color: #CBD5E1; border: none;
                font-size: 14px; padding: 8px 4px;
            }
            #botonVolver:hover { color: #FFFFFF; }
            #tituloPantalla { background: transparent; color: #FFFFFF; font-size: 28px; font-weight: bold; }
            #subtituloPantalla { background: transparent; color: #CBD5E1; font-size: 14px; }
            #tarjetaLista {
                background-color: rgba(255, 255, 255, 18);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 14px;
            }
            #etiquetaCampo { background: transparent; color: #E2E8F0; font-size: 13px; font-weight: bold; }
            #etiquetaEstado { background: transparent; color: #CBD5E1; font-size: 12px; }
            #campoFiltro {
                background-color: #FFFFFF; color: #1F2937;
                border: 2px solid transparent; border-radius: 8px;
                padding: 7px 10px; font-size: 14px;
                placeholder-text-color: #9CA3AF; selection-background-color: #D9F99D;
                selection-color: #1F2937;
            }
            #campoFiltro:focus { border: 2px solid #4D7C0F; }
            QComboBox#campoFiltro QAbstractItemView {
                background-color: #FFFFFF; color: #1F2937;
                selection-background-color: #D9F99D; selection-color: #1F2937;
            }

            #tablaCitas {
                background-color: rgba(15, 23, 30, 90);
                alternate-background-color: rgba(255, 255, 255, 12);
                color: #F1F5F9; border: none; border-radius: 10px;
                font-size: 13px; outline: none;
            }
            #tablaCitas::item { padding: 0 6px; border: none; }
            #tablaCitas::item:hover { background-color: rgba(255, 255, 255, 22); }
            #tablaCitas::indicator {
                width: 14px; height: 14px; border-radius: 4px;
                background-color: #FFFFFF; border: 2px solid #FFFFFF;
            }
            #tablaCitas::indicator:checked { background-color: #DC2626; }
            #tablaCitas QHeaderView::section {
                background-color: rgba(15, 23, 30, 160); color: #BEF264;
                border: none; padding: 8px 10px;
                font-size: 13px; font-weight: bold;
            }
            #tablaCitas QTableCornerButton::section { background: transparent; border: none; }
            #tablaCitas QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
            #tablaCitas QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 70); border-radius: 4px; min-height: 30px;
            }
            #tablaCitas QScrollBar::add-line:vertical, #tablaCitas QScrollBar::sub-line:vertical { height: 0; }

            #casillaTodas { background: transparent; color: #E2E8F0; font-size: 13px; spacing: 8px; }
            #casillaTodas::indicator {
                width: 12px; height: 12px; border-radius: 4px;
                background-color: #FFFFFF; border: 3px solid #FFFFFF;
            }
            #casillaTodas::indicator:checked { background-color: #DC2626; }
            #botonReprogramar {
                background-color: #4D7C0F; color: #FFFFFF; border: none;
                border-radius: 8px; padding: 10px 22px; font-size: 14px; font-weight: bold;
            }
            #botonReprogramar:hover { background-color: #5B8F12; }
            #botonReprogramar:disabled { background-color: rgba(77, 124, 15, 80); color: #A3B18A; }
            #botonCancelarCitas {
                background-color: #DC2626; color: #FFFFFF; border: none;
                border-radius: 8px; padding: 10px 22px; font-size: 14px; font-weight: bold;
            }
            #botonCancelarCitas:hover { background-color: #B91C1C; }
            #botonCancelarCitas:disabled { background-color: rgba(220, 38, 38, 80); color: #FCA5A5; }
        """)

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
        self.__campo_busqueda.setFocus()

    def __buscar_ahora(self):
        self.__temporizador.stop()
        if self.__controlador is None:
            return
        self.__controlador.buscar(
            self.__campo_busqueda.text(),
            self.__fecha_desde.date().toPython(),
            self.__fecha_hasta.date().toPython(),
            self.__selector_responsable.currentData()
        )

    def __al_tocar_fila(self, fila, columna):
        """Tocar cualquier parte de la fila marca o desmarca su casilla."""
        if columna == COLUMNA_MARCA:
            return
        item = self.__tabla.item(fila, COLUMNA_MARCA)
        if item is None:
            return
        if item.checkState() == Qt.CheckState.Checked:
            item.setCheckState(Qt.CheckState.Unchecked)
        else:
            item.setCheckState(Qt.CheckState.Checked)

    def __al_cambiar_marca(self, item):
        if not self.__llenando_tabla and item.column() == COLUMNA_MARCA:
            self.__actualizar_botones()

    def __al_marcar_todas(self, marcar):
        if marcar:
            estado = Qt.CheckState.Checked
        else:
            estado = Qt.CheckState.Unchecked
        self.__llenando_tabla = True
        for fila in range(self.__tabla.rowCount()):
            self.__tabla.item(fila, COLUMNA_MARCA).setCheckState(estado)
        self.__llenando_tabla = False
        self.__actualizar_botones()

    def __al_presionar_reprogramar(self):
        self.__controlador.reprogramar_seleccionada(self.__ids_marcados())

    def __al_presionar_cancelar(self):
        self.__controlador.cancelar_seleccionadas(self.__ids_marcados())

    def __al_presionar_volver(self):
        self.__controlador.volver()

    # ------------------------------------------------------------------
    # Lo que el controlador le pide a la vista
    # ------------------------------------------------------------------
    def fijar_rango(self, desde, hasta):
        for selector, fecha in ((self.__fecha_desde, desde), (self.__fecha_hasta, hasta)):
            selector.blockSignals(True)
            selector.setDate(QDate(fecha.year, fecha.month, fecha.day))
            selector.blockSignals(False)

    def cargar_responsables(self, opciones):
        self.__selector_responsable.blockSignals(True)
        self.__selector_responsable.clear()
        self.__selector_responsable.addItem("Todos", None)
        for opcion in opciones:
            self.__selector_responsable.addItem(opcion["texto"], opcion["valor"])
        self.__selector_responsable.blockSignals(False)

    def ocultar_filtro_responsable(self):
        for posicion in range(self.__columna_responsable.count()):
            self.__columna_responsable.itemAt(posicion).widget().setVisible(False)

    def buscar_inicial(self):
        self.__buscar_ahora()

    def mostrar_citas(self, citas, mostrar_responsable):
        """
        Llena la tabla. Conserva marcadas las citas que lo estaban antes
        (por ejemplo, cuando la tabla se refresca sola cada minuto).
        """
        marcadas = set(self.__ids_marcados())
        self.__llenando_tabla = True
        self.__tabla.setRowCount(len(citas))
        for fila, cita in enumerate(citas):
            marca = QTableWidgetItem("")
            marca.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            if cita["id_reserva"] in marcadas:
                marca.setCheckState(Qt.CheckState.Checked)
            else:
                marca.setCheckState(Qt.CheckState.Unchecked)
            marca.setData(Qt.ItemDataRole.UserRole, cita["id_reserva"])
            self.__tabla.setItem(fila, COLUMNA_MARCA, marca)
            for columna in range(1, len(CLAVES)):
                item = QTableWidgetItem(cita[CLAVES[columna]])
                item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                item.setToolTip(cita[CLAVES[columna]])
                if CLAVES[columna] == "estado":
                    item.setForeground(QColor(COLORES_ESTADO.get(cita["estado"], "#F1F5F9")))
                self.__tabla.setItem(fila, columna, item)
        self.__tabla.setColumnHidden(COLUMNA_RESPONSABLE, not mostrar_responsable)
        self.__llenando_tabla = False
        self.__actualizar_botones()

    def mostrar_estado(self, mensaje):
        self.__etiqueta_estado.setText(mensaje)

    def mostrar_aviso(self, mensaje):
        QMessageBox.information(self, "Cancelar o reprogramar", mensaje)

    def pedir_motivo_cancelacion(self, cantidad):
        """
        Muestra la ventana del motivo. Devuelve el texto escrito, o None si
        la persona eligió no cancelar.
        """
        dialogo = DialogoMotivoCancelacion(self, cantidad)
        if dialogo.exec() == DialogoMotivoCancelacion.DialogCode.Accepted:
            return dialogo.motivo()
        return None

    def abrir_reprogramar(self, id_reserva):
        self.reprogramar_solicitado.emit(id_reserva)

    def volver_a_gestion(self):
        self.volver_solicitado.emit()

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __ids_marcados(self):
        ids = []
        for fila in range(self.__tabla.rowCount()):
            item = self.__tabla.item(fila, COLUMNA_MARCA)
            if item is not None and item.checkState() == Qt.CheckState.Checked:
                ids.append(item.data(Qt.ItemDataRole.UserRole))
        return ids

    def __actualizar_botones(self):
        cantidad = len(self.__ids_marcados())
        total = self.__tabla.rowCount()
        self.__boton_reprogramar.setEnabled(cantidad == 1)
        self.__boton_cancelar.setEnabled(cantidad > 0)
        if cantidad == 0:
            self.__etiqueta_marcadas.setText("")
            self.__boton_cancelar.setText("Cancelar citas")
        elif cantidad == 1:
            self.__etiqueta_marcadas.setText("1 marcada")
            self.__boton_cancelar.setText("Cancelar 1 cita")
        else:
            self.__etiqueta_marcadas.setText(str(cantidad) + " marcadas")
            self.__boton_cancelar.setText("Cancelar " + str(cantidad) + " citas")
        self.__casilla_todas.blockSignals(True)
        self.__casilla_todas.setChecked(total > 0 and cantidad == total)
        self.__casilla_todas.setEnabled(total > 0)
        self.__casilla_todas.blockSignals(False)
