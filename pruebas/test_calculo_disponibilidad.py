import unittest
from datetime import time

from controlador.calculo_disponibilidad import CalculoDisponibilidad

JORNADA = [{"inicio": time(8, 0), "fin": time(18, 0)}]


def turno(hora_inicio, hora_fin):
    return {"hora_inicio": hora_inicio, "hora_fin": hora_fin}


class PruebasCalculoDisponibilidad(unittest.TestCase):

    def setUp(self):
        self.calculo = CalculoDisponibilidad()

    def test_jornada_libre_ofrece_cada_20_minutos(self):
        libres = self.calculo.horarios_libres(JORNADA, [], 40)
        self.assertEqual(len(libres), 29)
        self.assertEqual(libres[0], time(8, 0))
        self.assertEqual(libres[1], time(8, 20))
        self.assertEqual(libres[-1], time(17, 20))

    def test_servicio_de_60_minutos_no_ofrece_las_5_20(self):
        # RF-34: con cierre a las 6:00 p. m. un servicio de 60 minutos no cabe después de las 5:00
        libres = self.calculo.horarios_libres(JORNADA, [], 60)
        self.assertEqual(libres[-1], time(17, 0))
        self.assertNotIn(time(17, 20), libres)

    def test_no_ofrece_horas_fuera_del_horario_laboral(self):
        # RF-33
        libres = self.calculo.horarios_libres(JORNADA, [], 40)
        self.assertNotIn(time(7, 40), libres)
        self.assertNotIn(time(18, 0), libres)

    def test_turno_ocupado_no_aparece(self):
        # RF-32: con un turno de 10:00 a 11:00, un corte de 40 min no puede empezar entre 9:40 y 10:40
        libres = self.calculo.horarios_libres(JORNADA, [turno(time(10, 0), time(11, 0))], 40)
        self.assertIn(time(9, 20), libres)
        self.assertNotIn(time(9, 40), libres)
        self.assertNotIn(time(10, 0), libres)
        self.assertNotIn(time(10, 40), libres)
        self.assertIn(time(11, 0), libres)

    def test_servicio_largo_no_puede_empezar_si_se_cruza_despues(self):
        # Un servicio de 60 minutos a las 9:20 terminaría a las 10:20 y chocaría
        libres = self.calculo.horarios_libres(JORNADA, [turno(time(10, 0), time(11, 0))], 60)
        self.assertNotIn(time(9, 20), libres)
        self.assertIn(time(9, 0), libres)

    def test_se_ofrece_la_hora_en_que_termina_otro_turno(self):
        # Sin huecos: si un corte termina a las 8:40, se puede empezar a las 8:40
        libres = self.calculo.horarios_libres(JORNADA, [turno(time(8, 0), time(8, 40))], 40)
        self.assertEqual(libres[0], time(8, 40))
        self.assertIn(time(9, 0), libres)

    def test_hora_de_fin_fuera_de_la_cuadricula_tambien_se_ofrece(self):
        # Una barba de 8:00 a 8:30 deja libre las 8:30, aunque no sea múltiplo de 20
        libres = self.calculo.horarios_libres(JORNADA, [turno(time(8, 0), time(8, 30))], 40)
        self.assertEqual(libres[0], time(8, 30))

    def test_turnos_pegados_no_se_cruzan(self):
        self.assertFalse(self.calculo.se_cruzan(time(9, 0), time(10, 0), time(10, 0), time(10, 30)))

    def test_cruce_parcial_es_cruce(self):
        # RF-37: existente de 10:00 a 11:00, nuevo de 10:30 a 11:00
        self.assertTrue(self.calculo.se_cruzan(time(10, 30), time(11, 0), time(10, 0), time(11, 0)))

    def test_turno_dentro_de_otro_es_cruce(self):
        self.assertTrue(self.calculo.se_cruzan(time(10, 15), time(10, 45), time(10, 0), time(11, 0)))

    def test_hoy_no_ofrece_horas_que_ya_pasaron(self):
        libres = self.calculo.horarios_libres(JORNADA, [], 40, time(9, 10))
        self.assertEqual(libres[0], time(9, 20))

    def test_hora_actual_exacta_tampoco_se_ofrece(self):
        libres = self.calculo.horarios_libres(JORNADA, [], 40, time(9, 20))
        self.assertEqual(libres[0], time(9, 40))

    def test_jornada_con_almuerzo_de_1_a_2(self):
        franjas = [{"inicio": time(8, 0), "fin": time(13, 0)}, {"inicio": time(14, 0), "fin": time(21, 0)}]
        libres = self.calculo.horarios_libres(franjas, [], 40)
        self.assertIn(time(12, 20), libres)
        self.assertNotIn(time(12, 40), libres)
        self.assertNotIn(time(13, 0), libres)
        self.assertNotIn(time(13, 40), libres)
        self.assertIn(time(14, 0), libres)
        self.assertEqual(libres[-1], time(20, 20))

    def test_servicio_mas_largo_que_la_franja(self):
        franjas = [{"inicio": time(8, 0), "fin": time(9, 0)}]
        self.assertEqual(self.calculo.horarios_libres(franjas, [], 90), [])

    def test_sin_horario_laboral_no_hay_horas(self):
        self.assertEqual(self.calculo.horarios_libres([], [], 30), [])

    def test_hora_fin_segun_duracion(self):
        # RF-35: un corte de 40 minutos que inicia a las 10:00 termina a las 10:40
        self.assertEqual(self.calculo.calcular_hora_fin(time(10, 0), 40), time(10, 40))
        self.assertEqual(self.calculo.calcular_hora_fin(time(19, 30), 90), time(21, 0))

    def test_alternativas_son_las_tres_mas_cercanas_ordenadas(self):
        # RF-38
        libres = self.calculo.horarios_libres(JORNADA, [turno(time(10, 0), time(11, 0))], 40)
        alternativas = self.calculo.proponer_alternativas(libres, time(10, 0))
        self.assertEqual(alternativas, [time(9, 0), time(9, 20), time(11, 0)])

    def test_alternativas_con_pocos_horarios(self):
        alternativas = self.calculo.proponer_alternativas([time(17, 0)], time(9, 0))
        self.assertEqual(alternativas, [time(17, 0)])

    # ---------------- Estado de cada hora (colores en la pantalla) ----------------
    def estados(self, ocupados, duracion, franjas=None):
        if franjas is None:
            franjas = JORNADA
        resultado = {}
        for horario in self.calculo.estado_de_horarios(franjas, ocupados, duracion):
            resultado[horario["hora"]] = horario["estado"]
        return resultado

    def test_hora_dentro_de_un_turno_es_ocupada(self):
        estados = self.estados([turno(time(10, 0), time(11, 0))], 60)
        self.assertEqual(estados[time(10, 0)], "ocupado")
        self.assertEqual(estados[time(10, 40)], "ocupado")
        self.assertEqual(estados[time(11, 0)], "libre")

    def test_hora_libre_que_no_alcanza_antes_del_siguiente_turno(self):
        estados = self.estados([turno(time(10, 0), time(11, 0))], 60)
        self.assertEqual(estados[time(9, 0)], "libre")
        self.assertEqual(estados[time(9, 20)], "sin_tiempo")
        self.assertEqual(estados[time(9, 40)], "sin_tiempo")

    def test_hora_que_no_alcanza_antes_del_almuerzo(self):
        franjas = [{"inicio": time(9, 0), "fin": time(12, 0)}, {"inicio": time(14, 0), "fin": time(21, 0)}]
        estados = self.estados([], 60, franjas)
        self.assertEqual(estados[time(11, 0)], "libre")
        self.assertEqual(estados[time(11, 20)], "sin_tiempo")
        self.assertNotIn(time(12, 0), estados)
        self.assertNotIn(time(13, 0), estados)
        self.assertEqual(estados[time(14, 0)], "libre")

    def test_ocupado_devuelve_el_turno(self):
        reservado = turno(time(10, 0), time(11, 0))
        horarios = self.calculo.estado_de_horarios(JORNADA, [reservado], 60)
        for horario in horarios:
            if horario["hora"] == time(10, 20):
                self.assertIs(horario["turno"], reservado)
            if horario["estado"] != "ocupado":
                self.assertIsNone(horario["turno"])

    def test_horas_libres_son_las_libres_del_estado(self):
        ocupados = [turno(time(10, 0), time(11, 0))]
        libres = self.calculo.horarios_libres(JORNADA, ocupados, 60)
        de_estado = []
        for horario in self.calculo.estado_de_horarios(JORNADA, ocupados, 60):
            if horario["estado"] == "libre":
                de_estado.append(horario["hora"])
        self.assertEqual(libres, de_estado)

    # ---------------- Tiempo de espera de una reserva pendiente ----------------
    def espera(self, inicio, fin, otros, franjas=None):
        if franjas is None:
            franjas = [{"inicio": time(9, 0), "fin": time(12, 0)}, {"inicio": time(14, 0), "fin": time(21, 0)}]
        reserva = {"id_reserva": 1, "hora_inicio": inicio, "hora_fin": fin}
        ocupados = [reserva]
        numero = 2
        for otro in otros:
            ocupados.append({"id_reserva": numero, "hora_inicio": otro[0], "hora_fin": otro[1]})
            numero = numero + 1
        return self.calculo.minutos_de_espera(reserva, ocupados, franjas)

    def test_espera_minima_con_turno_seguido(self):
        self.assertEqual(self.espera(time(15, 0), time(16, 0), [(time(16, 0), time(17, 0))]), 10)

    def test_espera_igual_a_la_holgura(self):
        self.assertEqual(self.espera(time(15, 0), time(16, 0), [(time(16, 20), time(17, 0))]), 20)

    def test_espera_maxima_si_hay_mucho_tiempo_libre(self):
        self.assertEqual(self.espera(time(15, 0), time(16, 0), []), 30)

    def test_el_almuerzo_limita_la_espera(self):
        self.assertEqual(self.espera(time(10, 0), time(11, 40), []), 20)
        self.assertEqual(self.espera(time(11, 0), time(12, 0), []), 10)

    def test_turnos_anteriores_no_cuentan(self):
        self.assertEqual(self.espera(time(15, 0), time(16, 0), [(time(14, 0), time(15, 0))]), 30)

    def test_alternativas_sin_horarios(self):
        self.assertEqual(self.calculo.proponer_alternativas([], time(9, 0)), [])


if __name__ == "__main__":
    unittest.main()
