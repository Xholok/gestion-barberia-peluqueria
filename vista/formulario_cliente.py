from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QRadioButton, QButtonGroup, QCheckBox, QComboBox
)

LARGO_MAXIMO_OBSERVACIONES = 200

TEXTO_AUTORIZACION = (
    "Los datos del cliente se usarán únicamente para confirmar y avisar sus turnos. "
    "El cliente puede consultarlos, actualizarlos y pedir su eliminación en cualquier "
    "momento (Ley 1581 de 2012). Marque la casilla solo si el cliente lo autoriza de "
    "forma expresa."
)

TEXTO_AUTORIZACION_DADA = (
    "El cliente autorizó el tratamiento de sus datos personales al registrarse "
    "(Ley 1581 de 2012). Si pide que se eliminen, use la opción Eliminar cliente."
)


class FormularioCliente(QFrame):
    """
    Clase: FormularioCliente
    Descripción: Es la tarjeta con los campos de un cliente: nombre, país y
    número de teléfono, uso de WhatsApp, observaciones y autorización de datos.
    La usan las pantallas de registrar y de modificar cliente, para no repetir
    el mismo formulario dos veces. Solo muestra y entrega datos: no decide si
    están bien (eso lo hace el controlador).
    """

    def __init__(self, pide_autorizacion, color_principal):
        super().__init__()
        self.__pide_autorizacion = pide_autorizacion
        self.__datos_iniciales = None

        self.setObjectName("tarjetaFormulario")

        self.__campo_nombre = QLineEdit()
        self.__campo_nombre.setPlaceholderText("Nombre completo del cliente")
        self.__campo_nombre.setMaxLength(100)
        self.__error_nombre = self.__crear_etiqueta_error()

        self.__selector_pais = QComboBox()
        self.__selector_pais.setObjectName("selectorPais")
        self.__selector_pais.setFixedWidth(190)

        self.__campo_numero = QLineEdit()
        self.__campo_numero.setPlaceholderText("Ej.: 300 123 4567")
        self.__campo_numero.setMaxLength(20)
        self.__error_telefono = self.__crear_etiqueta_error()

        fila_telefono = QHBoxLayout()
        fila_telefono.setSpacing(8)
        fila_telefono.addWidget(self.__selector_pais)
        fila_telefono.addWidget(self.__campo_numero, 1)

        self.__radio_whatsapp_si = QRadioButton("Sí")
        self.__radio_whatsapp_no = QRadioButton("No")
        self.__radio_whatsapp_si.setChecked(True)
        self.__grupo_whatsapp = QButtonGroup(self)
        self.__grupo_whatsapp.addButton(self.__radio_whatsapp_si)
        self.__grupo_whatsapp.addButton(self.__radio_whatsapp_no)

        fila_whatsapp = QHBoxLayout()
        fila_whatsapp.setSpacing(18)
        fila_whatsapp.addWidget(self.__radio_whatsapp_si)
        fila_whatsapp.addWidget(self.__radio_whatsapp_no)
        fila_whatsapp.addStretch()

        columna_izquierda = QVBoxLayout()
        columna_izquierda.setSpacing(4)
        columna_izquierda.addWidget(self.__crear_etiqueta_campo("Nombre *"))
        columna_izquierda.addWidget(self.__campo_nombre)
        columna_izquierda.addWidget(self.__error_nombre)
        columna_izquierda.addSpacing(6)
        columna_izquierda.addWidget(self.__crear_etiqueta_campo("Teléfono (país y número) *"))
        columna_izquierda.addLayout(fila_telefono)
        columna_izquierda.addWidget(self.__error_telefono)
        columna_izquierda.addSpacing(6)
        columna_izquierda.addWidget(self.__crear_etiqueta_campo("¿Usa WhatsApp en este número? *"))
        columna_izquierda.addLayout(fila_whatsapp)
        columna_izquierda.addStretch()

        self.__campo_observaciones = QPlainTextEdit()
        self.__campo_observaciones.setPlaceholderText(
            "Preferencias o detalles útiles para atender al cliente (opcional)"
        )
        self.__error_observaciones = self.__crear_etiqueta_error()

        aviso_observaciones = QLabel("No escriba datos sensibles, como información de salud.")
        aviso_observaciones.setObjectName("textoAyuda")
        aviso_observaciones.setWordWrap(True)

        self.__contador_observaciones = QLabel("0/" + str(LARGO_MAXIMO_OBSERVACIONES))
        self.__contador_observaciones.setObjectName("contadorObservaciones")
        self.__contador_observaciones.setProperty("excedido", False)

        pie_observaciones = QHBoxLayout()
        pie_observaciones.addWidget(aviso_observaciones, 1)
        pie_observaciones.addWidget(self.__contador_observaciones)

        columna_derecha = QVBoxLayout()
        columna_derecha.setSpacing(4)
        columna_derecha.addWidget(self.__crear_etiqueta_campo("Observaciones"))
        columna_derecha.addWidget(self.__campo_observaciones, 1)
        columna_derecha.addLayout(pie_observaciones)
        columna_derecha.addWidget(self.__error_observaciones)

        fila_campos = QHBoxLayout()
        fila_campos.setSpacing(28)
        fila_campos.addLayout(columna_izquierda, 1)
        fila_campos.addLayout(columna_derecha, 1)

        diseno = QVBoxLayout(self)
        diseno.setContentsMargins(22, 20, 22, 20)
        diseno.setSpacing(14)
        diseno.addLayout(fila_campos)
        diseno.addWidget(self.__crear_bloque_autorizacion())

        self.__aplicar_estilo(color_principal)

        self.__campo_nombre.returnPressed.connect(self.__campo_numero.setFocus)
        self.__campo_observaciones.textChanged.connect(self.__al_cambiar_observaciones)

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------
    def __crear_bloque_autorizacion(self):
        titulo_autorizacion = QLabel("Autorización de tratamiento de datos personales")
        titulo_autorizacion.setObjectName("tituloAutorizacion")

        bloque = QFrame()
        bloque.setObjectName("bloqueAutorizacion")
        diseno = QVBoxLayout(bloque)
        diseno.setContentsMargins(16, 12, 16, 12)
        diseno.setSpacing(6)
        diseno.addWidget(titulo_autorizacion)

        self.__casilla_autorizacion = QCheckBox(
            "El cliente autoriza el tratamiento de sus datos personales *"
        )
        self.__error_autorizacion = self.__crear_etiqueta_error()

        if self.__pide_autorizacion:
            texto = QLabel(TEXTO_AUTORIZACION)
            texto.setObjectName("textoAutorizacion")
            texto.setWordWrap(True)
            diseno.addWidget(texto)
            diseno.addWidget(self.__casilla_autorizacion)
            diseno.addWidget(self.__error_autorizacion)
        else:
            texto = QLabel(TEXTO_AUTORIZACION_DADA)
            texto.setObjectName("textoAutorizacion")
            texto.setWordWrap(True)
            diseno.addWidget(texto)
            self.__casilla_autorizacion.setVisible(False)
            self.__error_autorizacion.setVisible(False)
        return bloque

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

    def __aplicar_estilo(self, color_principal):
        estilo = """
            #tarjetaFormulario {
                background-color: rgba(255, 255, 255, 18);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 14px;
            }
            #etiquetaCampo {
                background: transparent; color: #E2E8F0;
                font-size: 13px; font-weight: bold;
            }
            #textoAyuda { background: transparent; color: #94A3B8; font-size: 12px; }
            #textoError { background: transparent; color: #FCA5A5; font-size: 12px; }
            #contadorObservaciones {
                background: transparent; color: #94A3B8; font-size: 12px;
            }
            #contadorObservaciones[excedido="true"] { color: #FCA5A5; font-weight: bold; }

            #tarjetaFormulario QLineEdit, #tarjetaFormulario QComboBox {
                background-color: #FFFFFF; color: #1F2937;
                border: 2px solid transparent; border-radius: 8px;
                padding: 8px 12px; font-size: 14px;
                placeholder-text-color: #9CA3AF; selection-background-color: COLOR_SUAVE;
            }
            #tarjetaFormulario QComboBox QAbstractItemView {
                background-color: #FFFFFF; color: #1F2937;
                selection-background-color: COLOR_SUAVE; selection-color: #1F2937;
            }
            #tarjetaFormulario QPlainTextEdit {
                background-color: #FFFFFF; color: #1F2937;
                border: 2px solid transparent; border-radius: 14px;
                padding: 10px 12px; font-size: 14px;
                selection-background-color: COLOR_SUAVE;
            }
            #tarjetaFormulario QLineEdit:focus,
            #tarjetaFormulario QComboBox:focus,
            #tarjetaFormulario QPlainTextEdit:focus { border: 2px solid COLOR_PRINCIPAL; }
            #tarjetaFormulario QLineEdit[conError="true"],
            #tarjetaFormulario QPlainTextEdit[conError="true"] {
                border: 2px solid #F87171;
            }

            #tarjetaFormulario QRadioButton,
            #tarjetaFormulario QCheckBox {
                background: transparent; color: #E2E8F0; font-size: 14px; spacing: 8px;
            }
            #tarjetaFormulario QRadioButton::indicator,
            #tarjetaFormulario QCheckBox::indicator {
                width: 12px; height: 12px;
                background-color: #FFFFFF; border: 4px solid #FFFFFF;
            }
            #tarjetaFormulario QRadioButton::indicator { border-radius: 10px; }
            #tarjetaFormulario QCheckBox::indicator { border-radius: 5px; }
            #tarjetaFormulario QRadioButton::indicator:checked,
            #tarjetaFormulario QCheckBox::indicator:checked {
                background-color: COLOR_PRINCIPAL; border: 4px solid #FFFFFF;
            }

            #bloqueAutorizacion {
                background-color: rgba(15, 23, 30, 110);
                border: 1px solid rgba(255, 255, 255, 30);
                border-radius: 10px;
            }
            #tituloAutorizacion {
                background: transparent; color: #FFFFFF;
                font-size: 14px; font-weight: bold;
            }
            #textoAutorizacion {
                background: transparent; color: #CBD5E1; font-size: 12px;
            }
        """
        estilo = estilo.replace("COLOR_PRINCIPAL", color_principal)
        estilo = estilo.replace("COLOR_SUAVE", "#CBD5E1")
        self.setStyleSheet(estilo)

    # ------------------------------------------------------------------
    # Datos del formulario
    # ------------------------------------------------------------------
    def cargar_paises(self, paises, codigo_elegido):
        """
        Llena el selector de país. Cada país es un diccionario con "nombre" y "codigo".
        """
        self.__selector_pais.clear()
        for pais in paises:
            self.__selector_pais.addItem(pais["nombre"], pais["codigo"])
        self.__elegir_pais(codigo_elegido)

    def obtener_datos(self):
        return {
            "nombre": self.__campo_nombre.text(),
            "codigo_pais": self.__selector_pais.currentData(),
            "numero": self.__campo_numero.text(),
            "usa_whatsapp": self.__radio_whatsapp_si.isChecked(),
            "observaciones": self.__campo_observaciones.toPlainText(),
            "autoriza_datos": self.__casilla_autorizacion.isChecked()
        }

    def poner_datos(self, datos):
        """
        Llena el formulario con los datos de un cliente (para modificar) y los
        guarda como punto de partida para saber después si hubo cambios.
        """
        self.__campo_nombre.setText(datos["nombre"])
        self.__elegir_pais(datos["codigo_pais"])
        self.__campo_numero.setText(datos["numero"])
        if datos["usa_whatsapp"]:
            self.__radio_whatsapp_si.setChecked(True)
        else:
            self.__radio_whatsapp_no.setChecked(True)
        self.__campo_observaciones.setPlainText(datos["observaciones"])
        self.__datos_iniciales = self.obtener_datos()

    def hay_cambios(self):
        """
        En modificar: dice si algo cambió desde que se cargó el cliente.
        En registrar: dice si ya se escribió o se marcó algo.
        """
        if self.__datos_iniciales is not None:
            return self.obtener_datos() != self.__datos_iniciales

        datos = self.obtener_datos()
        if datos["nombre"].strip() != "":
            return True
        if datos["numero"].strip() != "":
            return True
        if datos["observaciones"].strip() != "":
            return True
        if not datos["usa_whatsapp"]:
            return True
        return datos["autoriza_datos"]

    def limpiar(self):
        self.limpiar_errores()
        self.__campo_nombre.clear()
        self.__campo_numero.clear()
        self.__campo_observaciones.clear()
        self.__radio_whatsapp_si.setChecked(True)
        self.__casilla_autorizacion.setChecked(False)
        self.__campo_nombre.setFocus()

    def enfocar_nombre(self):
        self.__campo_nombre.setFocus()

    # ------------------------------------------------------------------
    # Errores
    # ------------------------------------------------------------------
    def mostrar_errores(self, errores):
        """
        Recibe un diccionario con el mensaje de cada dato incorrecto.
        Marca en rojo cada campo con error y conserva todo lo que se escribió.
        """
        self.limpiar_errores()
        if "nombre" in errores:
            self.__poner_error(self.__error_nombre, errores["nombre"], self.__campo_nombre)
        if "telefono" in errores:
            self.__poner_error(self.__error_telefono, errores["telefono"], self.__campo_numero)
        if "observaciones" in errores:
            self.__poner_error(
                self.__error_observaciones, errores["observaciones"], self.__campo_observaciones
            )
        if "autorizacion" in errores and self.__pide_autorizacion:
            self.__poner_error(self.__error_autorizacion, errores["autorizacion"], None)

    def limpiar_errores(self):
        etiquetas = [
            self.__error_nombre, self.__error_telefono,
            self.__error_observaciones, self.__error_autorizacion
        ]
        for etiqueta in etiquetas:
            etiqueta.setText("")
            etiqueta.setVisible(False)

        campos = [self.__campo_nombre, self.__campo_numero, self.__campo_observaciones]
        for campo in campos:
            campo.setProperty("conError", False)
            self.__refrescar_estilo(campo)

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __elegir_pais(self, codigo):
        indice = self.__selector_pais.findData(codigo)
        if indice >= 0:
            self.__selector_pais.setCurrentIndex(indice)

    def __al_cambiar_observaciones(self):
        cantidad = len(self.__campo_observaciones.toPlainText())
        self.__contador_observaciones.setText(
            str(cantidad) + "/" + str(LARGO_MAXIMO_OBSERVACIONES)
        )
        excedido = cantidad > LARGO_MAXIMO_OBSERVACIONES
        self.__contador_observaciones.setProperty("excedido", excedido)
        self.__refrescar_estilo(self.__contador_observaciones)

    def __poner_error(self, etiqueta, mensaje, campo):
        etiqueta.setText(mensaje)
        etiqueta.setVisible(True)
        if campo is not None:
            campo.setProperty("conError", True)
            self.__refrescar_estilo(campo)

    def __refrescar_estilo(self, elemento):
        elemento.style().unpolish(elemento)
        elemento.style().polish(elemento)
