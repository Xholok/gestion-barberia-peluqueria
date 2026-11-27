from PySide6.QtCore import Signal

from vista.pantalla_formulario_cliente import PantallaFormularioCliente


class ModificarClienteVista(PantallaFormularioCliente):
    """
    Clase: ModificarClienteVista
    Descripción: Es la pantalla para cambiar los datos de un cliente. Usa el
    mismo formulario del registro, pero sin la casilla de autorización (el
    cliente ya la dio al registrarse). Le pasa al controlador los cambios.
    """

    volver_solicitado = Signal()

    def __init__(self):
        super().__init__(
            nombre_objeto="ModificarCliente",
            titulo_ventana="Modificar cliente",
            texto_volver="Volver a Consultar clientes",
            texto_titulo="Modificar cliente",
            texto_subtitulo="Cambie los datos y presione Guardar cambios.",
            texto_boton="Guardar cambios",
            color_principal="#B45309",
            color_hover="#C2620F",
            color_presionado="#92400E",
            pide_autorizacion=False
        )

    def _al_presionar_principal(self):
        self._limpiar_mensajes()
        datos = self._formulario.obtener_datos()
        self._controlador.guardar_cambios(
            datos["nombre"],
            datos["codigo_pais"],
            datos["numero"],
            datos["usa_whatsapp"],
            datos["observaciones"]
        )

    def _al_presionar_cancelar(self):
        self._controlador.cancelar(self._formulario.hay_cambios())

    def mostrar_cliente(self, datos):
        self._subtitulo.setText(
            "Código " + datos["codigo"] + " · Estado: " + datos["estado"]
            + " · Los campos marcados con * son obligatorios."
        )
        self._formulario.poner_datos(datos)

    def volver_a_lista(self):
        self.volver_solicitado.emit()
