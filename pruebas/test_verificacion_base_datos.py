import unittest
from unittest import mock

import mysql.connector

from modelo.verificacion_base_datos import VerificacionBaseDatos


class PruebasVerificacionBaseDatos(unittest.TestCase):
    """
    Revisa que el programa detecte una base de datos sin actualizar
    (por ejemplo, la columna teléfono de 10 caracteres que cortaba los números).
    """

    def revisar_con(self, respuestas):
        """
        respuestas: lo que devuelve la base de datos a cada consulta, en orden:
        largo del teléfono, si existe la tabla reserva, si existe version_bd
        y (solo si existe) el número de versión.
        """
        conexion = mock.MagicMock()
        cursor = conexion.cursor.return_value
        filas = []
        for respuesta in respuestas:
            filas.append((respuesta,))
        cursor.fetchone.side_effect = filas
        with mock.patch("mysql.connector.connect", return_value=conexion):
            return VerificacionBaseDatos().revisar_actualizaciones_pendientes()

    def scripts(self, pendientes):
        nombres = []
        for pendiente in pendientes:
            nombres.append(pendiente["script"])
        return nombres

    def test_base_al_dia(self):
        self.assertEqual(self.revisar_con([16, 1, 1, 6]), [])

    def test_telefono_de_10_caracteres_pide_la_actualizacion_01(self):
        pendientes = self.revisar_con([10, 1, 1, 6])
        self.assertEqual(self.scripts(pendientes), ["bd/actualizacion_01_telefono_internacional.sql"])
        self.assertIn("10 caracteres", pendientes[0]["motivo"])

    def test_sin_tablas_de_reservas_pide_de_la_02_a_la_06(self):
        pendientes = self.revisar_con([16, 0, 0])
        self.assertEqual(self.scripts(pendientes), [
            "bd/actualizacion_02_reservas.sql",
            "bd/actualizacion_03_horarios_y_duraciones.sql",
            "bd/actualizacion_04_horario_9_a_9.sql",
            "bd/actualizacion_05_estados_automaticos.sql",
            "bd/actualizacion_06_cancelar_reprogramar.sql"
        ])

    def test_sin_tabla_de_version_pide_de_la_03_a_la_06(self):
        pendientes = self.revisar_con([16, 1, 0])
        self.assertEqual(len(pendientes), 4)
        self.assertIn("03", pendientes[0]["script"])

    def test_version_3_pide_de_la_04_a_la_06(self):
        pendientes = self.revisar_con([16, 1, 1, 3])
        self.assertEqual(self.scripts(pendientes), [
            "bd/actualizacion_04_horario_9_a_9.sql",
            "bd/actualizacion_05_estados_automaticos.sql",
            "bd/actualizacion_06_cancelar_reprogramar.sql"
        ])

    def test_version_5_pide_solo_la_06(self):
        pendientes = self.revisar_con([16, 1, 1, 5])
        self.assertEqual(self.scripts(pendientes), ["bd/actualizacion_06_cancelar_reprogramar.sql"])

    def test_base_vieja_pide_las_seis_en_orden(self):
        pendientes = self.revisar_con([10, 0, 0])
        self.assertEqual(len(pendientes), 6)
        for posicion in range(6):
            self.assertIn("0" + str(posicion + 1), pendientes[posicion]["script"])

    def test_mysql_apagado(self):
        falla = mysql.connector.Error("MySQL apagado")
        with mock.patch("mysql.connector.connect", side_effect=falla):
            with self.assertRaises(ConnectionError):
                VerificacionBaseDatos().revisar_actualizaciones_pendientes()


if __name__ == "__main__":
    unittest.main()
