from datetime import datetime

from modelo.reserva_modelo import HorarioOcupadoError, PersonaOcupadaError, CitaNoModificableError
from controlador.calculo_disponibilidad import CalculoDisponibilidad
from controlador.validacion_telefono import ValidadorTelefono
from controlador.formato_reserva import formatear_hora, formatear_turno, formatear_fecha
from controlador.opciones_horario import preparar_opciones, mensaje_de_libres

ROLES_PERMITIDOS = ["administrador", "barbero", "peluquero"]
ROL_ADMINISTRADOR = "administrador"
ESTADOS_ACTIVOS = ["Pendiente", "Confirmada"]
SEGUNDOS_POR_MINUTO = 60
MENSAJE_SIN_CONEXION = "No se pudo conectar con la base de datos. Verifique que MySQL esté encendido."
MENSAJE_YA_NO_SE_PUEDE = (
    "Esta cita ya no se puede reprogramar: cambió de estado (por ejemplo, ya empezó "
    "o la cancelaron) o no es de su agenda."
)


class ReprogramarReservaControlador:
    """
    Clase: ReprogramarReservaControlador
    Descripción: Atiende la pantalla Reprogramar cita. Muestra los horarios
    del mismo barbero en la fecha elegida (con los mismos colores y reglas de
    Crear reserva) y mueve la cita al horario nuevo. La cita conserva su
    duración y vuelve a quedar Pendiente.
    """

    def __init__(self, vista, modelo, sesion, reloj=None):
        self.vista = vista
        self.modelo = modelo
        self.sesion = sesion
        self.__reloj = reloj
        self.__calculo = CalculoDisponibilidad()
        self.__validador_telefono = ValidadorTelefono()
        self.__cita = None
        self.__duracion_minutos = 0
        self.__ultima_fecha = None

    # ------------------------------------------------------------------
    # Cargar la cita
    # ------------------------------------------------------------------
    def cargar(self, id_reserva):
        """
        Carga la cita a reprogramar. Devuelve False (y avisa) si no existe,
        ya no está activa o no es del barbero que inició sesión.
        """
        if not self.__tiene_permiso():
            return False
        try:
            cita = self.modelo.obtener_reserva(id_reserva)
        except ConnectionError:
            self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
            return False
        if cita is None or not self.__se_puede_cambiar(cita):
            self.vista.mostrar_error_general(MENSAJE_YA_NO_SE_PUEDE)
            return False

        self.__cita = cita
        self.__duracion_minutos = self.__minutos_entre(cita["hora_inicio"], cita["hora_fin"])
        self.vista.mostrar_cita({
            "codigo": cita["codigo"],
            "cliente": cita["cliente"],
            "telefono": self.__validador_telefono.formatear(cita["telefono"]),
            "servicio": cita["servicio"] + " (" + str(self.__duracion_minutos) + " minutos)",
            "responsable": cita["responsable"],
            "fecha": formatear_fecha(cita["fecha"]),
            "hora": formatear_turno(cita["hora_inicio"], cita["hora_fin"]),
            "estado": cita["estado"]
        })
        hoy = self.__ahora().date()
        self.vista.establecer_fecha_minima(hoy)
        fecha_inicial = max(cita["fecha"], hoy)
        self.vista.fijar_fecha(fecha_inicial)
        self.actualizar_horarios(fecha_inicial)
        return True

    # ------------------------------------------------------------------
    # Horarios
    # ------------------------------------------------------------------
    def actualizar_horarios(self, fecha):
        self.vista.mostrar_turno("")
        if self.__cita is None:
            return
        self.__ultima_fecha = fecha
        if fecha is None:
            self.vista.mostrar_horarios([], "Elija la nueva fecha.")
            return
        if fecha < self.__ahora().date():
            self.vista.mostrar_horarios([], "La fecha no puede ser anterior a hoy.")
            return

        try:
            franjas = self.modelo.obtener_horario(self.__cita["id_responsable"], fecha.isoweekday())
            ocupados = self.modelo.listar_reservas_del_dia(
                self.__cita["id_responsable"], fecha, excluir_id_reserva=self.__cita["id_reserva"]
            )
        except ConnectionError:
            self.vista.mostrar_horarios([], MENSAJE_SIN_CONEXION)
            return

        if len(franjas) == 0:
            self.vista.mostrar_horarios([], self.__cita["responsable"] + " no trabaja ese día.")
            return
        horarios = self.__calculo.estado_de_horarios(
            franjas, ocupados, self.__duracion_minutos, self.__hora_minima(fecha)
        )
        if len(horarios) == 0:
            self.vista.mostrar_horarios([], "Ya pasó la jornada de ese día.")
            return
        opciones, cantidad_libres = preparar_opciones(horarios)
        self.vista.mostrar_horarios(opciones, mensaje_de_libres(cantidad_libres))

    def elegir_hora(self, hora_inicio):
        if self.__cita is None or hora_inicio is None:
            self.vista.mostrar_turno("")
            return
        hora_fin = self.__calculo.calcular_hora_fin(hora_inicio, self.__duracion_minutos)
        self.vista.mostrar_turno("Nuevo turno: " + formatear_turno(hora_inicio, hora_fin))

    def refrescar(self):
        """Vuelve a consultar los horarios (se usa cada minuto)."""
        if self.__cita is not None and self.__ultima_fecha is not None:
            self.actualizar_horarios(self.__ultima_fecha)

    # ------------------------------------------------------------------
    # Guardar
    # ------------------------------------------------------------------
    def guardar(self, fecha, hora_inicio):
        if not self.__tiene_permiso() or self.__cita is None:
            return

        errores = {}
        if fecha is None:
            errores["fecha"] = "Elija la nueva fecha."
        elif fecha < self.__ahora().date():
            errores["fecha"] = "La fecha no puede ser anterior a hoy."
        if hora_inicio is None:
            errores["hora"] = "Elija la nueva hora."
        elif fecha == self.__cita["fecha"] and hora_inicio == self.__cita["hora_inicio"]:
            errores["hora"] = "Es el mismo horario que ya tiene la cita. Elija otro."

        if len(errores) == 0:
            try:
                mensaje_hora = self.__revisar_hora_libre(fecha, hora_inicio)
            except ConnectionError:
                self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
                return
            if mensaje_hora != "":
                errores["hora"] = mensaje_hora

        if len(errores) > 0:
            self.vista.mostrar_errores(errores)
            return

        hora_fin = self.__calculo.calcular_hora_fin(hora_inicio, self.__duracion_minutos)
        try:
            self.modelo.reprogramar_cita(
                self.__cita["id_reserva"], fecha, hora_inicio, hora_fin, self.__responsable_a_filtrar()
            )
        except HorarioOcupadoError:
            self.vista.mostrar_errores({"hora": "Otro usuario acaba de tomar ese horario. Elija otro."})
            self.actualizar_horarios(fecha)
            return
        except PersonaOcupadaError:
            self.vista.mostrar_errores({
                "hora": self.__cita["cliente"] + " ya tiene otra cita que se cruza con ese horario."
            })
            return
        except CitaNoModificableError:
            self.vista.mostrar_error_general(MENSAJE_YA_NO_SE_PUEDE)
            self.vista.volver_a_lista()
            return
        except ConnectionError:
            self.vista.mostrar_error_general(
                "No se pudo reprogramar la cita. Verifique que MySQL esté encendido."
            )
            return

        self.vista.mostrar_exito(
            "Cita reprogramada\n\n"
            + "Código: " + self.__cita["codigo"] + "\n"
            + "Cliente: " + self.__cita["cliente"] + "\n"
            + "Nueva fecha: " + formatear_fecha(fecha) + "\n"
            + "Nueva hora: " + formatear_turno(hora_inicio, hora_fin) + "\n\n"
            + "La cita quedó Pendiente: se confirma el día de la cita."
        )
        self.vista.volver_a_lista()

    def cancelar(self, hay_cambios):
        if hay_cambios:
            if not self.vista.confirmar_descartar():
                return
        self.vista.volver_a_lista()

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __tiene_permiso(self):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.mostrar_error_general("Debe iniciar sesión para reprogramar citas.")
            return False
        if self.sesion.obtener_rol() not in ROLES_PERMITIDOS:
            self.vista.mostrar_error_general("Su rol no permite reprogramar citas.")
            return False
        return True

    def __responsable_a_filtrar(self):
        if self.sesion.obtener_rol() == ROL_ADMINISTRADOR:
            return None
        return self.sesion.obtener_id()

    def __se_puede_cambiar(self, cita):
        if cita["estado"] not in ESTADOS_ACTIVOS:
            return False
        filtro = self.__responsable_a_filtrar()
        return filtro is None or cita["id_responsable"] == filtro

    def __revisar_hora_libre(self, fecha, hora_inicio):
        """
        Vuelve a calcular con los datos actuales de la base. Devuelve "" si la
        hora sigue libre, o el mensaje de error con hasta tres horarios cercanos.
        """
        franjas = self.modelo.obtener_horario(self.__cita["id_responsable"], fecha.isoweekday())
        ocupados = self.modelo.listar_reservas_del_dia(
            self.__cita["id_responsable"], fecha, excluir_id_reserva=self.__cita["id_reserva"]
        )
        libres = self.__calculo.horarios_libres(
            franjas, ocupados, self.__duracion_minutos, self.__hora_minima(fecha)
        )
        if hora_inicio in libres:
            return ""
        mensaje = "Ese horario no está disponible: se cruza con otro turno o queda fuera del horario laboral."
        alternativas = self.__calculo.proponer_alternativas(libres, hora_inicio)
        if len(alternativas) == 0:
            return mensaje + " No quedan horarios libres ese día."
        textos = []
        for hora in alternativas:
            textos.append(formatear_hora(hora))
        return mensaje + " Horarios cercanos: " + ", ".join(textos)

    def __minutos_entre(self, hora_inicio, hora_fin):
        inicio = datetime.combine(datetime.min, hora_inicio)
        fin = datetime.combine(datetime.min, hora_fin)
        return int((fin - inicio).total_seconds() // SEGUNDOS_POR_MINUTO)

    def __hora_minima(self, fecha):
        ahora = self.__ahora()
        if fecha == ahora.date():
            return ahora.time()
        return None

    def __ahora(self):
        if self.__reloj is not None:
            return self.__reloj()
        return datetime.now()
