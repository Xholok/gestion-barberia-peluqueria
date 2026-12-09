from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMessageBox, QScrollArea,
    QSizePolicy
)

from vista.login_vista import crear_imagen, SVG_AVATAR
from vista.fondo_imagen import FondoImagen

SVG_CALENDARIO = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="#E6DEF5" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/>'
    '<path d="M3.5 10 H20.5 M8 3 V7 M16 3 V7"/>'
    '<path d="M8 14 H8.01 M12 14 H12.01 M16 14 H16.01 M8 17.5 H8.01 M12 17.5 H12.01"/>'
    '</svg>'
)
SVG_CLIENTES = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="#E6DEF5" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="9" cy="8" r="3.2"/>'
    '<path d="M3 19.5 C3 16.2 5.7 14 9 14 C12.3 14 15 16.2 15 19.5"/>'
    '<circle cx="17" cy="9" r="2.6"/>'
    '<path d="M16.5 14.2 C19.5 14.3 21.5 16 21.5 18.8"/>'
    '</svg>'
)


class TarjetaModulo(QPushButton):
    """
    Clase: TarjetaModulo
    Descripción: Es un botón grande con un icono, un título y una descripción.
    Se usa en el panel principal para entrar a cada módulo.
    """

    def __init__(self, codigo_svg, titulo, descripcion, nombre_objeto):
        super().__init__()
        self.setObjectName(nombre_objeto)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(240)
        self.setMinimumWidth(240)

        icono = QLabel()
        icono.setPixmap(crear_imagen(codigo_svg, 64))

        etiqueta_titulo = QLabel(titulo)
        etiqueta_titulo.setObjectName("tituloModulo")

        etiqueta_descripcion = QLabel(descripcion)
        etiqueta_descripcion.setObjectName("descripcionModulo")
        etiqueta_descripcion.setWordWrap(True)

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(24, 24, 24, 24)
        diseno.setSpacing(10)
        diseno.addStretch()
        for elemento in (icono, etiqueta_titulo, etiqueta_descripcion):
            elemento.setAlignment(Qt.AlignmentFlag.AlignCenter)
            elemento.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            diseno.addWidget(elemento)
        diseno.addStretch()


