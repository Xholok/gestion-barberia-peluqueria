from modelo.cliente_modelo import TelefonoRepetidoError
from controlador.validacion_cliente import ValidadorCliente
from controlador.validacion_telefono import ValidadorTelefono

MENSAJE_SIN_CONEXION = "No se pudo conectar con la base de datos. Verifique que MySQL esté encendido."


class ModificarClienteControlador:
    """
    Clase: ModificarClienteControlador
    Descripción: Carga los datos de un cliente en el formulario de modificar,
    revisa los cambios con las mismas reglas del registro (ValidadorCliente)
    y le pide al modelo que los guarde. La autorización de datos no se cambia
    aquí: el cliente ya la dio al registrarse.
    """

    def __init__(self, vista, modelo, sesion):
        self.vista = vista
        self.modelo = modelo
        self.sesion = sesion
        self.__validador = ValidadorCliente()
        self.__validador_telefono = ValidadorTelefono()
        self.__id_cliente = None
        self.__id_persona = None

    def cargar_cliente(self, id_cliente):
        """
        Busca al cliente y llena el formulario. Devuelve True si se pudo cargar.
        """
        try:
            cliente = self.modelo.obtener_cliente(id_cliente)
        except ConnectionError:
            self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
            return False

        if cliente is None:
            self.vista.mostrar_error_general("El cliente ya no existe.")
            return False

        self.__id_cliente = cliente["id_cliente"]
        self.__id_persona = cliente["id_persona"]
        partes_telefono = self.__validador_telefono.separar(cliente["telefono"])

        self.vista.cargar_paises(self.__validador_telefono.obtener_paises(), partes_telefono["codigo_pais"])
        self.vista.mostrar_cliente({
            "codigo": cliente["codigo"],
            "nombre": cliente["nombre"],
            "codigo_pais": partes_telefono["codigo_pais"],
            "numero": partes_telefono["numero"],
            "usa_whatsapp": cliente["usa_whatsapp"],
            "observaciones": cliente["observaciones"],
            "estado": cliente["estado"]
        })
        return True

    def guardar_cambios(self, nombre, codigo_pais, numero, usa_whatsapp, observaciones):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.mostrar_error_general("Debe iniciar sesión para modificar clientes.")
            return
        if self.__id_cliente is None:
            self.vista.mostrar_error_general("No hay un cliente cargado para modificar.")
            return

        nombre = self.__validador.limpiar_nombre(nombre)
        observaciones = observaciones.strip()

        revision = self.__validador.revisar_datos(nombre, codigo_pais, numero, observaciones)
        errores = revision["errores"]
        telefono = revision["telefono"]

        if "telefono" not in errores:
            try:
                dueno = self.modelo.buscar_por_telefono(telefono)
            except ConnectionError:
                self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
                return
            if dueno is not None and dueno["id_persona"] != self.__id_persona:
                errores["telefono"] = self.__validador.mensaje_telefono_ocupado(dueno)

        if len(errores) > 0:
            self.vista.mostrar_errores(errores)
            return

        if observaciones == "":
            observaciones = None

        try:
            existe = self.modelo.actualizar_cliente(
                self.__id_cliente, nombre, telefono, usa_whatsapp, observaciones
            )
        except TelefonoRepetidoError:
            self.vista.mostrar_errores(
                {"telefono": "Este teléfono acaba de ser registrado por otra persona."}
            )
            return
        except ConnectionError:
            self.vista.mostrar_error_general(
                "No se pudieron guardar los cambios. Verifique que MySQL esté encendido."
            )
            return

        if not existe:
            self.vista.mostrar_error_general("El cliente ya no existe.")
            return

        self.vista.mostrar_exito("Los cambios del cliente " + nombre + " se guardaron.")
        self.vista.volver_a_lista()

    def cancelar(self, hay_cambios):
        if hay_cambios:
            if not self.vista.confirmar_descartar():
                return
        self.vista.volver_a_lista()
