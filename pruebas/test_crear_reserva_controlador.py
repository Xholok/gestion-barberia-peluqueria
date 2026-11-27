import unittest
from datetime import date, datetime, time

from controlador.crear_reserva_controlador import CrearReservaControlador
from modelo.reserva_modelo import HorarioOcupadoError, PersonaOcupadaError
from pruebas.dobles import VistaReservaFalsa, SesionFalsa, ReservaModeloFalso

AHORA = datetime(2026, 11, 23, 9, 10)
HOY = date(2026, 11, 23)
MANANA = date(2026, 11, 24)
DOMINGO = date(2026, 11, 29)
ANA = 10
IVAN_BARBERO = 2
ESTEBAN_PELUQUERO = 3
CORTE = 1
BARBA = 2
CORTE_Y_BARBA = 3


def reloj_fijo():
    return AHORA


class PruebasCrearReservaControlador(unittest.TestCase):

    def preparar(self, sesion=None, error=None, error_al_guardar=None, respuesta_confirmar=True):
        self.vista = VistaReservaFalsa(respuesta_confirmar)
        self.modelo = ReservaModeloFalso(error, error_al_guardar)
        if sesion is None:
            sesion = SesionFalsa(id_usuario=1, nombre="Juan José Castillo", rol="administrador")
        self.controlador = CrearReservaControlador(self.vista, self.modelo, sesion, reloj_fijo)
        return self.controlador.preparar_formulario()

    def crear(self, persona=ANA, responsable=IVAN_BARBERO, servicio=CORTE_Y_BARBA,
              fecha=MANANA, hora=time(10, 0)):
        self.controlador.crear_reserva(persona, responsable, servicio, fecha, hora)

    def horas_libres(self):
        horas = []
        for opcion in self.vista.horarios:
            if opcion["estado"] == "libre":
                horas.append(opcion["valor"])
        return horas

    def opcion_de(self, hora):
        for opcion in self.vista.horarios:
            if opcion["valor"] == hora:
                return opcion
        return None

    # ---------------- Acceso y formulario (RF-25, RF-26, RF-28, RF-29) ----------------
    def test_sin_sesion_no_abre(self):
        self.assertFalse(self.preparar(sesion=SesionFalsa(id_usuario=None)))
        self.assertIn("iniciar sesión", self.vista.error_general)

    def test_rol_desconocido_no_abre(self):
        self.assertFalse(self.preparar(sesion=SesionFalsa(rol="invitado")))

    def test_carga_servicios_y_fecha_minima(self):
        self.assertTrue(self.preparar())
        self.assertEqual(self.vista.fecha_minima, HOY)
        self.assertIn({"id": 1, "nombre": "Corte de cabello · 60 min"}, self.vista.servicios)

    def test_administrador_elige_a_quien_asignar_la_reserva(self):
        self.preparar()
        self.assertEqual(self.vista.responsables[0], {"id": 2, "nombre": "Ivan David Romero (barbero)"})
        self.assertEqual(len(self.vista.responsables), 2)
        self.assertIsNone(self.vista.responsable_fijo)

    def test_barbero_crea_reservas_solo_para_su_agenda(self):
        self.preparar(sesion=SesionFalsa(id_usuario=2, rol="barbero"))
        self.assertEqual(self.vista.responsable_fijo, (2, "Ivan David Romero (usted)"))
        self.assertIsNone(self.vista.responsables)

    def test_peluquero_crea_reservas_solo_para_su_agenda(self):
        self.preparar(sesion=SesionFalsa(id_usuario=3, rol="peluquero"))
        self.assertEqual(self.vista.responsable_fijo[0], 3)

    def test_barbero_no_se_ve_a_si_mismo_al_buscar(self):
        self.preparar(sesion=SesionFalsa(id_usuario=2, rol="barbero"))
        self.controlador.buscar_personas("iv")
        self.assertEqual(self.vista.personas, [])

    def test_base_de_datos_apagada_al_abrir(self):
        self.assertFalse(self.preparar(error=ConnectionError()))
        self.assertIn("No se pudo conectar", self.vista.error_general)

    # ---------------- Buscar a la persona (RF-27) ----------------
    def test_busqueda_corta_no_consulta(self):
        self.preparar()
        self.controlador.buscar_personas(" a ")
        self.assertEqual(self.modelo.busquedas, [])
        self.assertIn("al menos 2 letras", self.vista.mensaje_personas)

    def test_busqueda_muestra_clientes_y_usuarios(self):
        self.preparar()
        self.controlador.buscar_personas("iv")
        self.assertEqual(self.vista.personas[0]["nombre"], "Ivan David Romero")
        self.assertEqual(self.vista.personas[0]["detalle"], "+57 310 3356105 · Usuario")

    def test_busqueda_sin_resultados(self):
        self.preparar()
        self.controlador.buscar_personas("zzz")
        self.assertEqual(self.vista.mensaje_personas, "No hay resultados para «zzz».")

    def test_elegir_persona_de_la_busqueda(self):
        self.preparar()
        self.controlador.buscar_personas("an")
        self.controlador.elegir_persona(ANA)
        self.assertEqual(self.vista.persona_elegida[0], ANA)
        self.assertIn("Ana Lucía Méndez", self.vista.persona_elegida[1])

    def test_elegir_cliente_recien_registrado(self):
        # RF-22: al volver del registro, el cliente nuevo queda elegido
        self.preparar()
        self.controlador.elegir_persona(ANA)
        self.assertEqual(self.vista.persona_elegida[0], ANA)

    def test_elegir_persona_que_no_existe(self):
        self.preparar()
        self.controlador.elegir_persona(999)
        self.assertIsNone(self.vista.persona_elegida)
        self.assertIn("no está disponible", self.vista.avisos[0])

    def test_boton_cliente_nuevo_abre_el_registro(self):
        self.preparar()
        self.controlador.registrar_cliente_nuevo()
        self.assertEqual(self.vista.acciones, ["abrir_registro_cliente"])

    # ---------------- Duración y horarios (RF-30 a RF-35) ----------------
    def test_muestra_la_duracion_del_servicio(self):
        self.preparar()
        self.controlador.cambiar_servicio(CORTE)
        self.assertEqual(self.vista.duracion, "Duración: 60 minutos")
        self.controlador.cambiar_servicio(CORTE_Y_BARBA)
        self.assertEqual(self.vista.duracion, "Duración: 90 minutos")

    def test_sin_servicio_muestra_la_agenda_pero_no_los_horarios(self):
        self.preparar()
        self.controlador.actualizar_horarios(IVAN_BARBERO, None, MANANA)
        self.assertEqual(self.vista.horarios, [])
        self.assertIn("Elija el servicio", self.vista.mensaje_horarios)
        self.assertIn("Ivan David Romero", self.vista.agenda[0])

    def test_horarios_de_9_a_9_con_almuerzo_de_12_a_2(self):
        # Corte y barba dura 90 min: 10:20 alcanza antes del almuerzo, 10:40 no
        self.preparar()
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE_Y_BARBA, MANANA)
        horas = self.horas_libres()
        self.assertEqual(horas[0], time(9, 0))
        self.assertEqual(self.vista.horarios[0]["texto"], "9:00 a. m.")
        self.assertIn(time(10, 20), horas)
        self.assertEqual(self.opcion_de(time(10, 40))["estado"], "sin_tiempo")
        self.assertIsNone(self.opcion_de(time(12, 0)))
        self.assertIsNone(self.opcion_de(time(13, 0)))
        self.assertIn(time(14, 0), horas)
        self.assertEqual(horas[-1], time(19, 20))
        self.assertEqual(self.opcion_de(time(19, 40))["estado"], "sin_tiempo")

    def test_hoy_solo_desde_la_hora_actual(self):
        self.preparar()
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, HOY)
        self.assertEqual(self.horas_libres()[0], time(9, 20))

    def test_horario_ocupado_se_muestra_como_ocupado(self):
        self.preparar()
        self.modelo.agregar_reserva(IVAN_BARBERO, MANANA, time(10, 0), time(11, 0))
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, MANANA)
        self.assertNotIn(time(10, 0), self.horas_libres())
        ocupado = self.opcion_de(time(10, 0))
        self.assertEqual(ocupado["estado"], "ocupado")
        self.assertEqual(ocupado["detalle"], "Ocupado: Cliente 99 · Servicio 1 · 10:00 a. m. a 11:00 a. m.")
        self.assertEqual(self.opcion_de(time(10, 40))["estado"], "ocupado")
        self.assertEqual(self.opcion_de(time(9, 20))["estado"], "sin_tiempo")
        self.assertIn("No alcanza el tiempo", self.opcion_de(time(9, 20))["detalle"])
        self.assertEqual(self.opcion_de(time(9, 0))["estado"], "libre")
        self.assertEqual(self.opcion_de(time(11, 0))["estado"], "libre")
        self.assertEqual(len(self.vista.agenda[1]), 1)
        self.assertEqual(self.vista.agenda[1][0]["hora"], "10:00 a. m. a 11:00 a. m.")

    def test_reserva_recien_creada_aparece_ocupada_en_la_siguiente(self):
        self.preparar()
        self.crear(hora=time(10, 0))
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, MANANA)
        self.assertEqual(self.opcion_de(time(10, 0))["estado"], "ocupado")
        self.assertIn("Ocupado:", self.opcion_de(time(10, 0))["detalle"])

    def test_mensaje_cuenta_solo_los_libres(self):
        self.preparar()
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, MANANA)
        self.assertEqual(self.vista.mensaje_horarios, str(len(self.horas_libres())) + " horarios libres.")

    def test_domingo_tambien_se_trabaja_por_defecto(self):
        self.preparar()
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, DOMINGO)
        self.assertEqual(self.horas_libres()[0], time(9, 0))

    def test_dia_que_no_trabaja(self):
        self.preparar()
        self.modelo.dias_libres = [7]
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, DOMINGO)
        self.assertEqual(self.vista.horarios, [])
        self.assertIn("no trabaja ese día", self.vista.mensaje_horarios)

    def test_fecha_pasada_no_muestra_horarios(self):
        # RF-31
        self.preparar()
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, date(2026, 11, 20))
        self.assertEqual(self.vista.horarios, [])
        self.assertIn("anterior a hoy", self.vista.mensaje_horarios)

    def test_elegir_hora_muestra_inicio_y_fin(self):
        # RF-35
        self.preparar()
        self.controlador.elegir_hora(CORTE, time(10, 0))
        self.assertEqual(self.vista.turno, "Turno: 10:00 a. m. a 11:00 a. m.")

    # ---------------- Crear (RF-36 a RF-40, RF-42, RF-43, RF-45, RF-46) ----------------
    def test_sin_datos_muestra_los_cinco_errores(self):
        self.preparar()
        self.controlador.crear_reserva(None, None, None, None, None)
        self.assertEqual(
            set(self.vista.errores.keys()),
            {"persona", "responsable", "servicio", "fecha", "hora"}
        )
        self.assertEqual(self.modelo.reservas, [])

    def test_fecha_pasada_es_rechazada(self):
        self.preparar()
        self.crear(fecha=date(2026, 11, 20))
        self.assertEqual(self.vista.errores["fecha"], "La fecha no puede ser anterior a hoy.")

    def test_barbero_no_puede_atenderse_a_si_mismo(self):
        self.preparar()
        self.crear(persona=IVAN_BARBERO, responsable=IVAN_BARBERO)
        self.assertIn("misma persona", self.vista.errores["persona"])

    def test_usuario_puede_reservar_con_otro_barbero(self):
        # Un barbero se reserva sin estar registrado como cliente
        self.preparar()
        self.crear(persona=IVAN_BARBERO, responsable=ESTEBAN_PELUQUERO)
        self.assertIsNone(self.vista.errores)
        self.assertEqual(self.modelo.reservas[0]["id_persona"], IVAN_BARBERO)

    def test_reserva_correcta(self):
        self.preparar()
        self.crear()
        guardada = self.modelo.reservas[0]
        self.assertEqual(guardada["hora_fin"], time(11, 30))
        self.assertEqual(guardada["id_creador"], 1)
        self.assertEqual(guardada["estado"], "Pendiente")
        self.assertIn("Reserva creada", self.vista.exito)
        self.assertIn("Código: RS-0001", self.vista.exito)
        self.assertIn("Cliente: Ana Lucía Méndez", self.vista.exito)
        self.assertIn("Fecha: martes 24/11/2026", self.vista.exito)
        self.assertIn("Hora: 10:00 a. m. a 11:30 a. m.", self.vista.exito)
        self.assertIn("limpiar_despues_de_crear", self.vista.acciones)

    def test_reserva_creada_aparece_en_el_panel_lateral(self):
        # RF-44
        self.preparar()
        self.crear()
        panel = self.vista.reserva_creada
        self.assertEqual(panel["codigo"], "RS-0001")
        self.assertEqual(panel["estado"], "Pendiente")
        self.assertEqual(panel["hora"], "10:00 a. m. a 11:30 a. m.")
        self.assertEqual(panel["creada"], "22/11/2026 09:15 por Juan José Castillo")
        self.assertEqual(len(self.vista.agenda[1]), 1)

    def test_cruce_con_otro_turno_propone_alternativas(self):
        # RF-37 y RF-38
        self.preparar()
        self.modelo.agregar_reserva(IVAN_BARBERO, MANANA, time(10, 0), time(11, 0))
        self.crear(servicio=CORTE, hora=time(10, 20))
        self.assertIn("no está disponible", self.vista.errores["hora"])
        self.assertIn("Horarios cercanos: 9:00 a. m., 11:00 a. m., 2:00 p. m.", self.vista.errores["hora"])
        self.assertEqual(len(self.modelo.reservas), 1)

    def test_hora_de_almuerzo_no_esta_disponible(self):
        self.preparar()
        self.crear(servicio=CORTE, hora=time(13, 0))
        self.assertIn("no está disponible", self.vista.errores["hora"])

    def test_hora_despues_del_cierre_no_esta_disponible(self):
        self.preparar()
        self.crear(servicio=CORTE, hora=time(20, 40))
        self.assertIn("no está disponible", self.vista.errores["hora"])

    def test_otro_usuario_tomo_el_horario_al_guardar(self):
        # RF-39: la base de datos lo detecta en el último momento
        self.preparar(error_al_guardar=HorarioOcupadoError())
        self.crear()
        self.assertIn("acaba de tomar", self.vista.errores["hora"])
        self.assertIsNone(self.vista.exito)

    def test_persona_con_otro_turno_a_la_misma_hora(self):
        self.preparar(error_al_guardar=PersonaOcupadaError())
        self.crear()
        self.assertIn("ya tiene otro turno", self.vista.errores["persona"])

    def test_base_de_datos_apagada_al_guardar(self):
        self.preparar(error_al_guardar=ConnectionError())
        self.crear()
        self.assertIn("No se pudo guardar", self.vista.error_general)

    def test_dos_reservas_seguidas_tienen_codigos_consecutivos(self):
        self.preparar()
        self.crear(hora=time(10, 0))
        self.crear(hora=time(14, 0))
        self.assertEqual(self.vista.reserva_creada["codigo"], "RS-0002")

    def test_despues_de_un_turno_se_ofrece_la_hora_en_que_termina(self):
        # Corte y barba de 10:00 a 11:30: una barba puede empezar a las 11:30, sin hueco
        self.preparar()
        self.crear(hora=time(10, 0))
        self.controlador.actualizar_horarios(IVAN_BARBERO, BARBA, MANANA)
        self.assertIn(time(11, 30), self.horas_libres())

    # ---------------- Estado al crear y refrescar ----------------
    def test_toda_reserva_nace_pendiente_y_no_se_confirma_aqui(self):
        # RF-40: se confirma el mismo día, desde la agenda del inicio
        self.preparar()
        self.crear()
        self.assertEqual(self.vista.reserva_creada["estado"], "Pendiente")
        self.assertNotIn("pendiente", self.vista.reserva_creada)
        self.assertFalse(hasattr(self.controlador, "confirmar_ultima_reserva"))

    def test_refrescar_repite_la_ultima_consulta(self):
        self.preparar()
        self.controlador.actualizar_horarios(IVAN_BARBERO, CORTE, MANANA)
        self.modelo.agregar_reserva(IVAN_BARBERO, MANANA, time(9, 0), time(10, 0))
        self.controlador.refrescar()
        self.assertEqual(self.opcion_de(time(9, 0))["estado"], "ocupado")

    def test_refrescar_sin_consulta_previa_no_hace_nada(self):
        self.preparar()
        self.controlador.refrescar()
        self.assertIsNone(self.vista.horarios)

    # ---------------- Cancelar (RF-47) ----------------
    def test_cancelar_sin_datos_sale_sin_preguntar(self):
        self.preparar()
        self.controlador.cancelar(False)
        self.assertEqual(self.vista.acciones, ["volver_a_gestion"])

    def test_cancelar_con_datos_y_no_acepta(self):
        self.preparar(respuesta_confirmar=False)
        self.controlador.cancelar(True)
        self.assertEqual(self.vista.acciones, ["confirmar_descartar"])


if __name__ == "__main__":
    unittest.main()