class PanelPrincipalVista(QWidget):
    """
    Clase: PanelPrincipalVista
    Descripción: Es la ventana que se abre después de iniciar sesión.
    Muestra quién inició sesión, la agenda con los turnos del día (con su
    estado y el botón para confirmar los pendientes) y los módulos del
    programa. No toma decisiones: avisa al controlador de los clics.
    """
    gestion_clientes_solicitada = Signal()
    gestion_reservas_solicitada = Signal()

    def __init__(self):
        super().__init__()
        self.__fondo = FondoImagen("inicio.jpg")
        self.__controlador = None
        self.__ya_se_mostro = False

        self.setObjectName("PanelPrincipal")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Panel principal")
        self.resize(1020, 640)
        self.setMinimumSize(900, 560)

        avatar = QLabel()
        avatar.setPixmap(crear_imagen(SVG_AVATAR, 60))
        avatar.setFixedSize(60, 60)

        self.__etiqueta_nombre = QLabel("")
        self.__etiqueta_nombre.setObjectName("nombreUsuario")
        self.__etiqueta_nombre.setWordWrap(True)

        self.__etiqueta_rol = QLabel("")
        self.__etiqueta_rol.setObjectName("rolUsuario")

        textos_usuario = QVBoxLayout()
        textos_usuario.setSpacing(2)
        textos_usuario.addStretch()
        textos_usuario.addWidget(self.__etiqueta_nombre)
        textos_usuario.addWidget(self.__etiqueta_rol)
        textos_usuario.addStretch()

        tarjeta_usuario = QFrame()
        tarjeta_usuario.setObjectName("tarjetaUsuario")
        diseno_usuario = QHBoxLayout(tarjeta_usuario)
        diseno_usuario.setContentsMargins(16, 16, 16, 16)
        diseno_usuario.setSpacing(14)
        diseno_usuario.addWidget(avatar)
        diseno_usuario.addLayout(textos_usuario, 1)

        titulo_turnos = QLabel("Turnos del día")
        titulo_turnos.setObjectName("tituloPanel")

        self.__etiqueta_fecha = QLabel("")
        self.__etiqueta_fecha.setObjectName("fechaPanel")

        self.__etiqueta_resumen = QLabel("")
        self.__etiqueta_resumen.setObjectName("resumenTurnos")

        self.__mensaje_vacio = QLabel("")
        self.__mensaje_vacio.setObjectName("mensajeVacio")
        self.__mensaje_vacio.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__mensaje_vacio.setWordWrap(True)

        self.__contenedor_turnos = QWidget()
        self.__contenedor_turnos.setObjectName("contenedorTurnos")
        self.__lista_turnos = QVBoxLayout(self.__contenedor_turnos)
        self.__lista_turnos.setContentsMargins(0, 0, 6, 0)
        self.__lista_turnos.setSpacing(8)
        self.__lista_turnos.addStretch()

        zona_turnos = QScrollArea()
        zona_turnos.setObjectName("zonaTurnos")
        zona_turnos.setWidgetResizable(True)
        zona_turnos.setFrameShape(QFrame.Shape.NoFrame)
        zona_turnos.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        zona_turnos.setWidget(self.__contenedor_turnos)
        zona_turnos.viewport().setObjectName("visorTurnos")

        panel_turnos = QFrame()
        panel_turnos.setObjectName("panelTurnos")
        diseno_turnos = QVBoxLayout(panel_turnos)
        diseno_turnos.setContentsMargins(16, 18, 12, 16)
        diseno_turnos.setSpacing(4)
        diseno_turnos.addWidget(titulo_turnos)
        diseno_turnos.addWidget(self.__etiqueta_fecha)
        diseno_turnos.addWidget(self.__etiqueta_resumen)
        diseno_turnos.addSpacing(8)
        diseno_turnos.addWidget(self.__mensaje_vacio)
        diseno_turnos.addWidget(zona_turnos, 1)

        columna_izquierda = QWidget()
        columna_izquierda.setFixedWidth(340)
        diseno_izquierda = QVBoxLayout(columna_izquierda)
        diseno_izquierda.setContentsMargins(0, 0, 0, 0)
        diseno_izquierda.setSpacing(18)
        diseno_izquierda.addWidget(tarjeta_usuario)
        diseno_izquierda.addWidget(panel_turnos, 1)

        titulo_principal = QLabel("¿Qué desea hacer?")
        titulo_principal.setObjectName("tituloPrincipal")

        subtitulo_principal = QLabel("Elija un módulo para comenzar.")
        subtitulo_principal.setObjectName("subtituloPrincipal")

        self.__tarjeta_reservas = TarjetaModulo(
            SVG_CALENDARIO, "Reservas", "Crear y organizar los turnos del día", "tarjetaReservas"
        )
        self.__tarjeta_clientes = TarjetaModulo(
            SVG_CLIENTES, "Clientes", "Registrar y gestionar los clientes", "tarjetaClientes"
        )

        fila_modulos = QHBoxLayout()
        fila_modulos.setSpacing(24)
        fila_modulos.addWidget(self.__tarjeta_reservas)
        fila_modulos.addWidget(self.__tarjeta_clientes)

        zona_principal = QVBoxLayout()
        zona_principal.addStretch(1)
        zona_principal.addWidget(titulo_principal)
        zona_principal.addWidget(subtitulo_principal)
        zona_principal.addSpacing(24)
        zona_principal.addLayout(fila_modulos)
        zona_principal.addStretch(2)

        diseno_ventana = QHBoxLayout(self)
        diseno_ventana.setContentsMargins(26, 26, 26, 26)
        diseno_ventana.setSpacing(30)
        diseno_ventana.addWidget(columna_izquierda)
        diseno_ventana.addLayout(zona_principal, 1)

        self.__aplicar_estilo()

        self.__tarjeta_reservas.clicked.connect(self.__al_presionar_reservas)
        self.__tarjeta_clientes.clicked.connect(self.__al_presionar_clientes)

    def __aplicar_estilo(self):
        self.setStyleSheet("""
            #PanelPrincipal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E2A32, stop:1 	#31414D);
            }
            #tarjetaUsuario, #panelTurnos {
                background-color: rgba(255, 255, 255, 28);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 10px;
            }
            #nombreUsuario {
                background: transparent; color: #FFFFFF;
                font-size: 15px; font-weight: bold;
            }
            #rolUsuario { background: transparent; color: #CDBBF2; font-size: 13px; }
            #tituloPanel {
                background: transparent; color: #FFFFFF;
                font-size: 16px; font-weight: bold;
            }
            #fechaPanel { background: transparent; color: #CDBBF2; font-size: 12px; }
            #mensajeVacio { background: transparent; color: #C9BEDF; font-size: 13px; padding: 20px 0; }
            #resumenTurnos { background: transparent; color: #FFFFFF; font-size: 12px; font-weight: bold; }
            #zonaTurnos, #visorTurnos, #contenedorTurnos { background: transparent; border: none; }
            #zonaTurnos QScrollBar:vertical { background: transparent; width: 8px; margin: 0; }
            #zonaTurnos QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 70); border-radius: 4px; min-height: 30px;
            }
            #zonaTurnos QScrollBar::add-line:vertical,
            #zonaTurnos QScrollBar::sub-line:vertical { height: 0; }
            #tarjetaTurno {
                background-color: rgba(15, 23, 30, 110);
                border: 1px solid rgba(255, 255, 255, 25); border-radius: 8px;
            }
            #horaTurno { background: transparent; color: #FFFFFF; font-size: 13px; font-weight: bold; }
            #clienteTurno { background: transparent; color: #F1F5F9; font-size: 13px; }
            #detalleTurno { background: transparent; color: #94A3B8; font-size: 12px; }
            #estadoTurno {
                border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: bold;
                background-color: rgba(148, 163, 184, 45); color: #CBD5E1;
            }
            #estadoTurno[estado="Pendiente"] { background-color: rgba(251, 191, 36, 50); color: #FDE68A; }
            #estadoTurno[estado="Confirmada"] { background-color: rgba(34, 197, 94, 50); color: #86EFAC; }
            #estadoTurno[estado="En proceso"] { background-color: rgba(59, 130, 246, 60); color: #BFDBFE; }
            #estadoTurno[estado="No asistió"] { background-color: rgba(239, 68, 68, 50); color: #FECACA; }
            #botonConfirmarTurno {
                background-color: #15803D; color: #FFFFFF; border: none; border-radius: 6px;
                padding: 6px; font-size: 12px; font-weight: bold;
            }
            #botonConfirmarTurno:hover { background-color: #16A34A; }
            #tituloPrincipal {
                background: transparent; color: #FFFFFF;
                font-size: 28px; font-weight: bold;
            }
            #subtituloPrincipal {
                background: transparent; color: #CDBBF2; font-size: 14px;
            }
            #tarjetaReservas { background-color: #4D7C0F; border: none; border-radius: 12px; }
            #tarjetaReservas:hover { background-color: #5B8F12; }
            #tarjetaReservas:pressed { background-color: #3F6A0C; }
            #tarjetaClientes { background-color: #C2410C; border: none; border-radius: 12px; }
            #tarjetaClientes:hover { background-color: #D14E14; }
            #tarjetaClientes:pressed { background-color: #A5350A; }
            #tituloModulo {
                background: transparent; color: #FFFFFF;
                font-size: 20px; font-weight: bold;
            }
            #descripcionModulo {
                background: transparent; color: #E0D6F2; font-size: 13px;
            }
        """)

    def paintEvent(self, evento):
        """Pinta la foto de fondo; si no la encuentra, queda el fondo de color."""
        if not self.__fondo.pintar(self):
            super().paintEvent(evento)

    def asignar_controlador(self, controlador):
        self.__controlador = controlador

    def showEvent(self, evento):
        """
        Al volver al panel desde otra pantalla, la agenda se actualiza
        (pudo crearse una reserva o cambiar un estado).
        """
        super().showEvent(evento)
        if self.__controlador is not None and self.__ya_se_mostro:
            self.__controlador.mostrar_turnos_del_dia()
        self.__ya_se_mostro = True

    def __al_presionar_reservas(self):
        self.__controlador.abrir_modulo_reservas()

    def __al_presionar_clientes(self):
        self.__controlador.abrir_modulo_clientes()

    def mostrar_usuario(self, nombre, rol):
        self.__etiqueta_nombre.setText(nombre)
        self.__etiqueta_rol.setText(rol.capitalize())

    def mostrar_fecha(self, texto):
        self.__etiqueta_fecha.setText(texto)
    
    def abrir_gestion_reservas(self):
        self.gestion_reservas_solicitada.emit()

    def abrir_gestion_clientes(self):
        self.gestion_clientes_solicitada.emit()

    def mostrar_aviso(self, mensaje):
        QMessageBox.information(self, "Panel principal", mensaje)

    def mostrar_resumen_turnos(self, texto):
        self.__etiqueta_resumen.setText(texto)
        self.__etiqueta_resumen.setVisible(texto != "")

    def mostrar_turnos(self, turnos, mensaje_vacio):
        """
        Dibuja una tarjeta por turno: hora, cliente, servicio (y barbero si
        es el administrador), estado en color y, si está pendiente, el botón
        para confirmarlo.
        """
        while self.__lista_turnos.count() > 1:
            elemento = self.__lista_turnos.takeAt(0)
            tarjeta = elemento.widget()
            if tarjeta is not None:
                tarjeta.hide()
                tarjeta.deleteLater()

        posicion = 0
        for turno in turnos:
            self.__lista_turnos.insertWidget(posicion, self.__crear_tarjeta_turno(turno))
            posicion = posicion + 1

        self.__mensaje_vacio.setText(mensaje_vacio)
        self.__mensaje_vacio.setVisible(len(turnos) == 0)
        if len(turnos) == 0:
            self.mostrar_resumen_turnos("")

    def __crear_tarjeta_turno(self, turno):
        hora = QLabel(turno["hora"])
        hora.setObjectName("horaTurno")
        estado = QLabel(turno["estado"])
        estado.setObjectName("estadoTurno")
        estado.setProperty("estado", turno["estado"])

        fila_superior = QHBoxLayout()
        fila_superior.addWidget(hora, 1)
        fila_superior.addWidget(estado)

        cliente = QLabel(turno["cliente"])
        cliente.setObjectName("clienteTurno")
        cliente.setTextFormat(Qt.TextFormat.PlainText)
        cliente.setWordWrap(True)
        detalle = QLabel(turno["detalle"])
        detalle.setObjectName("detalleTurno")
        detalle.setTextFormat(Qt.TextFormat.PlainText)
        detalle.setWordWrap(True)

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaTurno")
        tarjeta.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        diseno = QVBoxLayout(tarjeta)
        diseno.setContentsMargins(10, 8, 10, 8)
        diseno.setSpacing(3)
        diseno.addLayout(fila_superior)
        diseno.addWidget(cliente)
        diseno.addWidget(detalle)

        if turno["se_puede_confirmar"]:
            boton = QPushButton("Confirmar")
            boton.setObjectName("botonConfirmarTurno")
            boton.setCursor(Qt.CursorShape.PointingHandCursor)
            boton.setProperty("id_reserva", turno["id_reserva"])
            boton.clicked.connect(self.__al_presionar_confirmar)
            diseno.addSpacing(4)
            diseno.addWidget(boton)
        return tarjeta

    def __al_presionar_confirmar(self):
        boton = self.sender()
        self.__controlador.confirmar_turno(boton.property("id_reserva"))