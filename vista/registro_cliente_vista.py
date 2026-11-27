from PySide6.QtCore import Signal

from vista.pantalla_formulario_cliente import PantallaFormularioCliente


class RegistroClienteVista(PantallaFormularioCliente):
    """
    Clase: RegistroClienteVista
    Descripción: Es la pantalla para registrar un cliente nuevo. Usa el marco
    común (PantallaFormularioCliente) con el formulario que pide la autorización
    de datos, y le pasa al controlador lo que se escribió. No decide si los
    datos están bien.
    También se puede abrir desde Crear reserva: al registrar, avisa con la
    señal cliente_registrado para volver a la reserva con el cliente elegido.
    """

    volver_solicitado = Signal()
    cliente_registrado = Signal(int)

    def __init__(self, texto_volver="Volver a Gestión de clientes"):
        super().__init__(
            nombre_objeto="RegistroCliente",
            titulo_ventana="Registrar cliente",
            texto_volver=texto_volver,
            texto_titulo="Registrar cliente",
            texto_subtitulo="Los campos marcados con * son obligatorios.",
            texto_boton="Registrar cliente",
            color_principal="#15803D",
            color_hover="#16A34A",
            color_presionado="#166534",
            pide_autorizacion=True
        )

    def _al_presionar_principal(self):
        self._limpiar_mensajes()
        datos = self._formulario.obtener_datos()
        self._controlador.registrar_cliente(
            datos["nombre"],
            datos["codigo_pais"],
            datos["numero"],
            datos["usa_whatsapp"],
            datos["observaciones"],
            datos["autoriza_datos"]
        )

    def _al_presionar_cancelar(self):
        self._controlador.cancelar(self._formulario.hay_cambios())

    def limpiar_formulario(self):
        self._limpiar_mensajes()
        self._formulario.limpiar()

    def volver_a_gestion(self):
        self.volver_solicitado.emit()

    def avisar_cliente_registrado(self, id_persona):
        self.cliente_registrado.emit(id_persona)
