import unittest
from datetime import date, datetime, time, timedelta
from unittest import mock

import mysql.connector

from modelo.reserva_modelo import ReservaModelo, HorarioOcupadoError, ResponsableNoValidoError


class PruebasReservaModelo(unittest.TestCase):
    """
    Pruebas sin MySQL real: se reemplaza la conexión por una falsa (mock)
    para revisar qué se le pide a la base de datos y cómo se responde.
    """

    def setUp(self):
        self.modelo = ReservaModelo()

    def conexion_falsa(self):
        conexion = mock.MagicMock()
        cursor = conexion.cursor.return_value
        return conexion, cursor

    def test_codigo_con_cuatro_digitos(self):
        self.assertEqual(self.modelo.generar_codigo(1), "RS-0001")
        self.assertEqual(self.modelo.generar_codigo(12345), "RS-12345")

    def test_horas_de_mysql_se_convierten_a_hora_normal(self):
        conexion, cursor = self.conexion_falsa()
        cursor.fetchall.return_value = [(timedelta(hours=8), timedelta(hours=12, minutes=30))]
        with mock.patch("mysql.connector.connect", return_value=conexion):
            franjas = self.modelo.obtener_horario(2, 1)
        self.assertEqual(franjas, [{"inicio": time(8, 0), "fin": time(12, 30)}])

    def test_responsables_solo_barberos_y_peluqueros(self):
        conexion, cursor = self.conexion_falsa()
        cursor.fetchall.return_value = []
        with mock.patch("mysql.connector.connect", return_value=conexion):
            self.modelo.listar_responsables()
        consulta, parametros = cursor.execute.call_args[0]
        self.assertIn("r.nombre_rol IN", consulta)
        self.assertEqual(parametros, ("barbero", "peluquero"))

    def test_buscar_personas_incluye_clientes_activos_y_usuarios(self):
        conexion, cursor = self.conexion_falsa()
        cursor.fetchall.return_value = [
            (2, "Ivan David", "Romero", "+573103356105", 2),
            (10, "Ana", None, "+584121234567", None)
        ]
        with mock.patch("mysql.connector.connect", return_value=conexion):
            personas = self.modelo.buscar_personas("a", 20)
        consulta = cursor.execute.call_args[0][0]
        self.assertIn("c.estado = 'Activo' OR u.id_usuario IS NOT NULL", consulta)
        self.assertEqual(personas[0]["tipo"], "Usuario")
        self.assertEqual(personas[1], {"id_persona": 10, "nombre": "Ana",
                                       "telefono": "+584121234567", "tipo": "Cliente"})

    def test_buscar_personas_por_telefono(self):
        conexion, cursor = self.conexion_falsa()
        cursor.fetchall.return_value = []
        with mock.patch("mysql.connector.connect", return_value=conexion):
            self.modelo.buscar_personas("+58 412", 20)
        self.assertEqual(cursor.execute.call_args[0][1], ("%58412%", 20))

    def test_guardar_rechaza_cruce_y_no_inserta(self):
        conexion, cursor = self.conexion_falsa()
        cursor.fetchone.side_effect = [("barbero",), (10,), (1,)]
        with mock.patch("mysql.connector.connect", return_value=conexion):
            with self.assertRaises(HorarioOcupadoError):
                self.modelo.guardar_reserva(10, 2, 1, date(2026, 11, 24), time(10, 0), time(10, 30), 1)
        consultas = []
        for llamada in cursor.execute.call_args_list:
            consultas.append(llamada[0][0])
        self.assertIn("FOR UPDATE", consultas[0])
        for consulta in consultas:
            self.assertNotIn("INSERT", consulta)
        conexion.commit.assert_not_called()

    def test_guardar_con_administrador_como_responsable_se_rechaza(self):
        conexion, cursor = self.conexion_falsa()
        cursor.fetchone.side_effect = [("administrador",)]
        with mock.patch("mysql.connector.connect", return_value=conexion):
            with self.assertRaises(ResponsableNoValidoError):
                self.modelo.guardar_reserva(10, 1, 1, date(2026, 11, 24), time(10, 0), time(10, 30), 1)

    def test_base_de_datos_apagada_al_guardar(self):
        falla = mysql.connector.Error("MySQL apagado")
        with mock.patch("mysql.connector.connect", side_effect=falla):
            with self.assertRaises(ConnectionError):
                self.modelo.guardar_reserva(10, 2, 1, date(2026, 11, 24), time(10, 0), time(10, 30), 1)

    def consultas_ejecutadas(self, cursor):
        consultas = []
        for llamada in cursor.execute.call_args_list:
            consultas.append(llamada[0])
        return consultas

    def test_avanzar_confirmadas_finaliza_antes_de_poner_en_proceso(self):
        # Si fuera al revés, una reserva de ayer quedaría "En proceso"
        conexion, cursor = self.conexion_falsa()
        cursor.rowcount = 0
        ahora = datetime(2026, 11, 24, 10, 15)
        with mock.patch("mysql.connector.connect", return_value=conexion):
            self.modelo.avanzar_confirmadas(ahora)
        consultas = self.consultas_ejecutadas(cursor)
        self.assertIn("'Finalizada'", consultas[0][0])
        self.assertIn("'En proceso'", consultas[1][0])
        self.assertEqual(consultas[0][1], (date(2026, 11, 24), ahora))

    def test_confirmar_exige_el_dia_de_la_reserva_y_su_barbero(self):
        conexion, cursor = self.conexion_falsa()
        cursor.rowcount = 1
        with mock.patch("mysql.connector.connect", return_value=conexion):
            self.assertTrue(self.modelo.confirmar_reserva(7, date(2026, 11, 24), 2))
        consulta, parametros = cursor.execute.call_args[0]
        self.assertIn("estado = 'Pendiente'", consulta)
        self.assertIn("fecha = %s", consulta)
        self.assertIn("id_usuario_responsable = %s", consulta)
        self.assertEqual(parametros, (7, date(2026, 11, 24), 2))

    def test_administrador_confirma_sin_filtrar_por_barbero(self):
        conexion, cursor = self.conexion_falsa()
        cursor.rowcount = 0
        with mock.patch("mysql.connector.connect", return_value=conexion):
            self.assertFalse(self.modelo.confirmar_reserva(7, date(2026, 11, 24), None))
        consulta, parametros = cursor.execute.call_args[0]
        self.assertNotIn("id_usuario_responsable", consulta)

    def test_no_asistio_y_cancelada_no_ocupan_la_agenda(self):
        conexion, cursor = self.conexion_falsa()
        cursor.fetchall.return_value = []
        with mock.patch("mysql.connector.connect", return_value=conexion):
            self.modelo.listar_reservas_del_dia(2, date(2026, 11, 24))
        self.assertIn("NOT IN ('Cancelada', 'No asistió')", cursor.execute.call_args[0][0])

    def test_base_de_datos_apagada_al_listar_servicios(self):
        falla = mysql.connector.Error("MySQL apagado")
        with mock.patch("mysql.connector.connect", side_effect=falla):
            with self.assertRaises(ConnectionError):
                self.modelo.listar_servicios_habilitados()


if __name__ == "__main__":
    unittest.main()
