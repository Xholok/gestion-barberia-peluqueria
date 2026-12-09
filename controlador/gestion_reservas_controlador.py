ROLES_PERMITIDOS = ["administrador", "barbero", "peluquero"]


class GestionReservasControlador:
    """
    Clase: GestionReservasControlador
    Descripción: Atiende los clics de la pantalla Gestión de reservas.
    Antes de abrir una opción revisa que haya una sesión iniciada y que
    el rol tenga permiso. Opciones: Crear reserva y Cancelar o reprogramar.
    """

    def __init__(self, vista, sesion):
        self.vista = vista
        self.sesion = sesion

    def abrir_crear_reserva(self):
        if self.__tiene_permiso("crear reservas"):
            self.vista.abrir_crear_reserva()

    def abrir_cancelar_reprogramar(self):
        if self.__tiene_permiso("cancelar ni reprogramar citas"):
            self.vista.abrir_cancelar_reprogramar()

    def volver_al_panel(self):
        self.vista.volver_al_panel()

    def __tiene_permiso(self, accion):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.solicitar_inicio_sesion()
            return False
        if self.sesion.obtener_rol() not in ROLES_PERMITIDOS:
            self.vista.mostrar_aviso("Acceso denegado: su rol no permite " + accion + ".")
            return False
        return True
