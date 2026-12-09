from datetime import datetime, timedelta

import mysql.connector

from modelo.texto_busqueda import nombre_completo, solo_digitos, escapar_like

ROLES_QUE_ATIENDEN = ("barbero", "peluquero")

# Estados con los que un turno ya NO ocupa la agenda: se canceló o el cliente
# no llegó. Cualquier otro estado ocupa su horario.
CONDICION_OCUPA = "estado NOT IN ('Cancelada', 'No asistió')"
MINIMO_DIGITOS_BUSQUEDA_TELEFONO = 3
# Una cita "activa" es la que todavía se puede cancelar o reprogramar.
ESTADOS_ACTIVOS = ("Pendiente", "Confirmada")
ESTADOS_ACTIVOS_SQL = "('Pendiente', 'Confirmada')"


class HorarioOcupadoError(Exception):
    """
    Se lanza cuando el barbero o peluquero ya tiene otro turno que se cruza.
    """
    pass


class PersonaOcupadaError(Exception):
    """
    Se lanza cuando la persona ya tiene otro turno a esa misma hora
    (aunque sea con otro barbero o peluquero).
    """
    pass


class ResponsableNoValidoError(Exception):
    """
    Se lanza cuando el responsable elegido no existe o no es barbero ni peluquero.
    """
    pass


class CitaNoModificableError(Exception):
    """
    La cita ya no se puede cambiar: no existe, ya no está Pendiente ni
    Confirmada (por ejemplo, ya empezó o la cancelaron), o es de otro barbero.
    """


