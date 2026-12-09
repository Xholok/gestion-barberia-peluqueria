"""
Objetos de mentira ("dobles") para las pruebas unitarias.
Reemplazan la ventana, la base de datos y la sesión, así cada prueba revisa
una sola clase sin abrir ventanas ni tocar MySQL. Cada doble anota lo que
le pidieron hacer para que la prueba pueda revisarlo después.
"""
from datetime import datetime, time


class SesionFalsa:
    def __init__(self, id_usuario=7, nombre="Juan Pérez", rol="barbero"):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.rol = rol
        self.guardado = None

    def hay_sesion_iniciada(self):
        return self.id_usuario is not None

    def obtener_id(self):
        return self.id_usuario

    def obtener_nombre(self):
        return self.nombre

    def obtener_rol(self):
        return self.rol

    def guardar(self, id, nombre, rol):
        self.guardado = (id, nombre, rol)


class VistaFalsa:
    """Sirve para todas las pantallas: login, panel, gestión, registro, consulta y modificar."""

    def __init__(self, respuesta_confirmar=True, respuesta_eliminacion=None):
        self.respuesta_confirmar = respuesta_confirmar
        self.respuesta_eliminacion = respuesta_eliminacion
        self.errores = None
        self.error_general = None
        self.exito = None
        self.avisos = []
        self.acciones = []
        self.paises = None
        self.pais_elegido = None
        self.cliente_mostrado = None
        self.clientes_mostrados = None
        self.estado = None
        self.detalle = None
        self.pregunta_eliminacion = None
        self.turnos = None
        self.mensaje_turnos = None
        self.resumen_turnos = None

    # Login
    def mostrar_error(self, mensaje):
        self.error_general = mensaje

    def abrir_pantalla_principal(self):
        self.acciones.append("abrir_pantalla_principal")

    # Formularios de registro y modificar
    def cargar_paises(self, paises, codigo_elegido):
        self.paises = paises
        self.pais_elegido = codigo_elegido

    def mostrar_errores(self, errores):
        self.errores = errores

    def mostrar_error_general(self, mensaje):
        self.error_general = mensaje

    def mostrar_exito(self, mensaje):
        self.exito = mensaje

    def limpiar_formulario(self):
        self.acciones.append("limpiar_formulario")

    def confirmar_descartar(self):
        self.acciones.append("confirmar_descartar")
        return self.respuesta_confirmar

    def volver_a_gestion(self):
        self.acciones.append("volver_a_gestion")

    def mostrar_cliente(self, datos):
        self.cliente_mostrado = datos

    def volver_a_lista(self):
        self.acciones.append("volver_a_lista")

    # Gestión de clientes y panel
    def mostrar_aviso(self, mensaje):
        self.avisos.append(mensaje)

    def abrir_formulario_registro(self):
        self.acciones.append("abrir_formulario_registro")

    def solicitar_inicio_sesion(self):
        self.acciones.append("solicitar_inicio_sesion")

    def volver_al_panel(self):
        self.acciones.append("volver_al_panel")

    def mostrar_usuario(self, nombre, rol):
        self.acciones.append(("mostrar_usuario", nombre, rol))

    def mostrar_fecha(self, texto):
        self.acciones.append(("mostrar_fecha", texto))

    def abrir_gestion_clientes(self):
        self.acciones.append("abrir_gestion_clientes")

    def abrir_gestion_reservas(self):
        self.acciones.append("abrir_gestion_reservas")

    def abrir_cancelar_reprogramar(self):
        self.acciones.append("abrir_cancelar_reprogramar")

    def abrir_crear_reserva(self):
        self.acciones.append("abrir_crear_reserva")

    def mostrar_turnos(self, turnos, mensaje_vacio):
        self.turnos = turnos
        self.mensaje_turnos = mensaje_vacio

    def mostrar_resumen_turnos(self, texto):
        self.resumen_turnos = texto

    def avisar_cliente_registrado(self, id_persona):
        self.acciones.append(("avisar_cliente_registrado", id_persona))

    def abrir_consulta(self):
        self.acciones.append("abrir_consulta")

    # Lista de clientes
    def mostrar_clientes(self, clientes):
        self.clientes_mostrados = clientes

    def mostrar_estado(self, mensaje):
        self.estado = mensaje

    def mostrar_detalle(self, cliente):
        self.detalle = cliente

    def limpiar_detalle(self):
        self.detalle = None
        self.acciones.append("limpiar_detalle")

    def abrir_modificar(self, id_cliente):
        self.acciones.append(("abrir_modificar", id_cliente))

    def preguntar_eliminacion(self, nombre, puede_definitivo):
        self.pregunta_eliminacion = (nombre, puede_definitivo)
        return self.respuesta_eliminacion

    def confirmar_eliminacion_definitiva(self, nombre):
        self.acciones.append("confirmar_eliminacion_definitiva")
        return self.respuesta_confirmar


