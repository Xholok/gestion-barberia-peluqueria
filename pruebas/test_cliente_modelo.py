import unittest
from unittest import mock

import mysql.connector

from modelo.cliente_modelo import ClienteModelo


class PruebasClienteModelo(unittest.TestCase):

    def setUp(self):
        self.modelo = ClienteModelo()

    def test_codigo_con_cuatro_digitos(self):
        self.assertEqual(self.modelo.generar_codigo(1), "CL-0001")
        self.assertEqual(self.modelo.generar_codigo(25), "CL-0025")
        self.assertEqual(self.modelo.generar_codigo(9999), "CL-9999")

    def test_codigo_mayor_a_9999_no_se_corta(self):
        self.assertEqual(self.modelo.generar_codigo(12345), "CL-12345")

    def test_base_de_datos_apagada_al_buscar(self):
        falla = mysql.connector.Error("MySQL apagado")
        with mock.patch("mysql.connector.connect", side_effect=falla):
            with self.assertRaises(ConnectionError):
                self.modelo.buscar_por_telefono("+573157778899")

    def test_base_de_datos_apagada_al_guardar(self):
        falla = mysql.connector.Error("MySQL apagado")
        with mock.patch("mysql.connector.connect", side_effect=falla):
            with self.assertRaises(ConnectionError):
                self.modelo.guardar_cliente("Pedro", "+573157778899", True, None, True, 1)

    def consultar_con_mock(self, filas, texto, incluir_inactivos=False):
        """Ejecuta listar_clientes con una conexión falsa y devuelve (consulta, parámetros, clientes)."""
        conexion = mock.MagicMock()
        cursor = conexion.cursor.return_value
        cursor.fetchall.return_value = filas
        with mock.patch("mysql.connector.connect", return_value=conexion):
            clientes = self.modelo.listar_clientes(texto, 50, incluir_inactivos)
        consulta, parametros = cursor.execute.call_args[0]
        return consulta, parametros, clientes

    def test_busqueda_escapa_porcentaje_y_guion_bajo(self):
        consulta, parametros, _ = self.consultar_con_mock([], " 50%_ ")
        self.assertEqual(parametros, ("50\\%\\_%", "% 50\\%\\_%", 50))

    def test_busqueda_por_numeros_ignora_espacios_y_prefijo(self):
        consulta, parametros, _ = self.consultar_con_mock([], "+58 412")
        self.assertIn("p.telefono LIKE", consulta)
        self.assertEqual(parametros, ("%58412%", 50))

    def test_por_defecto_solo_trae_activos(self):
        consulta, _, _ = self.consultar_con_mock([], "")
        self.assertIn("c.estado = 'Activo'", consulta)

    def test_incluir_inactivos_no_filtra_por_estado(self):
        consulta, _, _ = self.consultar_con_mock([], "", incluir_inactivos=True)
        self.assertNotIn("c.estado = 'Activo'", consulta)

    def test_lista_une_nombres_y_apellidos(self):
        filas = [(3, "Ivan", "David", "+573103356105", "Activo"),
                 (4, "Ana", None, "+573001110001", "Inactivo")]
        _, _, clientes = self.consultar_con_mock(filas, "", True)
        self.assertEqual(clientes[0], {"id_cliente": 3, "nombre": "Ivan David",
                                       "telefono": "+573103356105", "estado": "Activo"})
        self.assertEqual(clientes[1]["nombre"], "Ana")

    def test_estado_no_valido_se_rechaza(self):
        with self.assertRaises(ValueError):
            self.modelo.cambiar_estado(1, "Borrado")

    def test_base_de_datos_apagada_al_eliminar(self):
        falla = mysql.connector.Error("MySQL apagado")
        with mock.patch("mysql.connector.connect", side_effect=falla):
            with self.assertRaises(ConnectionError):
                self.modelo.eliminar_definitivamente(1)

    def test_base_de_datos_apagada_al_listar(self):
        falla = mysql.connector.Error("MySQL apagado")
        with mock.patch("mysql.connector.connect", side_effect=falla):
            with self.assertRaises(ConnectionError):
                self.modelo.listar_clientes("", 50)


if __name__ == "__main__":
    unittest.main()