class ReservaModelo:
    """
    Clase: ReservaModelo
    Descripción: Se encarga de los datos de las reservas en la base de datos:
    servicios, barberos y peluqueros, personas que pueden reservar, horario
    laboral, agenda del día, guardar una reserva sin cruces, confirmarla y
    los cambios de estado que dependen de la hora.
    Si no se puede usar la base de datos, avisa con un ConnectionError.
    """

    def generar_codigo(self, id_reserva):
        """
        Convierte el id de la reserva en su código: 1 -> RS-0001.
        """
        return "RS-" + str(id_reserva).zfill(4)

    # ------------------------------------------------------------------
    # Datos para llenar el formulario
    # ------------------------------------------------------------------
    def listar_servicios_habilitados(self):
        filas = self.__consultar_varias(
            "SELECT id_servicio, nombre, duracion_minutos FROM servicio "
            "WHERE habilitado = 1 ORDER BY nombre",
            ()
        )
        servicios = []
        for fila in filas:
            servicios.append({
                "id_servicio": fila[0],
                "nombre": fila[1],
                "duracion_minutos": fila[2]
            })
        return servicios

    def listar_responsables(self):
        """
        Devuelve los usuarios que atienden turnos (barberos y peluqueros).
        El administrador no aparece.
        """
        filas = self.__consultar_varias(
            "SELECT u.id_usuario, p.id_persona, p.nombres, p.apellidos, r.nombre_rol "
            "FROM usuario u "
            "INNER JOIN persona p ON p.id_persona = u.id_persona "
            "INNER JOIN rol r ON r.id_rol = u.id_rol "
            "WHERE r.nombre_rol IN (%s, %s) "
            "ORDER BY p.nombres, p.apellidos",
            ROLES_QUE_ATIENDEN
        )
        responsables = []
        for fila in filas:
            responsables.append({
                "id_usuario": fila[0],
                "id_persona": fila[1],
                "nombre": nombre_completo(fila[2], fila[3]),
                "rol": fila[4]
            })
        return responsables

    def buscar_personas(self, texto_busqueda, limite):
        """
        Busca a quién se le puede hacer la reserva: clientes activos y usuarios
        del sistema (un barbero también puede reservar sin ser cliente).
        Busca igual que la lista de clientes: por el inicio del nombre o de
        alguna de sus palabras, o por números del teléfono (3 o más).
        """
        texto_busqueda = texto_busqueda.strip()
        consulta = (
            "SELECT p.id_persona, p.nombres, p.apellidos, p.telefono, u.id_usuario "
            "FROM persona p "
            "LEFT JOIN cliente c ON c.id_persona = p.id_persona "
            "LEFT JOIN usuario u ON u.id_persona = p.id_persona "
            "WHERE (c.estado = 'Activo' OR u.id_usuario IS NOT NULL) "
        )
        filtro, parametros = self.__filtro_por_persona(texto_busqueda)
        consulta = consulta + filtro

        consulta = consulta + "ORDER BY p.nombres, p.apellidos LIMIT %s"
        parametros.append(limite)

        filas = self.__consultar_varias(consulta, tuple(parametros))
        personas = []
        for fila in filas:
            personas.append(self.__armar_persona(fila))
        return personas

    def obtener_persona(self, id_persona):
        """
        Devuelve a la persona si puede reservar (cliente activo o usuario), o None.
        """
        fila = self.__consultar_una(
            "SELECT p.id_persona, p.nombres, p.apellidos, p.telefono, u.id_usuario "
            "FROM persona p "
            "LEFT JOIN cliente c ON c.id_persona = p.id_persona "
            "LEFT JOIN usuario u ON u.id_persona = p.id_persona "
            "WHERE p.id_persona = %s AND (c.estado = 'Activo' OR u.id_usuario IS NOT NULL)",
            (id_persona,)
        )
        if fila is None:
            return None
        return self.__armar_persona(fila)

    # ------------------------------------------------------------------
    # Horario y agenda
    # ------------------------------------------------------------------
    def obtener_horario(self, id_usuario, dia_semana):
        """
        Devuelve las franjas de trabajo del barbero ese día de la semana
        (1 = lunes ... 7 = domingo), ordenadas por hora.
        """
        filas = self.__consultar_varias(
            "SELECT hora_inicio, hora_fin FROM horario_laboral "
            "WHERE id_usuario = %s AND dia_semana = %s ORDER BY hora_inicio",
            (id_usuario, dia_semana)
        )
        franjas = []
        for fila in filas:
            franjas.append({"inicio": self.__a_hora(fila[0]), "fin": self.__a_hora(fila[1])})
        return franjas

    def listar_reservas_del_dia(self, id_usuario, fecha, excluir_id_reserva=None):
        """
        Devuelve los turnos del barbero en esa fecha que ocupan su agenda
        (todos menos los cancelados y los que no asistieron), ordenados por hora.
        excluir_id_reserva sirve al reprogramar: la cita que se está moviendo
        no debe contar como ocupada (su horario actual también se puede elegir).
        """
        consulta = (
            "SELECT r.id_reserva, r.hora_inicio, r.hora_fin, p.nombres, p.apellidos, "
            "s.nombre, r.estado "
            "FROM reserva r "
            "INNER JOIN persona p ON p.id_persona = r.id_persona "
            "INNER JOIN servicio s ON s.id_servicio = r.id_servicio "
            "WHERE r.id_usuario_responsable = %s AND r.fecha = %s "
            "AND r." + CONDICION_OCUPA + " "
        )
        parametros = [id_usuario, fecha]
        if excluir_id_reserva is not None:
            consulta = consulta + "AND r.id_reserva <> %s "
            parametros.append(excluir_id_reserva)
        consulta = consulta + "ORDER BY r.hora_inicio"
        filas = self.__consultar_varias(consulta, tuple(parametros))
        reservas = []
        for fila in filas:
            reservas.append({
                "id_reserva": fila[0],
                "codigo": self.generar_codigo(fila[0]),
                "hora_inicio": self.__a_hora(fila[1]),
                "hora_fin": self.__a_hora(fila[2]),
                "cliente": nombre_completo(fila[3], fila[4]),
                "servicio": fila[5],
                "estado": fila[6]
            })
        return reservas

    # ------------------------------------------------------------------
    # Guardar, consultar y confirmar
    # ------------------------------------------------------------------
    def guardar_reserva(self, id_persona, id_responsable, id_servicio, fecha,
                        hora_inicio, hora_fin, id_usuario_creador):
        """
        Guarda la reserva en estado Pendiente, revisando OTRA VEZ los cruces
        justo antes de guardar. Mientras revisa, deja "apartado" al barbero
        (SELECT ... FOR UPDATE): si otro usuario intenta reservar con el mismo
        barbero en ese momento, espera a que esta reserva termine. Así dos
        personas no pueden tomar el mismo horario a la vez.
        Devuelve un diccionario con el id, el código y la fecha de creación.
        """
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()

            cursor.execute(
                "SELECT r.nombre_rol FROM usuario u "
                "INNER JOIN rol r ON r.id_rol = u.id_rol "
                "WHERE u.id_usuario = %s FOR UPDATE",
                (id_responsable,)
            )
            fila = cursor.fetchone()
            if fila is None or fila[0] not in ROLES_QUE_ATIENDEN:
                conexion.rollback()
                cursor.close()
                raise ResponsableNoValidoError()

            cursor.execute(
                "SELECT id_persona FROM persona WHERE id_persona = %s FOR UPDATE",
                (id_persona,)
            )
            cursor.fetchone()

            cursor.execute(
                "SELECT COUNT(*) FROM reserva "
                "WHERE id_usuario_responsable = %s AND fecha = %s AND " + CONDICION_OCUPA + " "
                "AND hora_inicio < %s AND %s < hora_fin",
                (id_responsable, fecha, hora_fin, hora_inicio)
            )
            if cursor.fetchone()[0] > 0:
                conexion.rollback()
                cursor.close()
                raise HorarioOcupadoError()

            cursor.execute(
                "SELECT COUNT(*) FROM reserva "
                "WHERE id_persona = %s AND fecha = %s AND " + CONDICION_OCUPA + " "
                "AND hora_inicio < %s AND %s < hora_fin",
                (id_persona, fecha, hora_fin, hora_inicio)
            )
            if cursor.fetchone()[0] > 0:
                conexion.rollback()
                cursor.close()
                raise PersonaOcupadaError()

            cursor.execute(
                "INSERT INTO reserva (id_persona, id_usuario_responsable, id_servicio, fecha, "
                "hora_inicio, hora_fin, id_usuario_creador) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (id_persona, id_responsable, id_servicio, fecha,
                 hora_inicio, hora_fin, id_usuario_creador)
            )
            id_reserva = cursor.lastrowid

            cursor.execute(
                "SELECT fecha_creacion FROM reserva WHERE id_reserva = %s", (id_reserva,)
            )
            fecha_creacion = cursor.fetchone()[0]

            conexion.commit()
            cursor.close()
        except mysql.connector.Error:
            self.__deshacer(conexion)
            raise ConnectionError("No se pudo guardar la reserva")
        finally:
            self.__cerrar(conexion)

        return {
            "id_reserva": id_reserva,
            "codigo": self.generar_codigo(id_reserva),
            "fecha_creacion": fecha_creacion
        }

    def obtener_reserva(self, id_reserva):
        """
        Devuelve toda la información de una reserva, o None si no existe.
        """
        fila = self.__consultar_una(
            "SELECT r.id_reserva, p.nombres, p.apellidos, p.telefono, s.nombre, "
            "pr.nombres, pr.apellidos, r.fecha, r.hora_inicio, r.hora_fin, r.estado, "
            "r.fecha_creacion, pc.nombres, pc.apellidos, r.id_usuario_responsable "
            "FROM reserva r "
            "INNER JOIN persona p ON p.id_persona = r.id_persona "
            "INNER JOIN servicio s ON s.id_servicio = r.id_servicio "
            "INNER JOIN usuario ur ON ur.id_usuario = r.id_usuario_responsable "
            "INNER JOIN persona pr ON pr.id_persona = ur.id_persona "
            "INNER JOIN usuario uc ON uc.id_usuario = r.id_usuario_creador "
            "INNER JOIN persona pc ON pc.id_persona = uc.id_persona "
            "WHERE r.id_reserva = %s",
            (id_reserva,)
        )
        if fila is None:
            return None
        return {
            "id_reserva": fila[0],
            "codigo": self.generar_codigo(fila[0]),
            "cliente": nombre_completo(fila[1], fila[2]),
            "telefono": fila[3],
            "servicio": fila[4],
            "responsable": nombre_completo(fila[5], fila[6]),
            "fecha": fila[7],
            "hora_inicio": self.__a_hora(fila[8]),
            "hora_fin": self.__a_hora(fila[9]),
            "estado": fila[10],
            "fecha_creacion": fila[11],
            "creada_por": nombre_completo(fila[12], fila[13]),
            "id_responsable": fila[14]
        }

    def listar_turnos_del_dia(self, fecha, id_responsable):
        """
        Turnos de una fecha para la agenda del inicio, ordenados por hora.
        Si id_responsable es None, trae los de todos los barberos y peluqueros
        (para el administrador). No incluye los cancelados.
        """
        consulta = (
            "SELECT r.id_reserva, r.hora_inicio, r.hora_fin, p.nombres, p.apellidos, "
            "s.nombre, r.estado, pr.nombres, pr.apellidos, r.id_usuario_responsable "
            "FROM reserva r "
            "INNER JOIN persona p ON p.id_persona = r.id_persona "
            "INNER JOIN servicio s ON s.id_servicio = r.id_servicio "
            "INNER JOIN usuario ur ON ur.id_usuario = r.id_usuario_responsable "
            "INNER JOIN persona pr ON pr.id_persona = ur.id_persona "
            "WHERE r.fecha = %s AND r.estado <> 'Cancelada' "
        )
        parametros = [fecha]
        if id_responsable is not None:
            consulta = consulta + "AND r.id_usuario_responsable = %s "
            parametros.append(id_responsable)
        consulta = consulta + "ORDER BY r.hora_inicio, pr.nombres"

        turnos = []
        for fila in self.__consultar_varias(consulta, tuple(parametros)):
            turnos.append({
                "id_reserva": fila[0],
                "hora_inicio": self.__a_hora(fila[1]),
                "hora_fin": self.__a_hora(fila[2]),
                "cliente": nombre_completo(fila[3], fila[4]),
                "servicio": fila[5],
                "estado": fila[6],
                "responsable": nombre_completo(fila[7], fila[8]),
                "id_responsable": fila[9]
            })
        return turnos

    def confirmar_reserva(self, id_reserva, fecha_de_hoy, id_responsable):
        """
        Pasa la reserva de Pendiente a Confirmada. Solo se puede el mismo día
        de la reserva. Si id_responsable no es None, además debe ser de ese
        barbero (un barbero solo confirma sus propios turnos).
        Devuelve True si cambió; False si no se cumplió alguna condición.
        """
        consulta = (
            "UPDATE reserva SET estado = 'Confirmada' "
            "WHERE id_reserva = %s AND estado = 'Pendiente' AND fecha = %s"
        )
        parametros = [id_reserva, fecha_de_hoy]
        if id_responsable is not None:
            consulta = consulta + " AND id_usuario_responsable = %s"
            parametros.append(id_responsable)
        return self.__ejecutar(consulta, tuple(parametros)) > 0

    # ------------------------------------------------------------------
    # Cancelar y reprogramar citas
    # ------------------------------------------------------------------
    def listar_citas_activas(self, texto_busqueda, fecha_desde, fecha_hasta, id_responsable, limite):
        """
        Devuelve las citas Pendientes o Confirmadas entre dos fechas (incluidas),
        ordenadas por fecha y hora. Se pueden filtrar por el nombre o el
        teléfono de la persona (igual que en Crear reserva) y por barbero:
        si id_responsable es None, trae las de todos (administrador).
        """
        consulta = (
            "SELECT r.id_reserva, r.fecha, r.hora_inicio, r.hora_fin, r.estado, "
            "p.nombres, p.apellidos, p.telefono, s.nombre, "
            "pr.nombres, pr.apellidos, r.id_usuario_responsable "
            "FROM reserva r "
            "INNER JOIN persona p ON p.id_persona = r.id_persona "
            "INNER JOIN servicio s ON s.id_servicio = r.id_servicio "
            "INNER JOIN usuario ur ON ur.id_usuario = r.id_usuario_responsable "
            "INNER JOIN persona pr ON pr.id_persona = ur.id_persona "
            "WHERE r.estado IN " + ESTADOS_ACTIVOS_SQL + " "
            "AND r.fecha BETWEEN %s AND %s "
        )
        parametros = [fecha_desde, fecha_hasta]
        if id_responsable is not None:
            consulta = consulta + "AND r.id_usuario_responsable = %s "
            parametros.append(id_responsable)
        filtro, parametros_filtro = self.__filtro_por_persona(texto_busqueda.strip())
        consulta = consulta + filtro
        parametros.extend(parametros_filtro)
        consulta = consulta + "ORDER BY r.fecha, r.hora_inicio, pr.nombres LIMIT %s"
        parametros.append(limite)

        filas = self.__consultar_varias(consulta, tuple(parametros))
        citas = []
        for fila in filas:
            citas.append({
                "id_reserva": fila[0],
                "codigo": self.generar_codigo(fila[0]),
                "fecha": fila[1],
                "hora_inicio": self.__a_hora(fila[2]),
                "hora_fin": self.__a_hora(fila[3]),
                "estado": fila[4],
                "cliente": nombre_completo(fila[5], fila[6]),
                "telefono": fila[7],
                "servicio": fila[8],
                "responsable": nombre_completo(fila[9], fila[10]),
                "id_responsable": fila[11]
            })
        return citas

    def cancelar_citas(self, ids_reserva, motivo, id_usuario_cancela, id_responsable):
        """
        Cancela de una vez varias citas, guardando el motivo, la fecha y quién
        canceló. Solo cancela las que siguen Pendientes o Confirmadas y, si
        id_responsable no es None, solo las de ese barbero. Al quedar
        Canceladas, sus horarios vuelven a estar libres.
        Devuelve cuántas se cancelaron.
        """
        if len(ids_reserva) == 0:
            return 0
        marcas = ", ".join(["%s"] * len(ids_reserva))
        consulta = (
            "UPDATE reserva SET estado = 'Cancelada', motivo_cancelacion = %s, "
            "fecha_cancelacion = NOW(), id_usuario_cancela = %s "
            "WHERE id_reserva IN (" + marcas + ") "
            "AND estado IN " + ESTADOS_ACTIVOS_SQL
        )
        parametros = [motivo, id_usuario_cancela]
        parametros.extend(ids_reserva)
        if id_responsable is not None:
            consulta = consulta + " AND id_usuario_responsable = %s"
            parametros.append(id_responsable)
        return self.__ejecutar(consulta, tuple(parametros))

    def reprogramar_cita(self, id_reserva, fecha, hora_inicio, hora_fin, id_responsable):
        """
        Mueve la cita a otra fecha u hora, con el mismo barbero. Igual que al
        crear, revisa los cruces justo antes de guardar y deja "apartado" al
        barbero mientras tanto (SELECT ... FOR UPDATE). La cita vuelve a quedar
        Pendiente: la confirmación anterior era para el día y hora viejos.
        Si id_responsable no es None, la cita debe ser de ese barbero.
        """
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()

            cursor.execute(
                "SELECT id_usuario_responsable, id_persona, estado FROM reserva "
                "WHERE id_reserva = %s FOR UPDATE",
                (id_reserva,)
            )
            fila = cursor.fetchone()
            if (fila is None or fila[2] not in ESTADOS_ACTIVOS
                    or (id_responsable is not None and fila[0] != id_responsable)):
                conexion.rollback()
                cursor.close()
                raise CitaNoModificableError()
            id_responsable_cita = fila[0]
            id_persona = fila[1]

            cursor.execute(
                "SELECT id_usuario FROM usuario WHERE id_usuario = %s FOR UPDATE",
                (id_responsable_cita,)
            )
            cursor.fetchone()

            cursor.execute(
                "SELECT COUNT(*) FROM reserva "
                "WHERE id_usuario_responsable = %s AND fecha = %s AND " + CONDICION_OCUPA + " "
                "AND id_reserva <> %s AND hora_inicio < %s AND %s < hora_fin",
                (id_responsable_cita, fecha, id_reserva, hora_fin, hora_inicio)
            )
            if cursor.fetchone()[0] > 0:
                conexion.rollback()
                cursor.close()
                raise HorarioOcupadoError()

            cursor.execute(
                "SELECT COUNT(*) FROM reserva "
                "WHERE id_persona = %s AND fecha = %s AND " + CONDICION_OCUPA + " "
                "AND id_reserva <> %s AND hora_inicio < %s AND %s < hora_fin",
                (id_persona, fecha, id_reserva, hora_fin, hora_inicio)
            )
            if cursor.fetchone()[0] > 0:
                conexion.rollback()
                cursor.close()
                raise PersonaOcupadaError()

            cursor.execute(
                "UPDATE reserva SET fecha = %s, hora_inicio = %s, hora_fin = %s, "
                "estado = 'Pendiente' WHERE id_reserva = %s",
                (fecha, hora_inicio, hora_fin, id_reserva)
            )
            conexion.commit()
            cursor.close()
        except mysql.connector.Error:
            self.__deshacer(conexion)
            raise ConnectionError("No se pudo reprogramar la cita")
        finally:
            self.__cerrar(conexion)

    # ------------------------------------------------------------------
    # Cambios de estado automáticos (según la hora)
    # ------------------------------------------------------------------
    def avanzar_confirmadas(self, ahora):
        """
        Mueve las reservas confirmadas según la hora:
        - las que ya terminaron pasan a Finalizada;
        - las que ya empezaron y no han terminado pasan a En proceso.
        Primero se finalizan, para que una reserva de un día que ya pasó
        no quede "En proceso". Devuelve cuántas cambiaron de cada tipo.
        """
        finalizadas = self.__ejecutar(
            "UPDATE reserva SET estado = 'Finalizada' "
            "WHERE estado IN ('Confirmada', 'En proceso') AND fecha <= %s "
            "AND TIMESTAMP(fecha, hora_fin) <= %s",
            (ahora.date(), ahora)
        )
        en_proceso = self.__ejecutar(
            "UPDATE reserva SET estado = 'En proceso' "
            "WHERE estado = 'Confirmada' AND fecha = %s "
            "AND hora_inicio <= %s AND hora_fin > %s",
            (ahora.date(), ahora.time(), ahora.time())
        )
        return {"finalizadas": finalizadas, "en_proceso": en_proceso}

    def listar_pendientes_iniciadas(self, ahora):
        """
        Reservas que siguen Pendiente aunque ya llegó (o pasó) su hora de
        inicio: son las que podrían pasar a "No asistió".
        """
        filas = self.__consultar_varias(
            "SELECT id_reserva, id_usuario_responsable, fecha, hora_inicio, hora_fin "
            "FROM reserva "
            "WHERE estado = 'Pendiente' AND fecha <= %s "
            "AND TIMESTAMP(fecha, hora_inicio) <= %s",
            (ahora.date(), ahora)
        )
        pendientes = []
        for fila in filas:
            pendientes.append({
                "id_reserva": fila[0],
                "id_responsable": fila[1],
                "fecha": fila[2],
                "hora_inicio": self.__a_hora(fila[3]),
                "hora_fin": self.__a_hora(fila[4])
            })
        return pendientes

    def marcar_no_asistio(self, id_reserva):
        """
        Pasa una reserva Pendiente a "No asistió" (libera su horario).
        Devuelve True si cambió.
        """
        return self.__ejecutar(
            "UPDATE reserva SET estado = 'No asistió' "
            "WHERE id_reserva = %s AND estado = 'Pendiente'",
            (id_reserva,)
        ) > 0

    # ------------------------------------------------------------------
    # Apoyo interno
    # ------------------------------------------------------------------
    def __filtro_por_persona(self, texto_busqueda):
        """
        Arma el pedazo de consulta que filtra por la persona (alias p):
        por números del teléfono (3 o más) o por el inicio del nombre o de
        alguna de sus palabras. Devuelve el texto SQL y sus parámetros.
        """
        digitos = solo_digitos(texto_busqueda)
        if digitos is not None and len(digitos) >= MINIMO_DIGITOS_BUSQUEDA_TELEFONO:
            return "AND p.telefono LIKE %s ", ["%" + digitos + "%"]
        if texto_busqueda != "":
            texto_seguro = escapar_like(texto_busqueda)
            return (
                "AND (CONCAT_WS(' ', p.nombres, p.apellidos) LIKE %s "
                "OR CONCAT_WS(' ', p.nombres, p.apellidos) LIKE %s) ",
                [texto_seguro + "%", "% " + texto_seguro + "%"]
            )
        return "", []

    def __armar_persona(self, fila):
        if fila[4] is not None:
            tipo = "Usuario"
        else:
            tipo = "Cliente"
        return {
            "id_persona": fila[0],
            "nombre": nombre_completo(fila[1], fila[2]),
            "telefono": fila[3],
            "tipo": tipo
        }

    def __a_hora(self, valor):
        """
        MySQL entrega las columnas TIME como un tiempo transcurrido
        (timedelta). Se convierte a una hora normal (time).
        """
        if isinstance(valor, timedelta):
            return (datetime.min + valor).time()
        return valor

    def __conectar(self):
        return mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="",
            database="barberia",
            use_pure=True,
            sql_mode="STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION"
        )

    def __consultar_una(self, consulta, parametros):
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()
            cursor.execute(consulta, parametros)
            fila = cursor.fetchone()
            cursor.close()
        except mysql.connector.Error:
            raise ConnectionError("No se pudo acceder a la base de datos")
        finally:
            self.__cerrar(conexion)
        return fila

    def __consultar_varias(self, consulta, parametros):
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()
            cursor.execute(consulta, parametros)
            filas = cursor.fetchall()
            cursor.close()
        except mysql.connector.Error:
            raise ConnectionError("No se pudo acceder a la base de datos")
        finally:
            self.__cerrar(conexion)
        return filas

    def __ejecutar(self, consulta, parametros):
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()
            cursor.execute(consulta, parametros)
            filas_afectadas = cursor.rowcount
            conexion.commit()
            cursor.close()
        except mysql.connector.Error:
            self.__deshacer(conexion)
            raise ConnectionError("No se pudo acceder a la base de datos")
        finally:
            self.__cerrar(conexion)
        return filas_afectadas

    def __deshacer(self, conexion):
        if conexion is not None and conexion.is_connected():
            conexion.rollback()

    def __cerrar(self, conexion):
        if conexion is not None and conexion.is_connected():
            conexion.close()
