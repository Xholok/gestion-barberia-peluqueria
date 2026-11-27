import unittest

from controlador.consulta_clientes_controlador import ConsultaClientesControlador, LIMITE_RESULTADOS
from modelo.cliente_modelo import ClienteConReservasError
from pruebas.dobles import VistaFalsa, SesionFalsa, ClienteModeloFalso, crear_cliente_completo

CLIENTES = [
    {"id_cliente": 1, "nombre": "José Pérez", "telefono": "+573001110001", "estado": "Activo"},
    {"id_cliente": 2, "nombre": "Juliana Ríos", "telefono": "+584121234567", "estado": "Activo"}
]


class PruebasConsultaClientesControlador(unittest.TestCase):

    def preparar(self, lista=None, error=None, rol="barbero", respuesta_eliminacion=None,
                 respuesta_confirmar=True, error_al_eliminar=None, sesion=None):
        if lista is None:
            lista = CLIENTES
        clientes = {
            1: crear_cliente_completo(1, "José Pérez", "+573001110001"),
            2: crear_cliente_completo(2, "Juliana Ríos", "+584121234567", observaciones="")
        }
        self.vista = VistaFalsa(respuesta_confirmar, respuesta_eliminacion)
        self.modelo = ClienteModeloFalso(
            lista=lista, error_al_buscar=error, clientes=clientes,
            error_al_eliminar=error_al_eliminar
        )
        if sesion is None:
            sesion = SesionFalsa(rol=rol)
        self.controlador = ConsultaClientesControlador(self.vista, self.modelo, sesion)

    # ---------------- Búsqueda ----------------
    def test_al_abrir_muestra_los_recientes_activos(self):
        self.preparar()
        self.controlador.mostrar_recientes()
        self.assertEqual(self.modelo.busquedas, [("", LIMITE_RESULTADOS, False)])
        self.assertEqual(len(self.vista.clientes_mostrados), 2)
        self.assertIn("más recientemente", self.vista.estado)

    def test_los_telefonos_se_muestran_con_formato(self):
        self.preparar()
        self.controlador.mostrar_recientes()
        self.assertEqual(self.vista.clientes_mostrados[0]["telefono"], "+57 300 1110001")
        self.assertEqual(self.vista.clientes_mostrados[1]["telefono"], "+58 412-1234567")

    def test_sin_clientes_registrados(self):
        self.preparar([])
        self.controlador.mostrar_recientes()
        self.assertEqual(self.vista.estado, "Aún no hay clientes registrados.")

    def test_busqueda_quita_espacios_y_cuenta_resultados(self):
        self.preparar()
        self.controlador.buscar("  j ", False)
        self.assertEqual(self.modelo.busquedas[0][0], "j")
        self.assertEqual(self.vista.estado, "2 clientes encontrados para «j».")

    def test_busqueda_incluyendo_inactivos(self):
        self.preparar()
        self.controlador.buscar("j", True)
        self.assertTrue(self.modelo.busquedas[0][2])

    def test_busqueda_con_un_resultado(self):
        self.preparar(CLIENTES[:1])
        self.controlador.buscar("jose", False)
        self.assertEqual(self.vista.estado, "1 cliente encontrado para «jose».")

    def test_busqueda_sin_resultados(self):
        self.preparar([])
        self.controlador.buscar("zzz", False)
        self.assertEqual(self.vista.clientes_mostrados, [])
        self.assertEqual(self.vista.estado, "No se encontraron clientes para «zzz».")

    def test_busqueda_que_llega_al_limite_sugiere_afinar(self):
        muchos = []
        for numero in range(LIMITE_RESULTADOS + 5):
            muchos.append({"id_cliente": numero, "nombre": "Cliente",
                           "telefono": "+573000000000", "estado": "Activo"})
        self.preparar(muchos)
        self.controlador.buscar("c", False)
        self.assertEqual(len(self.vista.clientes_mostrados), LIMITE_RESULTADOS)
        self.assertIn("afinar", self.vista.estado)

    def test_base_de_datos_apagada(self):
        self.preparar(error=ConnectionError())
        self.controlador.buscar("j", False)
        self.assertEqual(self.vista.clientes_mostrados, [])
        self.assertIn("No se pudo conectar", self.vista.estado)

    # ---------------- Detalle ----------------
    def test_elegir_cliente_muestra_su_detalle(self):
        self.preparar()
        self.controlador.seleccionar_cliente(1)
        detalle = self.vista.detalle
        self.assertEqual(detalle["nombre"], "José Pérez")
        self.assertEqual(detalle["telefono"], "+57 300 1110001")
        self.assertEqual(detalle["whatsapp"], "Sí")
        self.assertEqual(detalle["fecha_registro"], "04/11/2026 10:30")
        self.assertEqual(detalle["registrado_por"], "Juan Pérez")
        self.assertTrue(detalle["activo"])

    def test_detalle_sin_observaciones(self):
        self.preparar()
        self.controlador.seleccionar_cliente(2)
        self.assertEqual(self.vista.detalle["observaciones"], "Sin observaciones.")

    def test_elegir_cliente_que_ya_no_existe(self):
        self.preparar()
        self.controlador.seleccionar_cliente(99)
        self.assertIsNone(self.vista.detalle)
        self.assertIn("ya no existe", self.vista.avisos[0])

    # ---------------- Modificar ----------------
    def test_modificar_sin_elegir_cliente(self):
        self.preparar()
        self.controlador.modificar_seleccionado()
        self.assertIn("Primero elija", self.vista.avisos[0])

    def test_modificar_abre_el_formulario_del_elegido(self):
        self.preparar()
        self.controlador.seleccionar_cliente(2)
        self.controlador.modificar_seleccionado()
        self.assertIn(("abrir_modificar", 2), self.vista.acciones)

    def test_modificar_sin_sesion(self):
        self.preparar(sesion=SesionFalsa(id_usuario=None))
        self.controlador.seleccionar_cliente(2)
        self.controlador.modificar_seleccionado()
        self.assertIn("iniciar sesión", self.vista.avisos[0])

    # ---------------- Eliminar ----------------
    def test_barbero_solo_puede_desactivar(self):
        self.preparar(rol="barbero", respuesta_eliminacion="desactivar")
        self.controlador.seleccionar_cliente(1)
        self.controlador.eliminar_seleccionado()
        self.assertEqual(self.vista.pregunta_eliminacion, ("José Pérez", False))
        self.assertEqual(self.modelo.cambios_estado, [(1, "Inactivo")])
        self.assertIn("quedó inactivo", self.vista.avisos[0])

    def test_barbero_no_puede_eliminar_definitivamente(self):
        self.preparar(rol="barbero", respuesta_eliminacion="definitivo")
        self.controlador.seleccionar_cliente(1)
        self.controlador.eliminar_seleccionado()
        self.assertEqual(self.modelo.eliminados, [])
        self.assertIn("Solo el administrador", self.vista.avisos[0])

    def test_cancelar_eliminacion_no_cambia_nada(self):
        self.preparar(rol="administrador", respuesta_eliminacion=None)
        self.controlador.seleccionar_cliente(1)
        self.controlador.eliminar_seleccionado()
        self.assertEqual(self.modelo.cambios_estado, [])
        self.assertEqual(self.modelo.eliminados, [])

    def test_administrador_elimina_definitivamente_con_confirmacion(self):
        self.preparar(rol="administrador", respuesta_eliminacion="definitivo")
        self.controlador.seleccionar_cliente(1)
        self.controlador.eliminar_seleccionado()
        self.assertEqual(self.vista.pregunta_eliminacion, ("José Pérez", True))
        self.assertIn("confirmar_eliminacion_definitiva", self.vista.acciones)
        self.assertEqual(self.modelo.eliminados, [1])
        self.assertIsNone(self.vista.detalle)
        self.assertIn("se eliminaron", self.vista.avisos[0])

    def test_administrador_no_confirma_la_segunda_pregunta(self):
        self.preparar(rol="administrador", respuesta_eliminacion="definitivo",
                      respuesta_confirmar=False)
        self.controlador.seleccionar_cliente(1)
        self.controlador.eliminar_seleccionado()
        self.assertEqual(self.modelo.eliminados, [])

    def test_no_se_puede_eliminar_si_tiene_reservas(self):
        self.preparar(rol="administrador", respuesta_eliminacion="definitivo",
                      error_al_eliminar=ClienteConReservasError())
        self.controlador.seleccionar_cliente(1)
        self.controlador.eliminar_seleccionado()
        self.assertIn("Puede desactivarlo", self.vista.avisos[0])

    def test_reactivar_cliente_inactivo(self):
        self.preparar()
        self.modelo.clientes[1]["estado"] = "Inactivo"
        self.controlador.seleccionar_cliente(1)
        self.assertFalse(self.vista.detalle["activo"])
        self.controlador.reactivar_seleccionado()
        self.assertEqual(self.modelo.cambios_estado, [(1, "Activo")])
        self.assertTrue(self.vista.detalle["activo"])

    def test_volver(self):
        self.preparar()
        self.controlador.volver()
        self.assertEqual(self.vista.acciones, ["volver_a_gestion"])


if __name__ == "__main__":
    unittest.main()