class VistaReservaFalsa:
    """Imita la pantalla de crear reserva y guarda lo último que le mostraron."""

    def __init__(self, respuesta_confirmar=True):
        self.respuesta_confirmar = respuesta_confirmar
        self.acciones = []
        self.avisos = []
        self.errores = None
        self.error_general = None
        self.exito = None
        self.fecha_minima = None
        self.responsables = None
        self.responsable_fijo = None
        self.servicios = None
        self.personas = None
        self.mensaje_personas = None
        self.persona_elegida = None
        self.duracion = None
        self.horarios = None
        self.mensaje_horarios = None
        self.turno = None
        self.agenda = None
        self.reserva_creada = None

    def establecer_fecha_minima(self, fecha):
        self.fecha_minima = fecha

    def cargar_responsables(self, opciones):
        self.responsables = opciones

    def fijar_responsable(self, id_responsable, texto):
        self.responsable_fijo = (id_responsable, texto)

    def cargar_servicios(self, opciones):
        self.servicios = opciones

    def mostrar_personas(self, personas, mensaje):
        self.personas = personas
        self.mensaje_personas = mensaje

    def mostrar_persona_elegida(self, id_persona, texto):
        self.persona_elegida = (id_persona, texto)

    def mostrar_duracion(self, texto):
        self.duracion = texto

    def mostrar_horarios(self, opciones, mensaje):
        self.horarios = opciones
        self.mensaje_horarios = mensaje

    def mostrar_turno(self, texto):
        self.turno = texto

    def mostrar_agenda(self, titulo, filas, mensaje_vacio):
        self.agenda = (titulo, filas, mensaje_vacio)

    def mostrar_errores(self, errores):
        self.errores = errores

    def mostrar_error_general(self, mensaje):
        self.error_general = mensaje

    def mostrar_exito(self, mensaje):
        self.exito = mensaje

    def mostrar_aviso(self, mensaje):
        self.avisos.append(mensaje)

    def mostrar_reserva_creada(self, reserva):
        self.reserva_creada = reserva

    def limpiar_despues_de_crear(self):
        self.acciones.append("limpiar_despues_de_crear")

    def confirmar_descartar(self):
        self.acciones.append("confirmar_descartar")
        return self.respuesta_confirmar

    def abrir_registro_cliente(self):
        self.acciones.append("abrir_registro_cliente")

    def volver_a_gestion(self):
        self.acciones.append("volver_a_gestion")


class VistaCancelarReprogramarFalsa:
    """Imita la pantalla Cancelar o reprogramar citas y anota lo que se le pide."""

    def __init__(self, motivo=None):
        self.motivo = motivo
        self.rango = None
        self.responsables = None
        self.filtro_oculto = False
        self.citas = None
        self.con_columna_responsable = None
        self.estado = ""
        self.avisos = []
        self.motivo_pedido_para = None
        self.reprogramar_abierta = None
        self.volvio = False

    def fijar_rango(self, desde, hasta):
        self.rango = (desde, hasta)

    def cargar_responsables(self, opciones):
        self.responsables = opciones

    def ocultar_filtro_responsable(self):
        self.filtro_oculto = True

    def mostrar_citas(self, citas, mostrar_responsable):
        self.citas = citas
        self.con_columna_responsable = mostrar_responsable

    def mostrar_estado(self, mensaje):
        self.estado = mensaje

    def mostrar_aviso(self, mensaje):
        self.avisos.append(mensaje)

    def pedir_motivo_cancelacion(self, cantidad):
        self.motivo_pedido_para = cantidad
        return self.motivo

    def abrir_reprogramar(self, id_reserva):
        self.reprogramar_abierta = id_reserva

    def volver_a_gestion(self):
        self.volvio = True


