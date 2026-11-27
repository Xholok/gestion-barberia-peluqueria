import unittest
from datetime import date, datetime, time

from controlador.actualizacion_estados_reservas import ActualizacionEstadosReservas
from pruebas.dobles import ReservaModeloFalso

DIA = date(2026, 11, 24)
AYER = date(2026, 11, 23)
IVAN = 2
ESTEBAN = 3


class PruebasActualizacionEstadosReservas(unittest.TestCase):
    """
    Estados automáticos. El horario del modelo falso es 9:00-12:00 y 14:00-21:00.
    """

    def setUp(self):
        self.modelo = ReservaModeloFalso()

    def actualizar_a_las(self, hora, fecha=DIA):
        momento = datetime.combine(fecha, hora)

        def reloj():
            return momento

        return ActualizacionEstadosReservas(self.modelo, reloj).actualizar()

    def agregar(self, responsable, inicio, fin, estado, fecha=DIA):
        return self.modelo.agregar_reserva(responsable, fecha, inicio, fin, estado=estado)

    # ---------------- Confirmadas ----------------
    def test_confirmada_pasa_a_en_proceso_al_empezar(self):
        reserva = self.agregar(IVAN, time(10, 0), time(11, 0), "Confirmada")
        self.actualizar_a_las(time(9, 59))
        self.assertEqual(self.modelo.estado_de(reserva), "Confirmada")
        self.actualizar_a_las(time(10, 0))
        self.assertEqual(self.modelo.estado_de(reserva), "En proceso")

    def test_en_proceso_pasa_a_finalizada_al_terminar(self):
        reserva = self.agregar(IVAN, time(10, 0), time(11, 0), "Confirmada")
        self.actualizar_a_las(time(10, 30))
        self.actualizar_a_las(time(11, 0))
        self.assertEqual(self.modelo.estado_de(reserva), "Finalizada")

    def test_confirmada_de_ayer_queda_finalizada(self):
        # El programa estuvo cerrado: al abrir se pone al día
        reserva = self.agregar(IVAN, time(15, 0), time(16, 0), "Confirmada", AYER)
        self.actualizar_a_las(time(9, 0))
        self.assertEqual(self.modelo.estado_de(reserva), "Finalizada")

    # ---------------- Pendientes: tiempo de espera ----------------
    def test_pendiente_con_turno_seguido_espera_10_minutos(self):
        reserva = self.agregar(ESTEBAN, time(10, 0), time(11, 0), "Pendiente")
        self.agregar(ESTEBAN, time(11, 0), time(12, 0), "Pendiente")
        self.actualizar_a_las(time(10, 9))
        self.assertEqual(self.modelo.estado_de(reserva), "Pendiente")
        self.actualizar_a_las(time(10, 10))
        self.assertEqual(self.modelo.estado_de(reserva), "No asistió")

    def test_pendiente_con_20_minutos_libres_despues_espera_20(self):
        reserva = self.agregar(ESTEBAN, time(9, 0), time(10, 0), "Pendiente")
        self.agregar(ESTEBAN, time(10, 20), time(11, 20), "Confirmada")
        self.actualizar_a_las(time(9, 19))
        self.assertEqual(self.modelo.estado_de(reserva), "Pendiente")
        self.actualizar_a_las(time(9, 20))
        self.assertEqual(self.modelo.estado_de(reserva), "No asistió")

    def test_pendiente_con_tiempo_libre_espera_como_mucho_30(self):
        reserva = self.agregar(IVAN, time(9, 0), time(10, 0), "Pendiente")
        self.actualizar_a_las(time(9, 29))
        self.assertEqual(self.modelo.estado_de(reserva), "Pendiente")
        self.actualizar_a_las(time(9, 30))
        self.assertEqual(self.modelo.estado_de(reserva), "No asistió")

    def test_pendiente_que_termina_justo_al_almuerzo_espera_10(self):
        reserva = self.agregar(IVAN, time(11, 0), time(12, 0), "Pendiente")
        self.actualizar_a_las(time(11, 10))
        self.assertEqual(self.modelo.estado_de(reserva), "No asistió")

    def test_pendiente_que_aun_no_empieza_no_cambia(self):
        reserva = self.agregar(IVAN, time(15, 0), time(16, 0), "Pendiente")
        self.actualizar_a_las(time(14, 59))
        self.assertEqual(self.modelo.estado_de(reserva), "Pendiente")

    def test_pendiente_de_ayer_queda_no_asistio(self):
        reserva = self.agregar(IVAN, time(17, 0), time(18, 0), "Pendiente", AYER)
        self.actualizar_a_las(time(9, 0))
        self.assertEqual(self.modelo.estado_de(reserva), "No asistió")

    def test_no_asistio_libera_el_horario(self):
        # Con la mañana libre después, se espera 30 minutos
        self.agregar(ESTEBAN, time(10, 0), time(11, 0), "Pendiente")
        self.actualizar_a_las(time(10, 29))
        self.assertEqual(len(self.modelo.listar_reservas_del_dia(ESTEBAN, DIA)), 1)
        self.actualizar_a_las(time(10, 30))
        self.assertEqual(self.modelo.listar_reservas_del_dia(ESTEBAN, DIA), [])

    # ---------------- Repetir no cambia nada ----------------
    def test_cuenta_los_cambios_y_repetir_no_cambia_nada(self):
        self.agregar(IVAN, time(9, 0), time(10, 0), "Confirmada")
        self.agregar(ESTEBAN, time(10, 0), time(11, 0), "Confirmada")
        self.agregar(IVAN, time(10, 0), time(11, 0), "Pendiente")
        cambios = self.actualizar_a_las(time(10, 45))
        self.assertEqual(cambios, {"en_proceso": 1, "finalizadas": 1, "no_asistio": 1})
        cambios = self.actualizar_a_las(time(10, 45))
        self.assertEqual(cambios, {"en_proceso": 0, "finalizadas": 0, "no_asistio": 0})

    def test_mysql_apagado(self):
        self.modelo = ReservaModeloFalso(error=ConnectionError())
        with self.assertRaises(ConnectionError):
            self.actualizar_a_las(time(10, 0))


if __name__ == "__main__":
    unittest.main()
