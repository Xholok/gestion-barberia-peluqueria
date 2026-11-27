ROLES_PERMITIDOS = ["administrador", "barbero", "peluquero"]


class GestionClientesControlador:
    """
    Clase: GestionClientesControlador
    Descripción: Atiende los clics de la pantalla Gestión de clientes.
    Antes de abrir cualquier opción revisa que haya una sesión iniciada
    y que el rol de quien la inició tenga permiso.
    Las opciones son dos: registrar cliente y consultar clientes. Modificar
    y eliminar se hacen desde Consultar clientes, después de elegir al cliente.
    """

    def __init__(self, vista, sesion):
        self.vista = vista
        self.sesion = sesion

    def abrir_registro_cliente(self):
        if self.__tiene_permiso("registrar"):
            self.vista.abrir_formulario_registro()

    def abrir_consulta_clientes(self):
        if self.__tiene_permiso("consultar"):
            self.vista.abrir_consulta()

    def volver_al_panel(self):
        self.vista.volver_al_panel()

    def __tiene_permiso(self, accion):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.solicitar_inicio_sesion()
            return False
        if self.sesion.obtener_rol() not in ROLES_PERMITIDOS:
            self.vista.mostrar_aviso("Acceso denegado: su rol no permite " + accion + " clientes.")
            return False
        return True
