from modelo.cliente_modelo import ClienteConReservasError
from controlador.validacion_telefono import ValidadorTelefono

LIMITE_RESULTADOS = 50
ROL_ELIMINACION_DEFINITIVA = "administrador"
MENSAJE_SIN_CONEXION = "No se pudo conectar con la base de datos. Verifique que MySQL esté encendido."


class ConsultaClientesControlador:
    """
    Clase: ConsultaClientesControlador
    Descripción: Atiende la pantalla Consultar clientes. Busca clientes,
    muestra el detalle del cliente elegido y atiende las acciones sobre él:
    modificar, desactivar, reactivar y eliminar definitivamente (esta última
    solo el administrador).
    """

    def __init__(self, vista, modelo, sesion):
        self.vista = vista
        self.modelo = modelo
        self.sesion = sesion
        self.__validador_telefono = ValidadorTelefono()
        self.__ultimo_texto = ""
        self.__incluir_inactivos = False
        self.__cliente_seleccionado = None

    # ------------------------------------------------------------------
    # Búsqueda y detalle
    # ------------------------------------------------------------------
    def mostrar_recientes(self):
        self.buscar("", self.__incluir_inactivos)

    def buscar(self, texto, incluir_inactivos):
        texto = texto.strip()
        self.__ultimo_texto = texto
        self.__incluir_inactivos = incluir_inactivos
        try:
            clientes = self.modelo.listar_clientes(texto, LIMITE_RESULTADOS, incluir_inactivos)
        except ConnectionError:
            self.vista.mostrar_clientes([])
            self.vista.mostrar_estado(MENSAJE_SIN_CONEXION)
            return

        for cliente in clientes:
            cliente["telefono"] = self.__validador_telefono.formatear(cliente["telefono"])

        self.vista.mostrar_clientes(clientes)
        self.vista.mostrar_estado(self.__texto_estado(texto, len(clientes)))

        if self.__cliente_seleccionado is not None:
            sigue_en_lista = False
            for cliente in clientes:
                if cliente["id_cliente"] == self.__cliente_seleccionado["id_cliente"]:
                    sigue_en_lista = True
            if not sigue_en_lista:
                self.__cliente_seleccionado = None
                self.vista.limpiar_detalle()

    def seleccionar_cliente(self, id_cliente):
        try:
            cliente = self.modelo.obtener_cliente(id_cliente)
        except ConnectionError:
            self.vista.mostrar_aviso(MENSAJE_SIN_CONEXION)
            return

        if cliente is None:
            self.__cliente_seleccionado = None
            self.vista.limpiar_detalle()
            self.vista.mostrar_aviso("El cliente ya no existe.")
            self.__repetir_busqueda()
            return

        self.__cliente_seleccionado = cliente
        self.vista.mostrar_detalle(self.__preparar_detalle(cliente))

    def actualizar_tras_cambios(self):
        """
        Se llama al volver de modificar: repite la búsqueda y recarga el detalle.
        """
        self.__repetir_busqueda()
        if self.__cliente_seleccionado is not None:
            self.seleccionar_cliente(self.__cliente_seleccionado["id_cliente"])

    # ------------------------------------------------------------------
    # Acciones sobre el cliente elegido
    # ------------------------------------------------------------------
    def modificar_seleccionado(self):
        if not self.__hay_seleccion():
            return
        self.vista.abrir_modificar(self.__cliente_seleccionado["id_cliente"])

    def eliminar_seleccionado(self):
        if not self.__hay_seleccion():
            return
        cliente = self.__cliente_seleccionado
        puede_definitivo = self.sesion.obtener_rol() == ROL_ELIMINACION_DEFINITIVA

        opcion = self.vista.preguntar_eliminacion(cliente["nombre"], puede_definitivo)
        if opcion == "desactivar":
            self.__cambiar_estado(cliente, "Inactivo", "El cliente " + cliente["nombre"] + " quedó inactivo.")
        elif opcion == "definitivo":
            self.__eliminar_definitivamente(cliente, puede_definitivo)

    def reactivar_seleccionado(self):
        if not self.__hay_seleccion():
            return
        cliente = self.__cliente_seleccionado
        self.__cambiar_estado(cliente, "Activo", "El cliente " + cliente["nombre"] + " está activo de nuevo.")

    def volver(self):
        self.vista.volver_a_gestion()

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __hay_seleccion(self):
        if self.__cliente_seleccionado is None:
            self.vista.mostrar_aviso("Primero elija un cliente de la lista.")
            return False
        if not self.sesion.hay_sesion_iniciada():
            self.vista.mostrar_aviso("Debe iniciar sesión para hacer cambios.")
            return False
        return True

    def __cambiar_estado(self, cliente, estado, mensaje_exito):
        try:
            existe = self.modelo.cambiar_estado(cliente["id_cliente"], estado)
        except ConnectionError:
            self.vista.mostrar_aviso(MENSAJE_SIN_CONEXION)
            return
        if not existe:
            self.vista.mostrar_aviso("El cliente ya no existe.")
        else:
            self.vista.mostrar_aviso(mensaje_exito)
        self.actualizar_tras_cambios()

    def __eliminar_definitivamente(self, cliente, puede_definitivo):
        if not puede_definitivo:
            self.vista.mostrar_aviso("Solo el administrador puede eliminar clientes definitivamente.")
            return
        if not self.vista.confirmar_eliminacion_definitiva(cliente["nombre"]):
            return
        try:
            self.modelo.eliminar_definitivamente(cliente["id_cliente"])
        except ClienteConReservasError:
            self.vista.mostrar_aviso(
                "No se puede eliminar definitivamente porque tiene información relacionada "
                "(por ejemplo, reservas). Puede desactivarlo."
            )
            return
        except ConnectionError:
            self.vista.mostrar_aviso(MENSAJE_SIN_CONEXION)
            return

        self.__cliente_seleccionado = None
        self.vista.limpiar_detalle()
        self.vista.mostrar_aviso("Los datos del cliente " + cliente["nombre"] + " se eliminaron.")
        self.__repetir_busqueda()

    def __repetir_busqueda(self):
        self.buscar(self.__ultimo_texto, self.__incluir_inactivos)

    def __preparar_detalle(self, cliente):
        """
        Convierte los datos del cliente en textos listos para mostrar.
        """
        if cliente["usa_whatsapp"]:
            whatsapp = "Sí"
        else:
            whatsapp = "No"
        if cliente["observaciones"] == "":
            observaciones = "Sin observaciones."
        else:
            observaciones = cliente["observaciones"]
        return {
            "id_cliente": cliente["id_cliente"],
            "codigo": cliente["codigo"],
            "nombre": cliente["nombre"],
            "telefono": self.__validador_telefono.formatear(cliente["telefono"]),
            "whatsapp": whatsapp,
            "estado": cliente["estado"],
            "fecha_registro": cliente["fecha_registro"].strftime("%d/%m/%Y %H:%M"),
            "registrado_por": cliente["registrado_por"],
            "observaciones": observaciones,
            "activo": cliente["estado"] == "Activo"
        }

    def __texto_estado(self, texto, cantidad):
        """
        Arma el mensaje que aparece encima de la tabla.
        """
        if texto == "":
            if cantidad == 0:
                return "Aún no hay clientes registrados."
            if cantidad == 1:
                return "Mostrando el cliente registrado."
            return "Mostrando los " + str(cantidad) + " clientes registrados más recientemente."

        if cantidad == 0:
            return "No se encontraron clientes para «" + texto + "»."
        if cantidad == 1:
            return "1 cliente encontrado para «" + texto + "»."
        if cantidad == LIMITE_RESULTADOS:
            return (
                "Mostrando los primeros " + str(cantidad) + " resultados para «" + texto
                + "». Escriba más letras para afinar la búsqueda."
            )
        return str(cantidad) + " clientes encontrados para «" + texto + "»."
