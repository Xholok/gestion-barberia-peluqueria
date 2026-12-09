from datetime import datetime, timedelta

from controlador.validacion_telefono import ValidadorTelefono
from controlador.formato_reserva import formatear_turno, formatear_fecha, formatear_fecha_corta

ROLES_PERMITIDOS = ["administrador", "barbero", "peluquero"]
ROL_ADMINISTRADOR = "administrador"
DIAS_POR_DEFECTO = 6
MAXIMO_DIAS_RANGO = 62
LIMITE_CITAS = 200
MAXIMO_CARACTERES_MOTIVO = 200
MINIMO_CARACTERES_MOTIVO = 5
MENSAJE_SIN_CONEXION = "No se pudo conectar con la base de datos. Verifique que MySQL esté encendido."


class CancelarReprogramarControlador:
    """
    Clase: CancelarReprogramarControlador
    Descripción: Atiende la pantalla Cancelar o reprogramar citas. Busca las
    citas activas (Pendientes o Confirmadas) por cliente y por rango de
    fechas, cancela varias a la vez con un motivo y abre la reprogramación
    de una cita. Un barbero o peluquero solo ve y cambia sus citas; el
    administrador ve las de todos y puede filtrar por barbero.
    """

    def __init__(self, vista, modelo, sesion, reloj=None):
        self.vista = vista
        self.modelo = modelo
        self.sesion = sesion
        self.__reloj = reloj
        self.__validador_telefono = ValidadorTelefono()
        self.__ultima_busqueda = None

    # ------------------------------------------------------------------
    # Preparar y buscar
    # ------------------------------------------------------------------
    def preparar(self):
        """
        Deja la pantalla lista: rango de fechas de esta semana y, para el
        administrador, la lista de barberos y peluqueros para filtrar.
        Devuelve False si no hay permiso.
        """
        if not self.__tiene_permiso():
            return False

        hoy = self.__ahora().date()
        self.vista.fijar_rango(hoy, hoy + timedelta(days=DIAS_POR_DEFECTO))

        if self.__es_administrador():
            try:
                responsables = self.modelo.listar_responsables()
            except ConnectionError:
                self.vista.mostrar_estado(MENSAJE_SIN_CONEXION)
                return True
            opciones = []
            for responsable in responsables:
                opciones.append({"valor": responsable["id_usuario"], "texto": responsable["nombre"]})
            self.vista.cargar_responsables(opciones)
        else:
            self.vista.ocultar_filtro_responsable()
        return True

    def buscar(self, texto, fecha_desde, fecha_hasta, id_responsable_elegido):
        if not self.__tiene_permiso():
            return
        if fecha_desde is None or fecha_hasta is None:
            self.vista.mostrar_citas([], self.__es_administrador())
            self.vista.mostrar_estado("Elija las fechas.")
            return
        if fecha_desde > fecha_hasta:
            self.vista.mostrar_citas([], self.__es_administrador())
            self.vista.mostrar_estado("La fecha «desde» no puede ser posterior a la fecha «hasta».")
            return
        if (fecha_hasta - fecha_desde).days > MAXIMO_DIAS_RANGO:
            self.vista.mostrar_citas([], self.__es_administrador())
            self.vista.mostrar_estado("Elija un rango de máximo " + str(MAXIMO_DIAS_RANGO) + " días.")
            return

        self.__ultima_busqueda = (texto, fecha_desde, fecha_hasta, id_responsable_elegido)
        try:
            citas = self.modelo.listar_citas_activas(
                texto, fecha_desde, fecha_hasta,
                self.__responsable_a_filtrar(id_responsable_elegido), LIMITE_CITAS
            )
        except ConnectionError:
            self.vista.mostrar_citas([], self.__es_administrador())
            self.vista.mostrar_estado(MENSAJE_SIN_CONEXION)
            return

        filas = []
        for cita in citas:
            filas.append({
                "id_reserva": cita["id_reserva"],
                "fecha": formatear_fecha_corta(cita["fecha"]),
                "hora": formatear_turno(cita["hora_inicio"], cita["hora_fin"]),
                "cliente": cita["cliente"],
                "telefono": self.__validador_telefono.formatear(cita["telefono"]),
                "servicio": cita["servicio"],
                "responsable": cita["responsable"],
                "estado": cita["estado"]
            })
        self.vista.mostrar_citas(filas, self.__es_administrador())
        self.vista.mostrar_estado(self.__texto_estado(len(filas), fecha_desde, fecha_hasta))

    def refrescar(self):
        """
        Repite la última búsqueda. Se usa cada minuto (las citas que ya
        empezaron dejan de estar activas) y al volver de reprogramar.
        """
        if self.__ultima_busqueda is not None:
            texto, desde, hasta, responsable = self.__ultima_busqueda
            self.buscar(texto, desde, hasta, responsable)

    # ------------------------------------------------------------------
    # Acciones sobre las citas marcadas
    # ------------------------------------------------------------------
    def cancelar_seleccionadas(self, ids_reserva):
        if not self.__tiene_permiso():
            return
        if len(ids_reserva) == 0:
            self.vista.mostrar_aviso("Marque primero las citas que quiere cancelar.")
            return

        motivo = self.vista.pedir_motivo_cancelacion(len(ids_reserva))
        if motivo is None:
            return
        motivo = " ".join(motivo.split())
        if len(motivo) < MINIMO_CARACTERES_MOTIVO:
            self.vista.mostrar_aviso(
                "Escriba el motivo de la cancelación (mínimo "
                + str(MINIMO_CARACTERES_MOTIVO) + " caracteres). No se canceló ninguna cita."
            )
            return
        if len(motivo) > MAXIMO_CARACTERES_MOTIVO:
            self.vista.mostrar_aviso(
                "El motivo puede tener máximo " + str(MAXIMO_CARACTERES_MOTIVO)
                + " caracteres. No se canceló ninguna cita."
            )
            return

        try:
            canceladas = self.modelo.cancelar_citas(
                ids_reserva, motivo, self.sesion.obtener_id(), self.__responsable_a_filtrar(None)
            )
        except ConnectionError:
            self.vista.mostrar_aviso(MENSAJE_SIN_CONEXION + " No se canceló ninguna cita.")
            return

        mensaje = self.__texto_canceladas(canceladas)
        no_canceladas = len(ids_reserva) - canceladas
        if no_canceladas > 0:
            mensaje = mensaje + "\n\n" + self.__texto_no_canceladas(no_canceladas)
        self.vista.mostrar_aviso(mensaje)
        self.refrescar()

    def reprogramar_seleccionada(self, ids_reserva):
        if not self.__tiene_permiso():
            return
        if len(ids_reserva) != 1:
            self.vista.mostrar_aviso("Para reprogramar, marque una sola cita.")
            return
        self.vista.abrir_reprogramar(ids_reserva[0])

    def volver(self):
        self.vista.volver_a_gestion()

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __tiene_permiso(self):
        if not self.sesion.hay_sesion_iniciada():
            self.vista.mostrar_aviso("Debe iniciar sesión para cancelar o reprogramar citas.")
            return False
        if self.sesion.obtener_rol() not in ROLES_PERMITIDOS:
            self.vista.mostrar_aviso("Su rol no permite cancelar ni reprogramar citas.")
            return False
        return True

    def __es_administrador(self):
        return self.sesion.obtener_rol() == ROL_ADMINISTRADOR

    def __responsable_a_filtrar(self, id_responsable_elegido):
        """
        Un barbero o peluquero siempre queda limitado a sus propias citas,
        sin importar lo que llegue desde la pantalla. El administrador ve
        el barbero que eligió, o todos (None).
        """
        if self.__es_administrador():
            return id_responsable_elegido
        return self.sesion.obtener_id()

    def __texto_estado(self, cantidad, fecha_desde, fecha_hasta):
        rango = "del " + formatear_fecha(fecha_desde) + " al " + formatear_fecha(fecha_hasta)
        if cantidad == 0:
            return "No hay citas pendientes ni confirmadas " + rango + "."
        if cantidad >= LIMITE_CITAS:
            return (
                "Se muestran las primeras " + str(LIMITE_CITAS) + " citas " + rango
                + ". Acorte las fechas o busque por cliente."
            )
        if cantidad == 1:
            return "1 cita activa " + rango + "."
        return str(cantidad) + " citas activas " + rango + "."

    def __texto_canceladas(self, cantidad):
        if cantidad == 0:
            return "No se canceló ninguna cita."
        if cantidad == 1:
            return "Se canceló 1 cita. Su horario quedó libre."
        return "Se cancelaron " + str(cantidad) + " citas. Sus horarios quedaron libres."

    def __texto_no_canceladas(self, cantidad):
        if cantidad == 1:
            inicio = "1 cita no se pudo cancelar"
        else:
            inicio = str(cantidad) + " citas no se pudieron cancelar"
        return inicio + " porque ya cambiaron de estado (por ejemplo, ya empezaron)."

    def __ahora(self):
        if self.__reloj is not None:
            return self.__reloj()
        return datetime.now()
