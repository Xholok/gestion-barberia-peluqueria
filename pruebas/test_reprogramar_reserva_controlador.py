import unittest
from datetime import date, datetime, time

from controlador.reprogramar_reserva_controlador import ReprogramarReservaControlador
from modelo.reserva_modelo import HorarioOcupadoError, PersonaOcupadaError, CitaNoModificableError
from pruebas.dobles import VistaReprogramarFalsa, SesionFalsa, ReservaModeloFalso

AHORA = datetime(2026, 12, 14, 9, 10)
HOY = date(2026, 12, 14)
MANANA = date(2026, 12, 15)
AYER = date(2026, 12, 13)
DAVID = 2
ESTEBAN = 3


def reloj_fijo():
    return AHORA


class PruebasReprogramarReservaControlador(unittest.TestCase):

    def preparar(self, sesion=None, estado="Confirmada", respuesta_confirmar=True):
        if sesion is None:
            sesion = SesionFalsa(id_usuario=1, nombre="Administrador", rol="administrador")
        self.vista = VistaReprogramarFalsa(respuesta_confirmar)
        self.modelo = ReservaModeloFalso()
        self.cita = self.modelo.agregar_reserva(DAVID, MANANA, time(10, 0), time(11, 30), estado=estado)
        self.otra = self.modelo.agregar_reserva(DAVID, MANANA, time(14, 0), time(15, 0))
        self.controlador = ReprogramarReservaControlador(self.vista, self.modelo, sesion, reloj_fijo)
        return self.controlador.cargar(self.cita)

    def opcion_de(self, hora):
        for opcion in self.vista.horarios:
            if opcion["valor"] == hora:
                return opcion
        return None

    # ---------------- Cargar ----------------
    def test_carga_la_cita_y_su_duracion(self):
        self.assertTrue(self.preparar())
        self.assertIn("90 minutos", self.vista.cita["servicio"])
        self.assertEqual(self.vista.cita["hora"], "10:00 a. m. a 11:30 a. m.")
        self.assertEqual(self.vista.fecha_minima, HOY)
        self.assertEqual(self.vista.fecha, MANANA)

    def test_su_propio_horario_aparece_libre(self):
        self.preparar()
        self.assertEqual(self.opcion_de(time(10, 0))["estado"], "libre")
        self.assertEqual(self.opcion_de(time(14, 0))["estado"], "ocupado")

    def test_respeta_la_duracion_de_la_cita(self):
        self.preparar()
        self.assertEqual(self.opcion_de(time(13, 0)), None)
        self.assertEqual(self.opcion_de(time(12, 40)), None)
        self.assertEqual(self.opcion_de(time(10, 40))["estado"], "sin_tiempo")

    def test_no_carga_una_cita_finalizada(self):
        self.assertFalse(self.preparar(estado="Finalizada"))
        self.assertIn("ya no se puede reprogramar", self.vista.error_general)

    def test_barbero_no_carga_cita_de_otro(self):
        self.assertFalse(self.preparar(sesion=SesionFalsa(id_usuario=ESTEBAN, rol="peluquero")))

    def test_barbero_carga_su_cita(self):
        self.assertTrue(self.preparar(sesion=SesionFalsa(id_usuario=DAVID, rol="barbero")))

    def test_sin_sesion(self):
        self.assertFalse(self.preparar(sesion=SesionFalsa(id_usuario=None)))

    # ---------------- Horarios ----------------
    def test_fecha_pasada(self):
        self.preparar()
        self.controlador.actualizar_horarios(AYER)
        self.assertEqual(self.vista.horarios, [])
        self.assertIn("anterior a hoy", self.vista.mensaje_horarios)

    def test_hoy_no_ofrece_horas_que_ya_pasaron(self):
        self.preparar()
        self.controlador.actualizar_horarios(HOY)
        self.assertIsNone(self.opcion_de(time(9, 0)))
        self.assertIsNotNone(self.opcion_de(time(9, 20)))

    def test_dia_que_no_trabaja(self):
        self.preparar()
        self.modelo.dias_libres = [3]
        self.controlador.actualizar_horarios(date(2026, 12, 16))
        self.assertIn("no trabaja", self.vista.mensaje_horarios)

    def test_elegir_hora_muestra_el_turno_nuevo(self):
        self.preparar()
        self.controlador.elegir_hora(time(16, 0))
        self.assertEqual(self.vista.turno, "Nuevo turno: 4:00 p. m. a 5:30 p. m.")

    # ---------------- Guardar ----------------
    def test_reprograma_y_queda_pendiente(self):
        self.preparar()
        self.controlador.guardar(date(2026, 12, 17), time(16, 0))
        reserva = self.modelo.reservas[self.cita - 1]
        self.assertEqual(reserva["fecha"], date(2026, 12, 17))
        self.assertEqual(reserva["hora_fin"], time(17, 30))
        self.assertEqual(reserva["estado"], "Pendiente")
        self.assertIn("Cita reprogramada", self.vista.exito)
        self.assertTrue(self.vista.volvio)

    def test_administrador_no_filtra_por_barbero(self):
        self.preparar()
        self.controlador.guardar(date(2026, 12, 17), time(16, 0))
        self.assertEqual(self.modelo.reprogramadas[-1], (self.cita, None))

    def test_barbero_reprograma_solo_lo_suyo(self):
        self.preparar(sesion=SesionFalsa(id_usuario=DAVID, rol="barbero"))
        self.controlador.guardar(date(2026, 12, 17), time(16, 0))
        self.assertEqual(self.modelo.reprogramadas[-1], (self.cita, DAVID))

    def test_mismo_horario(self):
        self.preparar()
        self.controlador.guardar(MANANA, time(10, 0))
        self.assertIn("mismo horario", self.vista.errores["hora"])
        self.assertEqual(self.modelo.reprogramadas, [])

    def test_puede_correrse_dentro_de_su_propio_horario(self):
        self.preparar()
        self.controlador.guardar(MANANA, time(10, 20))
        self.assertEqual(self.modelo.reservas[self.cita - 1]["hora_inicio"], time(10, 20))

    def test_sin_fecha_ni_hora(self):
        self.preparar()
        self.controlador.guardar(None, None)
        self.assertIn("fecha", self.vista.errores)
        self.assertIn("hora", self.vista.errores)

    def test_horario_ocupado_propone_alternativas(self):
        self.preparar()
        self.controlador.guardar(MANANA, time(14, 0))
        self.assertIn("Horarios cercanos", self.vista.errores["hora"])
        self.assertEqual(self.modelo.reprogramadas, [])

    def test_otro_usuario_toma_el_horario_al_guardar(self):
        self.preparar()
        self.modelo.error_al_guardar = HorarioOcupadoError()
        self.controlador.guardar(date(2026, 12, 17), time(16, 0))
        self.assertIn("acaba de tomar", self.vista.errores["hora"])
        self.assertFalse(self.vista.volvio)

    def test_cliente_con_otra_cita_a_esa_hora(self):
        self.preparar()
        self.modelo.error_al_guardar = PersonaOcupadaError()
        self.controlador.guardar(date(2026, 12, 17), time(16, 0))
        self.assertIn("ya tiene otra cita", self.vista.errores["hora"])

    def test_la_cita_cambio_mientras_tanto(self):
        self.preparar()
        self.modelo.error_al_guardar = CitaNoModificableError()
        self.controlador.guardar(date(2026, 12, 17), time(16, 0))
        self.assertIn("ya no se puede reprogramar", self.vista.error_general)
        self.assertTrue(self.vista.volvio)

    def test_mysql_apagado_al_guardar(self):
        self.preparar()
        self.modelo.error_al_guardar = ConnectionError()
        self.controlador.guardar(date(2026, 12, 17), time(16, 0))
        self.assertIn("MySQL", self.vista.error_general)

    # ---------------- Volver ----------------
    def test_volver_con_cambios_pregunta(self):
        self.preparar(respuesta_confirmar=False)
        self.controlador.cancelar(True)
        self.assertTrue(self.vista.pregunto_descartar)
        self.assertFalse(self.vista.volvio)

    def test_volver_sin_cambios(self):
        self.preparar()
        self.controlador.cancelar(False)
        self.assertFalse(self.vista.pregunto_descartar)
        self.assertTrue(self.vista.volvio)


if __name__ == "__main__":
    unittest.main()
