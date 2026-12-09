from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QIcon, QColor
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QMessageBox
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

class ConsultaClientesVista(QWidget):
    """
    Clase: ConsultaClientesVista
    Descripción: Pantalla Consultar clientes. A la izquierda muestra la búsqueda
    y la tabla de resultados; a la derecha, el detalle del cliente elegido con
    los botones Modificar, Eliminar o Reactivar. Es la única puerta para
    modificar y eliminar, porque siempre hay que encontrar al cliente primero.
    No decide nada: le pasa cada acción al controlador.
    """

    volver_solicitado = Signal()
    modificar_solicitado = Signal(int)

    def __init__(self):
        super().__init__()
        self.__fondo = FondoImagen("gestion_clientes.jpg", CAPA_TRABAJO)
        self.__controlador = None
        self.__id_en_detalle = None

        self.setObjectName("ConsultaClientes")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Consultar clientes")
        self.resize(1100, 660)
        self.setMinimumSize(980, 580)

        boton_volver = QPushButton("←  Volver a Gestión de clientes")
        boton_volver.setObjectName("botonVolver")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)

        barra_superior = QHBoxLayout()
        barra_superior.addWidget(boton_volver)
        barra_superior.addStretch()

        titulo = QLabel("Consultar clientes")
        titulo.setObjectName("tituloPantalla")
        subtitulo = QLabel(
            "Busque por nombre o teléfono y elija un cliente para ver sus datos, modificarlo o eliminarlo."
        )
        subtitulo.setObjectName("subtituloPantalla")

        contenedor = QWidget()
        contenedor.setObjectName("contenedorLista")
        contenedor.setMaximumWidth(1180)
        diseno_contenedor = QVBoxLayout(contenedor)
        diseno_contenedor.setContentsMargins(0, 0, 0, 0)
        diseno_contenedor.setSpacing(4)
        diseno_contenedor.addWidget(titulo)
        diseno_contenedor.addWidget(subtitulo)
        diseno_contenedor.addSpacing(12)

        fila_tarjetas = QHBoxLayout()
        fila_tarjetas.setSpacing(16)
        fila_tarjetas.addWidget(self.__crear_tarjeta_busqueda(), 1)
        fila_tarjetas.addWidget(self.__crear_panel_detalle())
        diseno_contenedor.addLayout(fila_tarjetas, 1)

        fila_centrada = QHBoxLayout()
        fila_centrada.addStretch()
        fila_centrada.addWidget(contenedor, 10)
        fila_centrada.addStretch()

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(26, 26, 26, 26)
        diseno.setSpacing(10)
        diseno.addLayout(barra_superior)
        diseno.addLayout(fila_centrada, 1)

        self.__aplicar_estilo()
        self.limpiar_detalle()

        self.__temporizador = QTimer(self)
        self.__temporizador.setSingleShot(True)
        self.__temporizador.setInterval(ESPERA_BUSQUEDA)
        self.__temporizador.timeout.connect(self.__buscar_ahora)

        self.__campo_busqueda.textChanged.connect(self.__al_cambiar_busqueda)
        self.__campo_busqueda.returnPressed.connect(self.__buscar_ahora)
        self.__casilla_inactivos.toggled.connect(self.__buscar_ahora)
        self.__tabla.itemSelectionChanged.connect(self.__al_elegir_fila)
        boton_volver.clicked.connect(self.__al_presionar_volver)
        self.__boton_modificar.clicked.connect(self.__al_presionar_modificar)
        self.__boton_eliminar.clicked.connect(self.__al_presionar_eliminar)
        self.__boton_reactivar.clicked.connect(self.__al_presionar_reactivar)

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------
    def __crear_tarjeta_busqueda(self):
        self.__campo_busqueda = QLineEdit()
        self.__campo_busqueda.setObjectName("campoBusqueda")
        self.__campo_busqueda.setPlaceholderText("Escriba un nombre o un teléfono")
        self.__campo_busqueda.setClearButtonEnabled(True)
        self.__campo_busqueda.setMaxLength(60)
        self.__campo_busqueda.addAction(
            QIcon(crear_imagen(SVG_LUPA, 18)), QLineEdit.ActionPosition.LeadingPosition
        )

        self.__casilla_inactivos = QCheckBox("Mostrar inactivos")
        self.__casilla_inactivos.setObjectName("casillaInactivos")
        self.__casilla_inactivos.setCursor(Qt.CursorShape.PointingHandCursor)

        fila_busqueda = QHBoxLayout()
        fila_busqueda.setSpacing(14)
        fila_busqueda.addWidget(self.__campo_busqueda, 1)
        fila_busqueda.addWidget(self.__casilla_inactivos)

        self.__etiqueta_estado = QLabel("")
        self.__etiqueta_estado.setObjectName("etiquetaEstado")
        self.__etiqueta_estado.setTextFormat(Qt.TextFormat.PlainText)
        self.__etiqueta_estado.setWordWrap(True)

        self.__tabla = QTableWidget(0, 3)
        self.__tabla.setObjectName("tablaClientes")
        self.__tabla.setHorizontalHeaderLabels(["Nombre", "Teléfono", "Estado"])
        self.__tabla.verticalHeader().setVisible(False)
        self.__tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.__tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.__tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.__tabla.setShowGrid(False)
        self.__tabla.setAlternatingRowColors(True)
        self.__tabla.setWordWrap(False)
        self.__tabla.setCursor(Qt.CursorShape.PointingHandCursor)
        self.__tabla.verticalHeader().setDefaultSectionSize(40)
        encabezado = self.__tabla.horizontalHeader()
        encabezado.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        encabezado.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        encabezado.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        encabezado.resizeSection(1, 170)
        encabezado.resizeSection(2, 90)
        encabezado.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        encabezado.setHighlightSections(False)

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaLista")
        diseno_tarjeta = QVBoxLayout(tarjeta)
        diseno_tarjeta.setContentsMargins(20, 20, 20, 20)
        diseno_tarjeta.setSpacing(10)
        diseno_tarjeta.addLayout(fila_busqueda)
        diseno_tarjeta.addWidget(self.__etiqueta_estado)
        diseno_tarjeta.addWidget(self.__tabla, 1)
        return tarjeta

    def __crear_panel_detalle(self):
        self.__texto_vacio = QLabel("Elija un cliente de la lista para ver toda su información.")
        self.__texto_vacio.setObjectName("textoVacio")
        self.__texto_vacio.setWordWrap(True)
        self.__texto_vacio.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.__detalle_nombre = QLabel("")
        self.__detalle_nombre.setObjectName("detalleNombre")
        self.__detalle_nombre.setWordWrap(True)
        self.__detalle_nombre.setTextFormat(Qt.TextFormat.PlainText)

        self.__detalle_estado = QLabel("")
        self.__detalle_estado.setObjectName("insigniaEstado")
        self.__detalle_estado.setProperty("activo", True)

        fila_estado = QHBoxLayout()
        fila_estado.addWidget(self.__detalle_estado)
        fila_estado.addStretch()

        self.__valores = {}
        rejilla = QGridLayout()
        rejilla.setHorizontalSpacing(12)
        rejilla.setVerticalSpacing(9)
        campos = [
            ("codigo", "Código"),
            ("telefono", "Teléfono"),
            ("whatsapp", "WhatsApp"),
            ("fecha_registro", "Registrado el"),
            ("registrado_por", "Registrado por")
        ]
        fila = 0
        for clave, texto in campos:
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("etiquetaDetalle")
            valor = QLabel("")
            valor.setObjectName("valorDetalle")
            valor.setTextFormat(Qt.TextFormat.PlainText)
            valor.setWordWrap(True)
            valor.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            rejilla.addWidget(etiqueta, fila, 0, Qt.AlignmentFlag.AlignTop)
            rejilla.addWidget(valor, fila, 1)
            self.__valores[clave] = valor
            fila = fila + 1
        rejilla.setColumnStretch(1, 1)

        titulo_observaciones = QLabel("Observaciones")
        titulo_observaciones.setObjectName("etiquetaDetalle")
        self.__detalle_observaciones = QLabel("")
        self.__detalle_observaciones.setObjectName("textoObservaciones")
        self.__detalle_observaciones.setTextFormat(Qt.TextFormat.PlainText)
        self.__detalle_observaciones.setWordWrap(True)
        self.__detalle_observaciones.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        self.__boton_modificar = self.__crear_boton_accion("Modificar", "botonModificar")
        self.__boton_eliminar = self.__crear_boton_accion("Eliminar", "botonEliminar")
        self.__boton_reactivar = self.__crear_boton_accion("Reactivar", "botonReactivar")

        fila_botones = QHBoxLayout()
        fila_botones.setSpacing(10)
        fila_botones.addWidget(self.__boton_modificar, 1)
        fila_botones.addWidget(self.__boton_eliminar, 1)
        fila_botones.addWidget(self.__boton_reactivar, 1)

        self.__bloque_datos = QWidget()
        self.__bloque_datos.setObjectName("bloqueDatos")
        diseno_datos = QVBoxLayout(self.__bloque_datos)
        diseno_datos.setContentsMargins(0, 0, 0, 0)
        diseno_datos.setSpacing(8)
        diseno_datos.addWidget(self.__detalle_nombre)
        diseno_datos.addLayout(fila_estado)
        diseno_datos.addSpacing(6)
        diseno_datos.addLayout(rejilla)
        diseno_datos.addSpacing(6)
        diseno_datos.addWidget(titulo_observaciones)
        diseno_datos.addWidget(self.__detalle_observaciones)
        diseno_datos.addStretch()
        diseno_datos.addLayout(fila_botones)

        panel = QFrame()
        panel.setObjectName("panelDetalle")
        panel.setFixedWidth(340)
        diseno_panel = QVBoxLayout(panel)
        diseno_panel.setContentsMargins(20, 20, 20, 20)
        diseno_panel.addWidget(self.__texto_vacio, 1)
        diseno_panel.addWidget(self.__bloque_datos, 1)
        return panel

    def __crear_boton_accion(self, texto, nombre_objeto):
        boton = QPushButton(texto)
        boton.setObjectName(nombre_objeto)
        boton.setCursor(Qt.CursorShape.PointingHandCursor)
        return boton

    def __aplicar_estilo(self):
        self.setStyleSheet("""
            #ConsultaClientes {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E2A32, stop:1 #31414D);
            }
            #contenedorLista, #bloqueDatos { background: transparent; }
            #botonVolver {
                background: transparent; color: #CBD5E1; border: none;
                font-size: 14px; padding: 8px 4px;
            }
            #botonVolver:hover { color: #FFFFFF; }
            #tituloPantalla {
                background: transparent; color: #FFFFFF;
                font-size: 28px; font-weight: bold;
            }
            #subtituloPantalla { background: transparent; color: #CBD5E1; font-size: 14px; }

            #tarjetaLista, #panelDetalle {
                background-color: rgba(255, 255, 255, 18);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 14px;
            }
            #campoBusqueda {
                background-color: #FFFFFF; color: #1F2937;
                border: 2px solid transparent; border-radius: 10px;
                padding: 9px 10px; font-size: 14px;
                placeholder-text-color: #9CA3AF; selection-background-color: #BFDBFE;
            }
            #campoBusqueda:focus { border: 2px solid #3B82F6; }
            #casillaInactivos {
                background: transparent; color: #E2E8F0; font-size: 13px; spacing: 8px;
            }
            #casillaInactivos::indicator {
                width: 12px; height: 12px; border-radius: 4px;
                background-color: #FFFFFF; border: 3px solid #FFFFFF;
            }
            #casillaInactivos::indicator:checked { background-color: #1D4ED8; }
            #etiquetaEstado { background: transparent; color: #CBD5E1; font-size: 12px; }

            #tablaClientes {
                background-color: rgba(15, 23, 30, 90);
                alternate-background-color: rgba(255, 255, 255, 12);
                color: #F1F5F9; border: none; border-radius: 10px;
                font-size: 14px; outline: none;
                selection-background-color: rgba(59, 130, 246, 120);
                selection-color: #FFFFFF;
            }
            #tablaClientes::item { padding: 0 12px; border: none; }
            #tablaClientes::item:hover { background-color: rgba(255, 255, 255, 22); }
            #tablaClientes::item:selected { background-color: rgba(59, 130, 246, 120); }
            #tablaClientes QHeaderView::section {
                background-color: rgba(15, 23, 30, 160); color: #93C5FD;
                border: none; padding: 8px 12px;
                font-size: 13px; font-weight: bold;
            }
            #tablaClientes QTableCornerButton::section { background: transparent; border: none; }
            #tablaClientes QScrollBar:vertical {
                background: transparent; width: 10px; margin: 2px;
            }
            #tablaClientes QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 70); border-radius: 4px; min-height: 30px;
            }
            #tablaClientes QScrollBar::add-line:vertical,
            #tablaClientes QScrollBar::sub-line:vertical { height: 0; }
            #tablaClientes QScrollBar::add-page:vertical,
            #tablaClientes QScrollBar::sub-page:vertical { background: transparent; }

            #textoVacio { background: transparent; color: #94A3B8; font-size: 14px; }
            #detalleNombre {
                background: transparent; color: #FFFFFF;
                font-size: 20px; font-weight: bold;
            }
            #insigniaEstado {
                border-radius: 9px; padding: 3px 10px;
                font-size: 12px; font-weight: bold;
                background-color: rgba(34, 197, 94, 45); color: #86EFAC;
            }
            #insigniaEstado[activo="false"] {
                background-color: rgba(148, 163, 184, 45); color: #CBD5E1;
            }
            #etiquetaDetalle {
                background: transparent; color: #94A3B8;
                font-size: 12px; font-weight: bold;
            }
            #valorDetalle { background: transparent; color: #F1F5F9; font-size: 14px; }
            #textoObservaciones {
                background-color: rgba(15, 23, 30, 90); color: #E2E8F0;
                border-radius: 8px; padding: 8px 10px; font-size: 13px;
            }

            #botonModificar, #botonEliminar, #botonReactivar {
                color: #FFFFFF; border: none; border-radius: 8px;
                padding: 9px 8px; font-size: 13px; font-weight: bold;
            }
            #botonModificar { background-color: #B45309; }
            #botonModificar:hover { background-color: #C2620F; }
            #botonModificar:pressed { background-color: #92400E; }
            #botonEliminar { background-color: #B91C1C; }
            #botonEliminar:hover { background-color: #DC2626; }
            #botonEliminar:pressed { background-color: #991B1B; }
            #botonReactivar { background-color: #15803D; }
            #botonReactivar:hover { background-color: #16A34A; }
            #botonReactivar:pressed { background-color: #166534; }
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

    def __al_cambiar_busqueda(self):
        self.__temporizador.start()

    def __buscar_ahora(self):
        self.__temporizador.stop()
        self.__controlador.buscar(self.__campo_busqueda.text(), self.__casilla_inactivos.isChecked())

    def __al_elegir_fila(self):
        filas = self.__tabla.selectionModel().selectedRows()
        if len(filas) == 0:
            return
        item = self.__tabla.item(filas[0].row(), 0)
        id_cliente = item.data(Qt.ItemDataRole.UserRole)
        if id_cliente != self.__id_en_detalle:
            self.__controlador.seleccionar_cliente(id_cliente)

    def __al_presionar_volver(self):
        self.__controlador.volver()

    def __al_presionar_modificar(self):
        self.__controlador.modificar_seleccionado()

    def __al_presionar_eliminar(self):
        self.__controlador.eliminar_seleccionado()

    def __al_presionar_reactivar(self):
        self.__controlador.reactivar_seleccionado()

    # ------------------------------------------------------------------
    # Lo que el controlador le pide a la vista
    # ------------------------------------------------------------------
    def mostrar_clientes(self, clientes):
        """
        Llena la tabla. Si el cliente del detalle sigue en la lista, lo deja marcado.
        """
        self.__tabla.blockSignals(True)
        self.__tabla.setRowCount(0)
        fila_a_marcar = -1
        for cliente in clientes:
            fila = self.__tabla.rowCount()
            self.__tabla.insertRow(fila)
            item_nombre = QTableWidgetItem(cliente["nombre"])
            item_nombre.setData(Qt.ItemDataRole.UserRole, cliente["id_cliente"])
            item_estado = QTableWidgetItem(cliente["estado"])
            if cliente["estado"] != "Activo":
                item_estado.setForeground(QColor("#94A3B8"))
            self.__tabla.setItem(fila, 0, item_nombre)
            self.__tabla.setItem(fila, 1, QTableWidgetItem(cliente["telefono"]))
            self.__tabla.setItem(fila, 2, item_estado)
            if cliente["id_cliente"] == self.__id_en_detalle:
                fila_a_marcar = fila
        if fila_a_marcar >= 0:
            self.__tabla.selectRow(fila_a_marcar)
        else:
            self.__tabla.clearSelection()
        self.__tabla.blockSignals(False)
        self.__tabla.scrollToTop()

    def mostrar_estado(self, mensaje):
        self.__etiqueta_estado.setText(mensaje)

    def mostrar_detalle(self, cliente):
        self.__id_en_detalle = cliente["id_cliente"]
        self.__detalle_nombre.setText(cliente["nombre"])
        self.__detalle_estado.setText(cliente["estado"])
        self.__detalle_estado.setProperty("activo", cliente["activo"])
        self.__detalle_estado.style().unpolish(self.__detalle_estado)
        self.__detalle_estado.style().polish(self.__detalle_estado)
        for clave in self.__valores:
            self.__valores[clave].setText(cliente[clave])
        self.__detalle_observaciones.setText(cliente["observaciones"])

        self.__boton_eliminar.setVisible(cliente["activo"])
        self.__boton_reactivar.setVisible(not cliente["activo"])
        self.__texto_vacio.setVisible(False)
        self.__bloque_datos.setVisible(True)

    def limpiar_detalle(self):
        self.__id_en_detalle = None
        self.__tabla.clearSelection()
        self.__bloque_datos.setVisible(False)
        self.__texto_vacio.setVisible(True)

    def mostrar_aviso(self, mensaje):
        QMessageBox.information(self, "Consultar clientes", mensaje)

    def preguntar_eliminacion(self, nombre, puede_definitivo):
        """
        Pregunta cómo eliminar al cliente. Devuelve "desactivar", "definitivo" o None.
        """
        texto = (
            "¿Qué desea hacer con el cliente " + nombre + "?\n\n"
            "• Desactivar: deja de aparecer en las búsquedas, pero sus datos se "
            "conservan y se puede reactivar después.\n"
            "• Eliminar definitivamente: borra sus datos personales. Úselo cuando "
            "el cliente pida que se eliminen (Ley 1581 de 2012). No se puede deshacer."
        )
        if not puede_definitivo:
            texto = texto + "\n\nSolo el administrador puede eliminar definitivamente."

        caja = QMessageBox(self)
        caja.setWindowTitle("Eliminar cliente")
        caja.setIcon(QMessageBox.Icon.Question)
        caja.setText(texto)
        boton_desactivar = caja.addButton("Desactivar", QMessageBox.ButtonRole.AcceptRole)
        boton_definitivo = None
        if puede_definitivo:
            boton_definitivo = caja.addButton(
                "Eliminar definitivamente", QMessageBox.ButtonRole.DestructiveRole
            )
        boton_cancelar = caja.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
        caja.setDefaultButton(boton_cancelar)
        caja.exec()

        elegido = caja.clickedButton()
        if elegido == boton_desactivar:
            return "desactivar"
        if boton_definitivo is not None and elegido == boton_definitivo:
            return "definitivo"
        return None

    def confirmar_eliminacion_definitiva(self, nombre):
        respuesta = QMessageBox.warning(
            self,
            "Confirmar eliminación",
            "Se borrarán para siempre los datos de " + nombre + ".\n¿Está seguro?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        return respuesta == QMessageBox.StandardButton.Yes

    def abrir_modificar(self, id_cliente):
        self.modificar_solicitado.emit(id_cliente)

    def volver_a_gestion(self):
        self.volver_solicitado.emit()
