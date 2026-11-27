import unittest

from controlador.modificar_cliente_controlador import ModificarClienteControlador
from modelo.cliente_modelo import TelefonoRepetidoError
from pruebas.dobles import VistaFalsa, SesionFalsa, ClienteModeloFalso, crear_cliente_completo


class PruebasModificarClienteControlador(unittest.TestCase):

    def preparar(self, telefonos=None, error_al_buscar=None, error_al_guardar=None,
                 sesion=None, respuesta_confirmar=True, clientes=None):
        if clientes is None:
            clientes = {1: crear_cliente_completo(1, telefono="+573157778899", id_persona=101)}
        self.vista = VistaFalsa(respuesta_confirmar)
        self.modelo = ClienteModeloFalso(
            telefonos, error_al_buscar, error_al_guardar, clientes=clientes
        )
        if sesion is None:
            sesion = SesionFalsa()
        self.controlador = ModificarClienteControlador(self.vista, self.modelo, sesion)

    def guardar(self, nombre="Pedro Ramírez", codigo_pais="CO", numero="3157778899",
                usa_whatsapp=True, observaciones="Corte bajo"):
        self.controlador.guardar_cambios(nombre, codigo_pais, numero, usa_whatsapp, observaciones)

    # ---------------- Cargar ----------------
    def test_cargar_llena_el_formulario_con_pais_y_numero_separados(self):
        self.preparar()
        self.assertTrue(self.controlador.cargar_cliente(1))
        self.assertEqual(self.vista.pais_elegido, "CO")
        self.assertEqual(self.vista.cliente_mostrado["numero"], "3157778899")
        self.assertEqual(self.vista.cliente_mostrado["codigo"], "CL-0001")

    def test_cargar_cliente_que_no_existe(self):
        self.preparar()
        self.assertFalse(self.controlador.cargar_cliente(99))
        self.assertIn("ya no existe", self.vista.error_general)

    def test_cargar_con_base_de_datos_apagada(self):
        self.preparar(error_al_buscar=ConnectionError())
        self.assertFalse(self.controlador.cargar_cliente(1))
        self.assertIn("No se pudo conectar", self.vista.error_general)

    # ---------------- Guardar ----------------
    def test_guardar_sin_cliente_cargado(self):
        self.preparar()
        self.guardar()
        self.assertIn("No hay un cliente", self.vista.error_general)

    def test_guardar_sin_sesion(self):
        self.preparar(sesion=SesionFalsa(id_usuario=None))
        self.controlador.cargar_cliente(1)
        self.guardar()
        self.assertIn("iniciar sesión", self.vista.error_general)
        self.assertEqual(self.modelo.actualizados, [])

    def test_guardar_cambios_correctos(self):
        self.preparar()
        self.controlador.cargar_cliente(1)
        self.guardar(nombre="  Pedro   Ramírez Soto ", codigo_pais="VE", numero="4121234567",
                     usa_whatsapp=False, observaciones="  ")
        cambio = self.modelo.actualizados[0]
        self.assertEqual(cambio["nombre"], "Pedro Ramírez Soto")
        self.assertEqual(cambio["telefono"], "+584121234567")
        self.assertFalse(cambio["usa_whatsapp"])
        self.assertIsNone(cambio["observaciones"])
        self.assertIn("se guardaron", self.vista.exito)
        self.assertIn("volver_a_lista", self.vista.acciones)

    def test_conservar_su_propio_telefono_no_es_repetido(self):
        mismo = {"+573157778899": {"id_persona": 101, "nombre": "Pedro Ramírez",
                                   "es_cliente": True, "es_usuario": False}}
        self.preparar(telefonos=mismo)
        self.controlador.cargar_cliente(1)
        self.guardar()
        self.assertIsNone(self.vista.errores)
        self.assertEqual(len(self.modelo.actualizados), 1)

    def test_telefono_de_otro_cliente(self):
        otro = {"+573001112233": {"id_persona": 300, "nombre": "Carlos Gómez",
                                  "es_cliente": True, "es_usuario": False}}
        self.preparar(telefonos=otro)
        self.controlador.cargar_cliente(1)
        self.guardar(numero="3001112233")
        self.assertIn("Carlos Gómez", self.vista.errores["telefono"])
        self.assertEqual(self.modelo.actualizados, [])

    def test_telefono_de_un_usuario(self):
        usuario = {"+573001112233": {"id_persona": 2, "nombre": "Ivan David",
                                     "es_cliente": False, "es_usuario": True}}
        self.preparar(telefonos=usuario)
        self.controlador.cargar_cliente(1)
        self.guardar(numero="3001112233")
        self.assertIn("usuario del sistema", self.vista.errores["telefono"])

    def test_datos_invalidos_muestra_todos_los_errores(self):
        self.preparar()
        self.controlador.cargar_cliente(1)
        self.guardar(nombre="", numero="12", observaciones="x" * 201)
        self.assertEqual(set(self.vista.errores.keys()), {"nombre", "telefono", "observaciones"})
        self.assertEqual(self.modelo.actualizados, [])

    def test_otro_usuario_tomo_el_telefono_justo_antes(self):
        self.preparar(error_al_guardar=TelefonoRepetidoError())
        self.controlador.cargar_cliente(1)
        self.guardar()
        self.assertIn("acaba de ser registrado", self.vista.errores["telefono"])

    def test_cliente_borrado_mientras_se_modificaba(self):
        self.preparar()
        self.controlador.cargar_cliente(1)
        del self.modelo.clientes[1]
        self.guardar()
        self.assertIn("ya no existe", self.vista.error_general)

    def test_base_de_datos_apagada_al_guardar(self):
        self.preparar(error_al_guardar=ConnectionError())
        self.controlador.cargar_cliente(1)
        self.guardar()
        self.assertIn("No se pudieron guardar", self.vista.error_general)

    # ---------------- Cancelar ----------------
    def test_cancelar_sin_cambios_vuelve_sin_preguntar(self):
        self.preparar()
        self.controlador.cancelar(False)
        self.assertEqual(self.vista.acciones, ["volver_a_lista"])

    def test_cancelar_con_cambios_y_no_acepta(self):
        self.preparar(respuesta_confirmar=False)
        self.controlador.cancelar(True)
        self.assertEqual(self.vista.acciones, ["confirmar_descartar"])


if __name__ == "__main__":
    unittest.main()
