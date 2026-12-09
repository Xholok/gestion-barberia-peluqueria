from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton

MAXIMO_CARACTERES = 200


class DialogoMotivoCancelacion(QDialog):
    """
    Clase: DialogoMotivoCancelacion
    Descripción: Ventana que pide el motivo de la cancelación y, a la vez,
    es la única confirmación: dice cuántas citas se van a cancelar y solo
    deja continuar cuando hay un motivo escrito. No valida reglas del
    negocio (eso lo hace el controlador); solo limita el largo del texto.
    """

    def __init__(self, padre, cantidad):
        super().__init__(padre)
        self.setWindowTitle("Cancelar citas")
        self.setModal(True)
        self.setMinimumWidth(460)

        if cantidad == 1:
            texto_cantidad = "Se va a cancelar 1 cita."
        else:
            texto_cantidad = "Se van a cancelar " + str(cantidad) + " citas."
        titulo = QLabel(texto_cantidad)
        titulo.setObjectName("tituloDialogo")
        explicacion = QLabel(
            "Sus horarios quedarán libres. Escriba el motivo; queda guardado en cada cita."
        )
        explicacion.setObjectName("textoDialogo")
        explicacion.setWordWrap(True)

        self.__campo_motivo = QPlainTextEdit()
        self.__campo_motivo.setObjectName("campoMotivo")
        self.__campo_motivo.setPlaceholderText("Ej.: el barbero no puede atender por un viaje imprevisto")
        self.__campo_motivo.setFixedHeight(90)

        self.__contador = QLabel("0/" + str(MAXIMO_CARACTERES))
        self.__contador.setObjectName("textoAyuda")
        aviso = QLabel("No escriba datos sensibles (por ejemplo, de salud).")
        aviso.setObjectName("textoAyuda")
        aviso.setWordWrap(True)
        fila_ayuda = QHBoxLayout()
        fila_ayuda.addWidget(aviso, 1)
        fila_ayuda.addWidget(self.__contador)

        self.__boton_confirmar = QPushButton(self.__texto_boton(cantidad))
        self.__boton_confirmar.setObjectName("botonConfirmar")
        self.__boton_confirmar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.__boton_confirmar.setEnabled(False)
        boton_volver = QPushButton("No cancelar")
        boton_volver.setObjectName("botonVolverDialogo")
        boton_volver.setCursor(Qt.CursorShape.PointingHandCursor)
        boton_volver.setDefault(True)

        fila_botones = QHBoxLayout()
        fila_botones.addStretch()
        fila_botones.addWidget(boton_volver)
        fila_botones.addWidget(self.__boton_confirmar)

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(22, 20, 22, 18)
        diseno.setSpacing(10)
        diseno.addWidget(titulo)
        diseno.addWidget(explicacion)
        diseno.addWidget(self.__campo_motivo)
        diseno.addLayout(fila_ayuda)
        diseno.addSpacing(6)
        diseno.addLayout(fila_botones)

        self.setStyleSheet("""
            QDialog { background-color: #1E2A32; }
            #tituloDialogo { color: #FFFFFF; font-size: 17px; font-weight: bold; }
            #textoDialogo { color: #CBD5E1; font-size: 13px; }
            #textoAyuda { color: #94A3B8; font-size: 12px; }
            #campoMotivo {
                background-color: #FFFFFF; color: #1F2937; border: 2px solid transparent;
                border-radius: 8px; padding: 6px; font-size: 14px;
            }
            #campoMotivo:focus { border: 2px solid #F87171; }
            #botonConfirmar {
                background-color: #DC2626; color: #FFFFFF; border: none; border-radius: 8px;
                padding: 9px 18px; font-size: 14px; font-weight: bold;
            }
            #botonConfirmar:hover { background-color: #B91C1C; }
            #botonConfirmar:disabled { background-color: rgba(220, 38, 38, 90); color: #FCA5A5; }
            #botonVolverDialogo {
                background-color: transparent; color: #E2E8F0; border: 1px solid rgba(255, 255, 255, 80);
                border-radius: 8px; padding: 9px 18px; font-size: 14px;
            }
            #botonVolverDialogo:hover { background-color: rgba(255, 255, 255, 25); }
        """)

        self.__campo_motivo.textChanged.connect(self.__al_cambiar_motivo)
        self.__boton_confirmar.clicked.connect(self.accept)
        boton_volver.clicked.connect(self.reject)

    def motivo(self):
        return self.__campo_motivo.toPlainText()

    def __al_cambiar_motivo(self):
        texto = self.__campo_motivo.toPlainText()
        if len(texto) > MAXIMO_CARACTERES:
            cursor = self.__campo_motivo.textCursor()
            self.__campo_motivo.setPlainText(texto[:MAXIMO_CARACTERES])
            cursor.setPosition(MAXIMO_CARACTERES)
            self.__campo_motivo.setTextCursor(cursor)
            texto = texto[:MAXIMO_CARACTERES]
        self.__contador.setText(str(len(texto)) + "/" + str(MAXIMO_CARACTERES))
        self.__boton_confirmar.setEnabled(texto.strip() != "")

    def __texto_boton(self, cantidad):
        if cantidad == 1:
            return "Cancelar la cita"
        return "Cancelar " + str(cantidad) + " citas"
