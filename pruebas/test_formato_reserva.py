import unittest
from datetime import date, time

from controlador.formato_reserva import formatear_hora, formatear_turno, formatear_fecha


class PruebasFormatoReserva(unittest.TestCase):

    def test_horas_de_la_manana(self):
        self.assertEqual(formatear_hora(time(8, 0)), "8:00 a. m.")
        self.assertEqual(formatear_hora(time(11, 30)), "11:30 a. m.")

    def test_medio_dia_y_tarde(self):
        self.assertEqual(formatear_hora(time(12, 0)), "12:00 p. m.")
        self.assertEqual(formatear_hora(time(17, 30)), "5:30 p. m.")

    def test_medianoche(self):
        self.assertEqual(formatear_hora(time(0, 15)), "12:15 a. m.")

    def test_turno(self):
        self.assertEqual(formatear_turno(time(10, 0), time(10, 30)), "10:00 a. m. a 10:30 a. m.")

    def test_fecha_con_dia_de_la_semana(self):
        self.assertEqual(formatear_fecha(date(2026, 11, 24)), "martes 24/11/2026")
        self.assertEqual(formatear_fecha(date(2026, 11, 29)), "domingo 29/11/2026")


if __name__ == "__main__":
    unittest.main()
