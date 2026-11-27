from datetime import datetime

from controlador.formato_reserva import formatear_turno

DIAS_SEMANA = [
    "lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"
]
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
]
ROLES_QUE_ATIENDEN = ["barbero", "peluquero"]
ROLES_PERMITIDOS = ["administrador", "barbero", "peluquero"]
MENSAJE_SIN_CONEXION = "No se pudo conectar con la base de datos. Verifique que MySQL esté encendido."


class PanelPrincipalControlador:
    """
    Clase: PanelPrincipalControlador
    Descripción: Le entrega a la ventana del panel principal los datos de quien
    inició sesión, la fecha de hoy y la agenda del día, y atiende los clics.
    En la agenda, un barbero o peluquero ve sus propios turnos; el
    administrador ve los de todos. Desde aquí solo se confirman reservas
    pendientes del día (cancelar o reprogramar se hace en su propia función).
    Antes de mostrar la agenda pone al día los estados según la hora.
    """

    def __init__(self, vista, sesion, modelo, actualizador, reloj=None):
        self.vista = vista
        self.sesion = sesion
        self.modelo = modelo
        self.actualizador = actualizador
        self.__reloj = reloj

    def mostrar_panel(self):
        nombre = self.sesion.obtener_nombre()
        rol = self.sesion.obtener_rol()
        self.vista.mostrar_usuario(nombre, rol)
        self.mostrar_turnos_del_dia()

    def mostrar_turnos_del_dia(self):
        """
        Pone al día los estados y muestra los turnos de hoy. También vuelve a
        escribir la fecha, por si pasó la medianoche con el programa abierto.
        """
        self.vista.mostrar_fecha(self.__texto_fecha_de_hoy())
        try:
            self.actualizador.actualizar()
            turnos = self.modelo.listar_turnos_del_dia(self.__ahora().date(), self.__filtro_responsable())
        except ConnectionError:
            self.vista.mostrar_turnos([], MENSAJE_SIN_CONEXION)
            return

        es_administrador = self.__filtro_responsable() is None
        filas = []
        por_confirmar = 0
        for turno in turnos:
            detalle = turno["servicio"]
            if es_administrador:
                detalle = detalle + " · " + turno["responsable"]
            se_puede_confirmar = turno["estado"] == "Pendiente"
            if se_puede_confirmar:
                por_confirmar = por_confirmar + 1
            filas.append({
                "id_reserva": turno["id_reserva"],
                "hora": formatear_turno(turno["hora_inicio"], turno["hora_fin"]),
                "cliente": turno["cliente"],
                "detalle": detalle,
                "estado": turno["estado"],
                "se_puede_confirmar": se_puede_confirmar
            })

        self.vista.mostrar_turnos(filas, "Aún no hay turnos para hoy.")
        self.vista.mostrar_resumen_turnos(self.__texto_resumen(len(filas), por_confirmar))

    def confirmar_turno(self, id_reserva):
        """
        Confirma una reserva pendiente de hoy. Antes pone al día los estados,
        por si ya se cumplió el tiempo de espera y pasó a "No asistió".
        """
        if not self.sesion.hay_sesion_iniciada() or self.sesion.obtener_rol() not in ROLES_PERMITIDOS:
            self.vista.mostrar_aviso("Debe iniciar sesión para confirmar reservas.")
            return
        try:
            self.actualizador.actualizar()
            confirmada = self.modelo.confirmar_reserva(
                id_reserva, self.__ahora().date(), self.__filtro_responsable()
            )
        except ConnectionError:
            self.vista.mostrar_aviso(MENSAJE_SIN_CONEXION)
            return

        if not confirmada:
            self.vista.mostrar_aviso(
                "No se pudo confirmar: la reserva ya no está pendiente "
                "(por ejemplo, se cumplió el tiempo de espera y quedó como \"No asistió\")."
            )
        self.mostrar_turnos_del_dia()

    def abrir_modulo_reservas(self):
        self.vista.abrir_gestion_reservas()

    def abrir_modulo_clientes(self):
        self.vista.abrir_gestion_clientes()

    def __filtro_responsable(self):
        """
        Un barbero o peluquero solo ve y confirma sus turnos; el administrador, todos (None).
        """
        if self.sesion.obtener_rol() in ROLES_QUE_ATIENDEN:
            return self.sesion.obtener_id()
        return None

    def __texto_resumen(self, cantidad, por_confirmar):
        if cantidad == 0:
            return ""
        if cantidad == 1:
            texto = "1 turno"
        else:
            texto = str(cantidad) + " turnos"
        if por_confirmar == 1:
            texto = texto + " · 1 por confirmar"
        elif por_confirmar > 1:
            texto = texto + " · " + str(por_confirmar) + " por confirmar"
        return texto

    def __texto_fecha_de_hoy(self):
        hoy = self.__ahora().date()
        dia_semana = DIAS_SEMANA[hoy.weekday()].capitalize()
        mes = MESES[hoy.month - 1]
        return dia_semana + ", " + str(hoy.day) + " de " + mes + " de " + str(hoy.year)

    def __ahora(self):
        if self.__reloj is not None:
            return self.__reloj()
        return datetime.now()
