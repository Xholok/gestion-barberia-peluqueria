from modelo.cliente_modelo import TelefonoRepetidoError
from controlador.validacion_cliente import ValidadorCliente
from controlador.validacion_telefono import ValidadorTelefono, PAIS_POR_DEFECTO

MENSAJE_SIN_CONEXION = "No se pudo conectar con la base de datos. Verifique que MySQL esté encendido."


class ClienteControlador:
    """
    Clase: ClienteControlador
    Descripción: Recibe lo que se escribió en el formulario de registro de cliente,
    revisa que los datos estén bien y que haya una sesión iniciada, y si todo
    está correcto le pide al modelo que guarde al cliente.
    Las reglas de los datos están en ValidadorCliente (compartidas con modificar).
    """

    def __init__(self, vista, modelo, sesion):
        self.vista = vista
        self.modelo = modelo
        self.sesion = sesion
        self.__validador = ValidadorCliente()
        self.__validador_telefono = ValidadorTelefono()

    def preparar_formulario(self):
        """
        Le entrega a la vista la lista de países para el teléfono.
        """
        self.vista.cargar_paises(self.__validador_telefono.obtener_paises(), PAIS_POR_DEFECTO)

    def registrar_cliente(self, nombre, codigo_pais, numero, usa_whatsapp, observaciones, autoriza_datos):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.mostrar_error_general("Debe iniciar sesión para registrar clientes.")
            return

        nombre = self.__validador.limpiar_nombre(nombre)
        observaciones = observaciones.strip()

        revision = self.__validador.revisar_datos(nombre, codigo_pais, numero, observaciones)
        errores = revision["errores"]
        telefono = revision["telefono"]

        if not autoriza_datos:
            errores["autorizacion"] = (
                "Debe confirmar que el cliente autoriza el tratamiento de sus datos."
            )

        if "telefono" not in errores:
            try:
                dueno = self.modelo.buscar_por_telefono(telefono)
            except ConnectionError:
                self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
                return
            if dueno is not None:
                errores["telefono"] = self.__validador.mensaje_telefono_ocupado(dueno)

        if len(errores) > 0:
            self.vista.mostrar_errores(errores)
            return

        if observaciones == "":
            observaciones = None

        try:
            resultado = self.modelo.guardar_cliente(
                nombre, telefono, usa_whatsapp, observaciones,
                autoriza_datos, self.sesion.obtener_id()
            )
        except TelefonoRepetidoError:
            self.vista.mostrar_errores(
                {"telefono": "Este teléfono acaba de ser registrado por otra persona."}
            )
            return
        except ConnectionError:
            self.vista.mostrar_error_general(
                "No se pudo guardar el cliente. Verifique que MySQL esté encendido."
            )
            return

        fecha_texto = resultado["fecha_registro"].strftime("%d/%m/%Y %H:%M")
        resumen = (
            "Cliente registrado\n\n"
            + "Código: " + resultado["codigo"] + "\n"
            + "Nombre: " + resultado["nombre"] + "\n"
            + "Teléfono: " + self.__validador_telefono.formatear(telefono) + "\n"
            + "Fecha y hora: " + fecha_texto + "\n"
            + "Registrado por: " + self.sesion.obtener_nombre() + "\n"
            + "Estado: Activo"
        )
        self.vista.mostrar_exito(resumen)
        self.vista.limpiar_formulario()
        self.vista.avisar_cliente_registrado(resultado["id_persona"])

    def cancelar(self, hay_datos):
        if hay_datos:
            if not self.vista.confirmar_descartar():
                return
        self.vista.volver_a_gestion()