class VistaReprogramarFalsa:
    """Imita la pantalla Reprogramar cita y anota lo que se le pide."""

    def __init__(self, respuesta_confirmar=True):
        self.respuesta_confirmar = respuesta_confirmar
        self.cita = None
        self.fecha_minima = None
        self.fecha = None
        self.horarios = []
        self.mensaje_horarios = ""
        self.turno = ""
        self.errores = {}
        self.error_general = None
        self.exito = None
        self.volvio = False
        self.pregunto_descartar = False

    def mostrar_cita(self, cita):
        self.cita = cita

    def establecer_fecha_minima(self, fecha):
        self.fecha_minima = fecha

    def fijar_fecha(self, fecha):
        self.fecha = fecha

    def mostrar_horarios(self, opciones, mensaje):
        self.horarios = opciones
        self.mensaje_horarios = mensaje

    def mostrar_turno(self, texto):
        self.turno = texto

    def mostrar_errores(self, errores):
        self.errores = errores

    def mostrar_error_general(self, mensaje):
        self.error_general = mensaje

    def mostrar_exito(self, mensaje):
        self.exito = mensaje

    def confirmar_descartar(self):
        self.pregunto_descartar = True
        return self.respuesta_confirmar

    def volver_a_lista(self):
        self.volvio = True


def crear_cliente_completo(id_cliente=1, nombre="Pedro Ramírez", telefono="+573157778899",
                           estado="Activo", observaciones="Corte bajo", id_persona=None):
    """Arma un cliente como lo devuelve ClienteModelo.obtener_cliente."""
    if id_persona is None:
        id_persona = id_cliente + 100
    return {
        "id_cliente": id_cliente,
        "id_persona": id_persona,
        "codigo": "CL-" + str(id_cliente).zfill(4),
        "nombre": nombre,
        "telefono": telefono,
        "usa_whatsapp": True,
        "observaciones": observaciones,
        "autoriza_datos": True,
        "estado": estado,
        "fecha_registro": datetime(2026, 11, 4, 10, 30),
        "registrado_por": "Juan Pérez"
    }


class ClienteModeloFalso:
    """
    Simula la base de datos de clientes.
    telefonos: diccionario teléfono -> {"id_persona", "nombre", "es_cliente", "es_usuario"}
    clientes: diccionario id_cliente -> cliente completo (ver crear_cliente_completo)
    lista: lo que devuelve listar_clientes
    error_al_buscar / error_al_guardar / error_al_eliminar: excepción lanzada a propósito.
    """

    def __init__(self, telefonos=None, error_al_buscar=None, error_al_guardar=None,
                 lista=None, clientes=None, error_al_eliminar=None):
        self.telefonos = telefonos if telefonos is not None else {}
        self.lista = lista if lista is not None else []
        self.clientes = clientes if clientes is not None else {}
        self.error_al_buscar = error_al_buscar
        self.error_al_guardar = error_al_guardar
        self.error_al_eliminar = error_al_eliminar
        self.busquedas = []
        self.guardados = []
        self.actualizados = []
        self.cambios_estado = []
        self.eliminados = []

    def buscar_por_telefono(self, telefono):
        if self.error_al_buscar is not None:
            raise self.error_al_buscar
        return self.telefonos.get(telefono)

    def listar_clientes(self, texto_busqueda, limite, incluir_inactivos=False):
        if self.error_al_buscar is not None:
            raise self.error_al_buscar
        self.busquedas.append((texto_busqueda, limite, incluir_inactivos))
        copia = []
        for cliente in self.lista[:limite]:
            copia.append(dict(cliente))
        return copia

    def obtener_cliente(self, id_cliente):
        if self.error_al_buscar is not None:
            raise self.error_al_buscar
        cliente = self.clientes.get(id_cliente)
        if cliente is None:
            return None
        return dict(cliente)

    def guardar_cliente(self, nombre, telefono, usa_whatsapp, observaciones,
                        autoriza_datos, id_usuario_registro):
        if self.error_al_guardar is not None:
            raise self.error_al_guardar
        self.guardados.append({
            "nombre": nombre, "telefono": telefono, "usa_whatsapp": usa_whatsapp,
            "observaciones": observaciones, "autoriza_datos": autoriza_datos,
            "id_usuario_registro": id_usuario_registro
        })
        return {
            "id_persona": 500 + len(self.guardados),
            "codigo": "CL-" + str(len(self.guardados)).zfill(4),
            "fecha_registro": datetime(2026, 11, 4, 10, 30),
            "nombre": nombre
        }

    def actualizar_cliente(self, id_cliente, nombre, telefono, usa_whatsapp, observaciones):
        if self.error_al_guardar is not None:
            raise self.error_al_guardar
        if id_cliente not in self.clientes:
            return False
        self.actualizados.append({
            "id_cliente": id_cliente, "nombre": nombre, "telefono": telefono,
            "usa_whatsapp": usa_whatsapp, "observaciones": observaciones
        })
        return True

    def cambiar_estado(self, id_cliente, estado):
        if self.error_al_guardar is not None:
            raise self.error_al_guardar
        if id_cliente not in self.clientes:
            return False
        self.cambios_estado.append((id_cliente, estado))
        self.clientes[id_cliente]["estado"] = estado
        return True

    def eliminar_definitivamente(self, id_cliente):
        if self.error_al_eliminar is not None:
            raise self.error_al_eliminar
        if id_cliente not in self.clientes:
            return False
        self.eliminados.append(id_cliente)
        del self.clientes[id_cliente]
        return True


