import unittest

from controlador.validacion_telefono import ValidadorTelefono


class PruebasValidadorTelefono(unittest.TestCase):

    def setUp(self):
        self.validador = ValidadorTelefono()

    def test_lista_de_paises_trae_nombre_con_prefijo_y_codigo(self):
        paises = self.validador.obtener_paises()
        self.assertEqual(paises[0], {"nombre": "Colombia (+57)", "codigo": "CO"})
        codigos = []
        for pais in paises:
            codigos.append(pais["codigo"])
        self.assertIn("VE", codigos)
        self.assertIn("ES", codigos)

    def test_celular_colombiano_valido(self):
        resultado = self.validador.normalizar("CO", "3001234567")
        self.assertEqual(resultado, {"telefono": "+573001234567", "mensaje": ""})

    def test_acepta_espacios_guiones_y_parentesis(self):
        resultado = self.validador.normalizar("CO", "(300) 123-4567")
        self.assertEqual(resultado["telefono"], "+573001234567")

    def test_celular_espanol_valido(self):
        resultado = self.validador.normalizar("ES", "612 345 678")
        self.assertEqual(resultado["telefono"], "+34612345678")

    def test_numero_vacio(self):
        resultado = self.validador.normalizar("CO", "   ")
        self.assertIsNone(resultado["telefono"])
        self.assertEqual(resultado["mensaje"], "El teléfono es obligatorio.")

    def test_numero_con_signo_mas_se_rechaza(self):
        # El prefijo se elige en la lista de países, no se escribe
        resultado = self.validador.normalizar("CO", "+573001234567")
        self.assertEqual(resultado["mensaje"], "El teléfono solo puede tener números.")

    def test_pais_que_no_esta_en_la_lista(self):
        resultado = self.validador.normalizar("BR", "11912345678")
        self.assertEqual(resultado["mensaje"], "Elija el país del teléfono.")

    def test_numero_invalido_para_el_pais(self):
        resultado = self.validador.normalizar("CO", "12345")
        self.assertEqual(resultado["mensaje"], "El número no es un teléfono válido de Colombia.")

    def test_formatear_para_mostrar(self):
        self.assertEqual(self.validador.formatear("+573001234567"), "+57 300 1234567")

    def test_formatear_texto_raro_lo_devuelve_igual(self):
        self.assertEqual(self.validador.formatear("abc"), "abc")

    def test_separar_en_pais_y_numero(self):
        self.assertEqual(
            self.validador.separar("+584121234567"),
            {"codigo_pais": "VE", "numero": "4121234567"}
        )

    def test_separar_y_volver_a_normalizar_da_lo_mismo(self):
        partes = self.validador.separar("+573157778899")
        resultado = self.validador.normalizar(partes["codigo_pais"], partes["numero"])
        self.assertEqual(resultado["telefono"], "+573157778899")


if __name__ == "__main__":
    unittest.main()
