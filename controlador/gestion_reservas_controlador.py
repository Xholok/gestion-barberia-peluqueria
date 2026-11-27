ROLES_PERMITIDOS = ["administrador", "barbero", "peluquero"]


class GestionReservasControlador:
    """
    Clase: GestionReservasControlador
    Descripción: Atiende los clics de la pantalla Gestión de reservas.
    Antes de abrir una opción revisa que haya una sesión iniciada y que
    el rol tenga permiso. Por ahora solo está la opción Crear reserva.
    """

    def __init__(self, vista, sesion):
        self.vista = vista
        self.sesion = sesion

    def abrir_crear_reserva(self):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.solicitar_inicio_sesion()
            return
        if self.sesion.obtener_rol() not in ROLES_PERMITIDOS:
            self.vista.mostrar_aviso("Acceso denegado: su rol no permite crear reservas.")
            return
        self.vista.abrir_crear_reserva()

    def volver_al_panel(self):
        self.vista.volver_al_panel()
