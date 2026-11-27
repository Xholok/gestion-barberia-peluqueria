from datetime import datetime

from modelo.reserva_modelo import HorarioOcupadoError, PersonaOcupadaError, ResponsableNoValidoError
from controlador.calculo_disponibilidad import CalculoDisponibilidad
from controlador.validacion_telefono import ValidadorTelefono
from controlador.formato_reserva import formatear_hora, formatear_turno, formatear_fecha

ROLES_PERMITIDOS = ["administrador", "barbero", "peluquero"]
ROLES_QUE_ATIENDEN = ["barbero", "peluquero"]
LIMITE_PERSONAS = 20
MINIMO_LETRAS_BUSQUEDA = 2
MENSAJE_SIN_CONEXION = "No se pudo conectar con la base de datos. Verifique que MySQL esté encendido."


class CrearReservaControlador:
    """
    Clase: CrearReservaControlador
    Descripción: Atiende la pantalla de crear reserva. Si quien inició sesión
    es barbero o peluquero, la reserva es para su propia agenda; si es el
    administrador, elige a quién asignarla. Busca a la persona, muestra la
    duración, los horarios libres y la agenda, revisa los datos y le pide al
    modelo que guarde la reserva. Toda reserva nace Pendiente: se confirma
    el mismo día desde la agenda del inicio.
    Los horarios libres los calcula CalculoDisponibilidad.
    """

    def __init__(self, vista, modelo, sesion, reloj=None):
        self.vista = vista
        self.modelo = modelo
        self.sesion = sesion
        self.__reloj = reloj
        self.__calculo = CalculoDisponibilidad()
        self.__validador_telefono = ValidadorTelefono()
        self.__servicios = {}
        self.__responsables = {}
        self.__personas = {}
        self.__ultima_consulta = None

    # ------------------------------------------------------------------
    # Preparar la pantalla
    # ------------------------------------------------------------------
    def preparar_formulario(self):
        """
        Carga barberos y servicios. Devuelve False si no se puede abrir la pantalla.
        """
        if not self.__tiene_permiso():
            return False
        try:
            responsables = self.modelo.listar_responsables()
            servicios = self.modelo.listar_servicios_habilitados()
        except ConnectionError:
            self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
            return False

        opciones_responsables = []
        for responsable in responsables:
            self.__responsables[responsable["id_usuario"]] = responsable
            opciones_responsables.append({
                "id": responsable["id_usuario"],
                "nombre": responsable["nombre"] + " (" + responsable["rol"] + ")"
            })

        opciones_servicios = []
        for servicio in servicios:
            self.__servicios[servicio["id_servicio"]] = servicio
            opciones_servicios.append({
                "id": servicio["id_servicio"],
                "nombre": servicio["nombre"] + " · " + str(servicio["duracion_minutos"]) + " min"
            })

        self.vista.establecer_fecha_minima(self.__ahora().date())
        if self.__atiende_quien_inicio_sesion():
            # Un barbero o peluquero crea reservas para su propia agenda:
            # no elige responsable, queda él mismo.
            yo = self.__responsables[self.sesion.obtener_id()]
            self.vista.fijar_responsable(yo["id_usuario"], yo["nombre"] + " (usted)")
        else:
            # El administrador no atiende turnos: elige a quién le asigna la reserva.
            self.vista.cargar_responsables(opciones_responsables)
        self.vista.cargar_servicios(opciones_servicios)
        if len(responsables) == 0:
            self.vista.mostrar_error_general(
                "No hay barberos ni peluqueros registrados. Cree uno con crear_usuario.py."
            )
        return True

    # ------------------------------------------------------------------
    # Persona que recibe el servicio (cliente o usuario del sistema)
    # ------------------------------------------------------------------
    def buscar_personas(self, texto):
        texto = texto.strip()
        if len(texto) < MINIMO_LETRAS_BUSQUEDA:
            self.vista.mostrar_personas([], "Escriba al menos 2 letras del nombre o 3 números del teléfono.")
            return
        try:
            personas = self.modelo.buscar_personas(texto, LIMITE_PERSONAS)
        except ConnectionError:
            self.vista.mostrar_personas([], MENSAJE_SIN_CONEXION)
            return

        id_persona_propia = None
        if self.__atiende_quien_inicio_sesion():
            id_persona_propia = self.__responsables[self.sesion.obtener_id()]["id_persona"]

        self.__personas = {}
        resultados = []
        for persona in personas:
            if persona["id_persona"] != id_persona_propia:
                self.__personas[persona["id_persona"]] = persona
                resultados.append({
                    "id_persona": persona["id_persona"],
                    "nombre": persona["nombre"],
                    "detalle": self.__validador_telefono.formatear(persona["telefono"]) + " · " + persona["tipo"]
                })

        if len(resultados) == 0:
            mensaje = "No hay resultados para «" + texto + "»."
        elif len(resultados) == 1:
            mensaje = "1 resultado. Haga clic para elegirlo."
        else:
            mensaje = str(len(resultados)) + " resultados. Haga clic en uno para elegirlo."
        self.vista.mostrar_personas(resultados, mensaje)

    def elegir_persona(self, id_persona):
        """
        Marca a la persona elegida. Si no está en la última búsqueda (por
        ejemplo, un cliente recién registrado), la consulta en la base de datos.
        """
        persona = self.__personas.get(id_persona)
        if persona is None:
            try:
                persona = self.modelo.obtener_persona(id_persona)
            except ConnectionError:
                self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
                return
        if persona is None:
            self.vista.mostrar_aviso("Esa persona no está disponible para reservar.")
            return
        texto = (
            persona["nombre"] + " · "
            + self.__validador_telefono.formatear(persona["telefono"]) + " · " + persona["tipo"]
        )
        self.vista.mostrar_persona_elegida(persona["id_persona"], texto)

    def registrar_cliente_nuevo(self):
        self.vista.abrir_registro_cliente()

    # ------------------------------------------------------------------
    # Servicio, horarios y agenda
    # ------------------------------------------------------------------
    def cambiar_servicio(self, id_servicio):
        servicio = self.__servicios.get(id_servicio)
        if servicio is None:
            self.vista.mostrar_duracion("")
            return
        self.vista.mostrar_duracion("Duración: " + str(servicio["duracion_minutos"]) + " minutos")

    def actualizar_horarios(self, id_responsable, id_servicio, fecha):
        """
        Muestra la agenda del barbero en esa fecha y, si ya hay servicio,
        las horas en que se puede empezar el turno.
        """
        self.vista.mostrar_turno("")
        responsable = self.__responsables.get(id_responsable)
        if responsable is None or fecha is None:
            self.__ultima_consulta = None
            self.vista.mostrar_horarios([], "Elija el barbero o peluquero y la fecha para ver los horarios.")
            self.vista.mostrar_agenda("Agenda", [], "Elija un barbero o peluquero y una fecha.")
            return
        self.__ultima_consulta = (id_responsable, id_servicio, fecha)

        titulo = "Agenda de " + responsable["nombre"] + "\n" + formatear_fecha(fecha)
        if fecha < self.__ahora().date():
            self.vista.mostrar_horarios([], "La fecha no puede ser anterior a hoy.")
            self.vista.mostrar_agenda(titulo, [], "")
            return

        try:
            franjas = self.modelo.obtener_horario(id_responsable, fecha.isoweekday())
            ocupados = self.modelo.listar_reservas_del_dia(id_responsable, fecha)
        except ConnectionError:
            self.vista.mostrar_horarios([], MENSAJE_SIN_CONEXION)
            return

        self.vista.mostrar_agenda(titulo, self.__preparar_agenda(ocupados), "No tiene turnos ese día.")

        servicio = self.__servicios.get(id_servicio)
        if len(franjas) == 0:
            self.vista.mostrar_horarios([], responsable["nombre"] + " no trabaja ese día.")
            return
        if servicio is None:
            self.vista.mostrar_horarios([], "Elija el servicio para ver los horarios libres.")
            return

        horarios = self.__calculo.estado_de_horarios(
            franjas, ocupados, servicio["duracion_minutos"], self.__hora_minima(fecha)
        )
        if len(horarios) == 0:
            self.vista.mostrar_horarios([], "Ya pasó la jornada de ese día.")
            return

        opciones = []
        cantidad_libres = 0
        for horario in horarios:
            if horario["estado"] == "libre":
                cantidad_libres = cantidad_libres + 1
            opciones.append({
                "valor": horario["hora"],
                "texto": formatear_hora(horario["hora"]),
                "estado": horario["estado"],
                "detalle": self.__explicar_horario(horario)
            })

        if cantidad_libres == 0:
            mensaje = "No quedan horarios libres ese día para este servicio."
        elif cantidad_libres == 1:
            mensaje = "1 horario libre."
        else:
            mensaje = str(cantidad_libres) + " horarios libres."
        self.vista.mostrar_horarios(opciones, mensaje)

    def elegir_hora(self, id_servicio, hora_inicio):
        """
        Muestra a qué hora empieza y termina el turno elegido.
        """
        servicio = self.__servicios.get(id_servicio)
        if servicio is None or hora_inicio is None:
            self.vista.mostrar_turno("")
            return
        hora_fin = self.__calculo.calcular_hora_fin(hora_inicio, servicio["duracion_minutos"])
        self.vista.mostrar_turno("Turno: " + formatear_turno(hora_inicio, hora_fin))

    # ------------------------------------------------------------------
    # Crear y confirmar
    # ------------------------------------------------------------------
    def crear_reserva(self, id_persona, id_responsable, id_servicio, fecha, hora_inicio):
        if not self.__tiene_permiso():
            return

        errores = {}
        responsable = self.__responsables.get(id_responsable)
        servicio = self.__servicios.get(id_servicio)

        if id_persona is None:
            errores["persona"] = "Elija a quién es la reserva."
        if responsable is None:
            errores["responsable"] = "Elija el barbero o peluquero."
        if servicio is None:
            errores["servicio"] = "Elija el servicio."
        if fecha is None:
            errores["fecha"] = "Elija la fecha."
        elif fecha < self.__ahora().date():
            errores["fecha"] = "La fecha no puede ser anterior a hoy."
        if hora_inicio is None:
            errores["hora"] = "Elija la hora."

        if id_persona is not None and responsable is not None:
            if responsable["id_persona"] == id_persona:
                errores["persona"] = (
                    "Es la misma persona que va a atender. Elija otro barbero o peluquero."
                )

        if len(errores) == 0:
            try:
                mensaje_hora = self.__revisar_hora_libre(id_responsable, servicio, fecha, hora_inicio)
            except ConnectionError:
                self.vista.mostrar_error_general(MENSAJE_SIN_CONEXION)
                return
            if mensaje_hora != "":
                errores["hora"] = mensaje_hora

        if len(errores) > 0:
            self.vista.mostrar_errores(errores)
            return

        hora_fin = self.__calculo.calcular_hora_fin(hora_inicio, servicio["duracion_minutos"])
        try:
            resultado = self.modelo.guardar_reserva(
                id_persona, id_responsable, id_servicio, fecha,
                hora_inicio, hora_fin, self.sesion.obtener_id()
            )
            reserva = self.modelo.obtener_reserva(resultado["id_reserva"])
        except HorarioOcupadoError:
            try:
                mensaje = self.__revisar_hora_libre(id_responsable, servicio, fecha, hora_inicio)
            except ConnectionError:
                mensaje = ""
            if mensaje == "":
                mensaje = "Otro usuario acaba de tomar ese horario. Elija otro."
            self.vista.mostrar_errores({"hora": mensaje})
            self.actualizar_horarios(id_responsable, id_servicio, fecha)
            return
        except PersonaOcupadaError:
            self.vista.mostrar_errores({
                "persona": "Esta persona ya tiene otro turno que se cruza con ese horario."
            })
            return
        except ResponsableNoValidoError:
            self.vista.mostrar_errores({"responsable": "Ese barbero o peluquero ya no está disponible."})
            return
        except ConnectionError:
            self.vista.mostrar_error_general(
                "No se pudo guardar la reserva. Verifique que MySQL esté encendido."
            )
            return

        self.vista.mostrar_exito(
            "Reserva creada\n\n"
            + "Código: " + reserva["codigo"] + "\n"
            + "Cliente: " + reserva["cliente"] + "\n"
            + "Fecha: " + formatear_fecha(reserva["fecha"]) + "\n"
            + "Hora: " + formatear_turno(reserva["hora_inicio"], reserva["hora_fin"])
        )
        self.vista.mostrar_reserva_creada(self.__preparar_detalle(reserva))
        self.vista.limpiar_despues_de_crear()
        self.actualizar_horarios(id_responsable, id_servicio, fecha)

    def refrescar(self):
        """
        Vuelve a consultar horarios y agenda con lo último elegido. Se usa
        cada minuto: así se ven las horas que ya pasaron o que se liberaron
        (por ejemplo, una reserva que quedó como "No asistió").
        """
        if self.__ultima_consulta is not None:
            self.actualizar_horarios(
                self.__ultima_consulta[0], self.__ultima_consulta[1], self.__ultima_consulta[2]
            )

    def cancelar(self, hay_datos):
        if hay_datos:
            if not self.vista.confirmar_descartar():
                return
        self.vista.volver_a_gestion()

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __atiende_quien_inicio_sesion(self):
        """
        True si quien inició sesión es un barbero o peluquero de la lista
        (es decir, atiende turnos y la reserva será para su agenda).
        """
        return (
            self.sesion.obtener_rol() in ROLES_QUE_ATIENDEN
            and self.sesion.obtener_id() in self.__responsables
        )

    def __tiene_permiso(self):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.mostrar_error_general("Debe iniciar sesión para crear reservas.")
            return False
        if self.sesion.obtener_rol() not in ROLES_PERMITIDOS:
            self.vista.mostrar_error_general("Su rol no permite crear reservas.")
            return False
        return True

    def __revisar_hora_libre(self, id_responsable, servicio, fecha, hora_inicio):
        """
        Vuelve a calcular los horarios libres con los datos actuales de la base
        de datos. Devuelve "" si la hora sigue libre, o el mensaje de error con
        hasta tres horarios cercanos para proponer.
        """
        franjas = self.modelo.obtener_horario(id_responsable, fecha.isoweekday())
        ocupados = self.modelo.listar_reservas_del_dia(id_responsable, fecha)
        libres = self.__calculo.horarios_libres(
            franjas, ocupados, servicio["duracion_minutos"], self.__hora_minima(fecha)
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

    def __explicar_horario(self, horario):
        """
        Texto que se ve al pasar el mouse sobre una hora que no se puede elegir.
        """
        if horario["estado"] == "ocupado":
            turno = horario["turno"]
            return (
                "Ocupado: " + turno["cliente"] + " · " + turno["servicio"] + " · "
                + formatear_turno(turno["hora_inicio"], turno["hora_fin"])
            )
        if horario["estado"] == "sin_tiempo":
            return (
                "No alcanza el tiempo: el servicio no termina antes del siguiente turno, "
                "del almuerzo o del cierre."
            )
        return ""

    def __hora_minima(self, fecha):
        ahora = self.__ahora()
        if fecha == ahora.date():
            return ahora.time()
        return None

    def __ahora(self):
        if self.__reloj is not None:
            return self.__reloj()
        return datetime.now()

    def __preparar_agenda(self, reservas):
        filas = []
        for reserva in reservas:
            filas.append({
                "hora": formatear_turno(reserva["hora_inicio"], reserva["hora_fin"]),
                "cliente": reserva["cliente"],
                "servicio": reserva["servicio"],
                "estado": reserva["estado"],
                "id_reserva": reserva["id_reserva"]
            })
        return filas

    def __preparar_detalle(self, reserva):
        return {
            "id_reserva": reserva["id_reserva"],
            "codigo": reserva["codigo"],
            "cliente": reserva["cliente"],
            "telefono": self.__validador_telefono.formatear(reserva["telefono"]),
            "servicio": reserva["servicio"],
            "responsable": reserva["responsable"],
            "fecha": formatear_fecha(reserva["fecha"]),
            "hora": formatear_turno(reserva["hora_inicio"], reserva["hora_fin"]),
            "estado": reserva["estado"],
            "creada": reserva["fecha_creacion"].strftime("%d/%m/%Y %H:%M") + " por " + reserva["creada_por"]
        }