class ReservaModeloFalso:
    """
    Simula la base de datos de reservas con dos barberos, un administrador
    y tres servicios. Las reservas guardadas se agregan a la agenda.
    horario: franjas que devuelve obtener_horario cualquier día (9:00-12:00 y
    14:00-21:00). dias_libres: días (1 = lunes ... 7 = domingo) sin horario.
    """

    def __init__(self, error=None, error_al_guardar=None):
        self.error = error
        self.error_al_guardar = error_al_guardar
        self.responsables = [
            {"id_usuario": 2, "id_persona": 2, "nombre": "Ivan David Romero", "rol": "barbero"},
            {"id_usuario": 3, "id_persona": 3, "nombre": "Juan Esteban Montoya", "rol": "peluquero"}
        ]
        self.servicios = [
            {"id_servicio": 1, "nombre": "Corte de cabello", "duracion_minutos": 60},
            {"id_servicio": 2, "nombre": "Arreglo de barba", "duracion_minutos": 30},
            {"id_servicio": 3, "nombre": "Corte y barba", "duracion_minutos": 90},
            {"id_servicio": 4, "nombre": "Tinte", "duracion_minutos": 90}
        ]
        self.personas = [
            {"id_persona": 10, "nombre": "Ana Lucía Méndez", "telefono": "+584121234567", "tipo": "Cliente"},
            {"id_persona": 2, "nombre": "Ivan David Romero", "telefono": "+573103356105", "tipo": "Usuario"}
        ]
        self.horario = [
            {"inicio": time(9, 0), "fin": time(12, 0)},
            {"inicio": time(14, 0), "fin": time(21, 0)}
        ]
        self.dias_libres = []
        self.reservas = []
        self.busquedas = []
        self.confirmadas = []
        self.consultas_citas = []
        self.reprogramadas = []

    def __revisar_error(self):
        if self.error is not None:
            raise self.error

    def listar_responsables(self):
        self.__revisar_error()
        return self.responsables

    def listar_servicios_habilitados(self):
        self.__revisar_error()
        return self.servicios

    def buscar_personas(self, texto, limite):
        self.__revisar_error()
        self.busquedas.append((texto, limite))
        encontradas = []
        for persona in self.personas:
            if persona["nombre"].lower().startswith(texto.lower()):
                encontradas.append(persona)
        return encontradas

    def obtener_persona(self, id_persona):
        self.__revisar_error()
        for persona in self.personas:
            if persona["id_persona"] == id_persona:
                return persona
        return None

    def obtener_horario(self, id_usuario, dia_semana):
        self.__revisar_error()
        if dia_semana in self.dias_libres:
            return []
        return self.horario

    def listar_reservas_del_dia(self, id_usuario, fecha, excluir_id_reserva=None):
        self.__revisar_error()
        del_dia = []
        for reserva in self.reservas:
            ocupa = reserva["estado"] not in ("Cancelada", "No asistió")
            if reserva["id_reserva"] == excluir_id_reserva:
                ocupa = False
            if reserva["id_responsable"] == id_usuario and reserva["fecha"] == fecha and ocupa:
                del_dia.append({
                    "id_reserva": reserva["id_reserva"], "codigo": reserva["codigo"],
                    "hora_inicio": reserva["hora_inicio"], "hora_fin": reserva["hora_fin"],
                    "cliente": "Cliente " + str(reserva["id_persona"]),
                    "servicio": "Servicio " + str(reserva["id_servicio"]),
                    "estado": reserva["estado"]
                })
        return del_dia

    def agregar_reserva(self, id_responsable, fecha, hora_inicio, hora_fin, id_persona=99, id_servicio=1,
                        estado="Pendiente"):
        """Ayuda para las pruebas: deja un turno ya ocupado en la agenda."""
        id_reserva = len(self.reservas) + 1
        self.reservas.append({
            "id_reserva": id_reserva, "codigo": "RS-" + str(id_reserva).zfill(4),
            "id_persona": id_persona, "id_responsable": id_responsable, "id_servicio": id_servicio,
            "fecha": fecha, "hora_inicio": hora_inicio, "hora_fin": hora_fin,
            "estado": estado, "id_creador": 1
        })
        return id_reserva

    def listar_citas_activas(self, texto, fecha_desde, fecha_hasta, id_responsable, limite):
        self.__revisar_error()
        self.consultas_citas.append((texto, fecha_desde, fecha_hasta, id_responsable, limite))
        nombres = {2: "Ivan David Romero", 3: "Juan Esteban Montoya"}
        citas = []
        for reserva in self.reservas:
            activa = reserva["estado"] in ("Pendiente", "Confirmada")
            en_rango = fecha_desde <= reserva["fecha"] <= fecha_hasta
            del_responsable = id_responsable is None or reserva["id_responsable"] == id_responsable
            if activa and en_rango and del_responsable:
                citas.append({
                    "id_reserva": reserva["id_reserva"], "codigo": reserva["codigo"],
                    "fecha": reserva["fecha"], "hora_inicio": reserva["hora_inicio"],
                    "hora_fin": reserva["hora_fin"], "estado": reserva["estado"],
                    "cliente": "Cliente " + str(reserva["id_persona"]), "telefono": "+573001234567",
                    "servicio": "Servicio " + str(reserva["id_servicio"]),
                    "responsable": nombres.get(reserva["id_responsable"], "Barbero"),
                    "id_responsable": reserva["id_responsable"]
                })
        return citas[:limite]

    def cancelar_citas(self, ids_reserva, motivo, id_usuario_cancela, id_responsable):
        self.__revisar_error()
        canceladas = 0
        for reserva in self.reservas:
            del_responsable = id_responsable is None or reserva["id_responsable"] == id_responsable
            if (reserva["id_reserva"] in ids_reserva and del_responsable
                    and reserva["estado"] in ("Pendiente", "Confirmada")):
                reserva["estado"] = "Cancelada"
                reserva["motivo"] = motivo
                reserva["cancelada_por"] = id_usuario_cancela
                canceladas = canceladas + 1
        return canceladas

    def reprogramar_cita(self, id_reserva, fecha, hora_inicio, hora_fin, id_responsable):
        if self.error_al_guardar is not None:
            raise self.error_al_guardar
        for reserva in self.reservas:
            if reserva["id_reserva"] == id_reserva:
                reserva["fecha"] = fecha
                reserva["hora_inicio"] = hora_inicio
                reserva["hora_fin"] = hora_fin
                reserva["estado"] = "Pendiente"
                self.reprogramadas.append((id_reserva, id_responsable))

    def estado_de(self, id_reserva):
        """Ayuda para las pruebas: estado actual de una reserva."""
        for reserva in self.reservas:
            if reserva["id_reserva"] == id_reserva:
                return reserva["estado"]
        return None

    def guardar_reserva(self, id_persona, id_responsable, id_servicio, fecha,
                        hora_inicio, hora_fin, id_usuario_creador):
        if self.error_al_guardar is not None:
            raise self.error_al_guardar
        id_reserva = self.agregar_reserva(
            id_responsable, fecha, hora_inicio, hora_fin, id_persona, id_servicio
        )
        self.reservas[-1]["id_creador"] = id_usuario_creador
        return {
            "id_reserva": id_reserva,
            "codigo": "RS-" + str(id_reserva).zfill(4),
            "fecha_creacion": datetime(2026, 11, 22, 9, 15)
        }

    def obtener_reserva(self, id_reserva):
        self.__revisar_error()
        for reserva in self.reservas:
            if reserva["id_reserva"] == id_reserva:
                return {
                    "id_reserva": id_reserva, "codigo": reserva["codigo"],
                    "cliente": "Ana Lucía Méndez", "telefono": "+584121234567",
                    "servicio": "Corte y barba", "responsable": "Ivan David Romero",
                    "fecha": reserva["fecha"], "hora_inicio": reserva["hora_inicio"],
                    "hora_fin": reserva["hora_fin"], "estado": reserva["estado"],
                    "fecha_creacion": datetime(2026, 11, 22, 9, 15),
                    "creada_por": "Juan José Castillo", "id_responsable": reserva["id_responsable"]
                }
        return None

    def listar_turnos_del_dia(self, fecha, id_responsable):
        self.__revisar_error()
        nombres = {2: "Ivan David Romero", 3: "Juan Esteban Montoya"}
        turnos = []
        for reserva in self.reservas:
            del_responsable = id_responsable is None or reserva["id_responsable"] == id_responsable
            if reserva["fecha"] == fecha and reserva["estado"] != "Cancelada" and del_responsable:
                turnos.append({
                    "id_reserva": reserva["id_reserva"],
                    "hora_inicio": reserva["hora_inicio"], "hora_fin": reserva["hora_fin"],
                    "cliente": "Cliente " + str(reserva["id_persona"]),
                    "servicio": "Servicio " + str(reserva["id_servicio"]),
                    "estado": reserva["estado"],
                    "responsable": nombres.get(reserva["id_responsable"], "Barbero"),
                    "id_responsable": reserva["id_responsable"]
                })
        turnos.sort(key=self.__hora_de_inicio)
        return turnos

    def __hora_de_inicio(self, turno):
        return turno["hora_inicio"]

    def confirmar_reserva(self, id_reserva, fecha_de_hoy, id_responsable):
        self.__revisar_error()
        for reserva in self.reservas:
            if (reserva["id_reserva"] == id_reserva and reserva["estado"] == "Pendiente"
                    and reserva["fecha"] == fecha_de_hoy
                    and (id_responsable is None or reserva["id_responsable"] == id_responsable)):
                reserva["estado"] = "Confirmada"
                self.confirmadas.append(id_reserva)
                return True
        return False

    def avanzar_confirmadas(self, ahora):
        """Imita las dos consultas UPDATE del modelo real."""
        self.__revisar_error()
        finalizadas = 0
        en_proceso = 0
        for reserva in self.reservas:
            inicio = datetime.combine(reserva["fecha"], reserva["hora_inicio"])
            fin = datetime.combine(reserva["fecha"], reserva["hora_fin"])
            if reserva["estado"] in ("Confirmada", "En proceso") and fin <= ahora:
                reserva["estado"] = "Finalizada"
                finalizadas = finalizadas + 1
            elif reserva["estado"] == "Confirmada" and inicio <= ahora < fin:
                reserva["estado"] = "En proceso"
                en_proceso = en_proceso + 1
        return {"finalizadas": finalizadas, "en_proceso": en_proceso}

    def listar_pendientes_iniciadas(self, ahora):
        self.__revisar_error()
        pendientes = []
        for reserva in self.reservas:
            inicio = datetime.combine(reserva["fecha"], reserva["hora_inicio"])
            if reserva["estado"] == "Pendiente" and inicio <= ahora:
                pendientes.append({
                    "id_reserva": reserva["id_reserva"], "id_responsable": reserva["id_responsable"],
                    "fecha": reserva["fecha"], "hora_inicio": reserva["hora_inicio"],
                    "hora_fin": reserva["hora_fin"]
                })
        return pendientes

    def marcar_no_asistio(self, id_reserva):
        for reserva in self.reservas:
            if reserva["id_reserva"] == id_reserva and reserva["estado"] == "Pendiente":
                reserva["estado"] = "No asistió"
                return True
        return False


class ActualizadorFalso:
    """Imita ActualizacionEstadosReservas: cuenta las veces que lo llaman."""

    def __init__(self, error=None):
        self.error = error
        self.llamadas = 0

    def actualizar(self):
        if self.error is not None:
            raise self.error
        self.llamadas = self.llamadas + 1
        return {"en_proceso": 0, "finalizadas": 0, "no_asistio": 0}


class LoginModeloFalso:
    def __init__(self, usuarios=None, error=None):
        self.usuarios = usuarios if usuarios is not None else {}
        self.error = error

    def buscar_por_nombre_usuario(self, nombre_usuario):
        if self.error is not None:
            raise self.error
        return self.usuarios.get(nombre_usuario)

    def verificar_contrasena(self, contrasena, hash):
        return contrasena == hash
