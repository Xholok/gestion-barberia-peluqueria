import unittest
from datetime import date, datetime, time

from controlador.cancelar_reprogramar_controlador import CancelarReprogramarControlador
from pruebas.dobles import VistaCancelarReprogramarFalsa, SesionFalsa, ReservaModeloFalso

AHORA = datetime(2026, 12, 14, 8, 0)
LUNES = date(2026, 12, 14)
MARTES = date(2026, 12, 15)
DOMINGO = date(2026, 12, 20)
LUNES_SIGUIENTE = date(2026, 12, 21)
DAVID = 2
ESTEBAN = 3


def reloj_fijo():
    return AHORA


class PruebasCancelarReprogramarControlador(unittest.TestCase):

    def preparar(self, sesion=None, motivo="El barbero está incapacitado", error=None):
        if sesion is None:
            sesion = SesionFalsa(id_usuario=1, nombre="Administrador", rol="administrador")
        self.vista = VistaCancelarReprogramarFalsa(motivo)
        self.modelo = ReservaModeloFalso()
        self.c1 = self.modelo.agregar_reserva(DAVID, LUNES, time(9, 0), time(10, 0), id_persona=10)
        self.c2 = self.modelo.agregar_reserva(DAVID, MARTES, time(10, 0), time(11, 0), estado="Confirmada")
        self.c3 = self.modelo.agregar_reserva(ESTEBAN, LUNES, time(9, 0), time(10, 0))
        self.c4 = self.modelo.agregar_reserva(DAVID, LUNES, time(14, 0), time(15, 0), estado="Finalizada")
        self.c5 = self.modelo.agregar_reserva(DAVID, LUNES_SIGUIENTE, time(9, 0), time(10, 0))
        self.modelo.error = error
        self.controlador = CancelarReprogramarControlador(self.vista, self.modelo, sesion, reloj_fijo)
        return self.controlador.preparar()

    def ids(self):
        resultado = []
        for cita in self.vista.citas:
            resultado.append(cita["id_reserva"])
        return resultado

    def buscar_semana(self, texto="", responsable=None):
        self.controlador.buscar(texto, LUNES, DOMINGO, responsable)

    # ---------------- Acceso ----------------
    def test_sin_sesion_no_abre(self):
        self.assertFalse(self.preparar(sesion=SesionFalsa(id_usuario=None)))
        self.assertIn("iniciar sesión", self.vista.avisos[0])

    def test_rol_desconocido_no_abre(self):
        self.assertFalse(self.preparar(sesion=SesionFalsa(rol="invitado")))

    # ---------------- Preparar ----------------
    def test_rango_por_defecto_es_la_semana_desde_hoy(self):
        self.preparar()
        self.assertEqual(self.vista.rango, (LUNES, DOMINGO))

    def test_administrador_puede_filtrar_por_barbero(self):
        self.preparar()
        self.assertEqual(len(self.vista.responsables), 2)
        self.assertFalse(self.vista.filtro_oculto)

    def test_barbero_no_ve_el_filtro_de_barbero(self):
        self.preparar(sesion=SesionFalsa(id_usuario=DAVID, rol="barbero"))
        self.assertTrue(self.vista.filtro_oculto)
        self.assertIsNone(self.vista.responsables)

    # ---------------- Buscar ----------------
    def test_administrador_ve_las_activas_de_todos_en_el_rango(self):
        self.preparar()
        self.buscar_semana()
        self.assertEqual(self.ids(), [self.c1, self.c2, self.c3])
        self.assertTrue(self.vista.con_columna_responsable)
        self.assertIn("3 citas activas", self.vista.estado)

    def test_administrador_filtra_la_semana_de_un_barbero(self):
        self.preparar()
        self.buscar_semana(responsable=DAVID)
        self.assertEqual(self.ids(), [self.c1, self.c2])

    def test_barbero_solo_ve_sus_citas_aunque_pida_otro_barbero(self):
        self.preparar(sesion=SesionFalsa(id_usuario=DAVID, rol="barbero"))
        self.buscar_semana(responsable=ESTEBAN)
        self.assertEqual(self.ids(), [self.c1, self.c2])
        self.assertFalse(self.vista.con_columna_responsable)

    def test_el_texto_llega_al_modelo(self):
        self.preparar()
        self.buscar_semana(texto="ana")
        self.assertEqual(self.modelo.consultas_citas[-1][0], "ana")

    def test_datos_que_se_muestran(self):
        self.preparar()
        self.buscar_semana()
        cita = self.vista.citas[0]
        self.assertEqual(cita["fecha"], "lun 14/12/2026")
        self.assertEqual(cita["hora"], "9:00 a. m. a 10:00 a. m.")
        self.assertEqual(cita["telefono"], "+57 300 1234567")
        self.assertEqual(cita["responsable"], "Ivan David Romero")

    def test_sin_resultados(self):
        self.preparar()
        self.controlador.buscar("", date(2026, 12, 1), date(2026, 12, 2), None)
        self.assertEqual(self.vista.citas, [])
        self.assertIn("No hay citas", self.vista.estado)

    def test_fecha_desde_posterior_a_hasta(self):
        self.preparar()
        self.controlador.buscar("", DOMINGO, LUNES, None)
        self.assertEqual(self.vista.citas, [])
        self.assertIn("no puede ser posterior", self.vista.estado)

    def test_rango_demasiado_largo(self):
        self.preparar()
        self.controlador.buscar("", LUNES, date(2027, 3, 1), None)
        self.assertIn("máximo 62 días", self.vista.estado)
        self.assertEqual(self.modelo.consultas_citas, [])

    def test_mysql_apagado_al_buscar(self):
        self.preparar(error=ConnectionError())
        self.buscar_semana()
        self.assertEqual(self.vista.citas, [])
        self.assertIn("MySQL", self.vista.estado)

    def test_refrescar_repite_la_ultima_busqueda(self):
        self.preparar()
        self.buscar_semana(responsable=DAVID)
        self.controlador.refrescar()
        self.assertEqual(len(self.modelo.consultas_citas), 2)
        self.assertEqual(self.modelo.consultas_citas[-1][3], DAVID)

    # ---------------- Cancelar ----------------
    def test_cancela_varias_con_motivo_y_libera_horarios(self):
        self.preparar()
        self.buscar_semana()
        self.controlador.cancelar_seleccionadas([self.c1, self.c2])
        self.assertEqual(self.vista.motivo_pedido_para, 2)
        self.assertEqual(self.modelo.estado_de(self.c1), "Cancelada")
        self.assertEqual(self.modelo.estado_de(self.c2), "Cancelada")
        self.assertEqual(self.modelo.reservas[self.c1 - 1]["motivo"], "El barbero está incapacitado")
        self.assertEqual(self.modelo.reservas[self.c1 - 1]["cancelada_por"], 1)
        self.assertIn("Se cancelaron 2 citas", self.vista.avisos[-1])
        self.assertEqual(self.ids(), [self.c3])

    def test_sin_marcar_ninguna(self):
        self.preparar()
        self.controlador.cancelar_seleccionadas([])
        self.assertIn("Marque primero", self.vista.avisos[-1])
        self.assertIsNone(self.vista.motivo_pedido_para)

    def test_si_cierra_el_dialogo_no_cancela_nada(self):
        self.preparar(motivo=None)
        self.controlador.cancelar_seleccionadas([self.c1])
        self.assertEqual(self.modelo.estado_de(self.c1), "Pendiente")
        self.assertEqual(self.vista.avisos, [])

    def test_motivo_vacio_o_muy_corto(self):
        self.preparar(motivo="   no ")
        self.controlador.cancelar_seleccionadas([self.c1])
        self.assertEqual(self.modelo.estado_de(self.c1), "Pendiente")
        self.assertIn("mínimo 5", self.vista.avisos[-1])

    def test_motivo_muy_largo(self):
        self.preparar(motivo="x" * 201)
        self.controlador.cancelar_seleccionadas([self.c1])
        self.assertEqual(self.modelo.estado_de(self.c1), "Pendiente")
        self.assertIn("máximo 200", self.vista.avisos[-1])

    def test_motivo_se_guarda_sin_espacios_de_mas(self):
        self.preparar(motivo="  Viaje   imprevisto  ")
        self.controlador.cancelar_seleccionadas([self.c1])
        self.assertEqual(self.modelo.reservas[self.c1 - 1]["motivo"], "Viaje imprevisto")

    def test_barbero_no_puede_cancelar_citas_de_otro(self):
        self.preparar(sesion=SesionFalsa(id_usuario=DAVID, rol="barbero"))
        self.controlador.cancelar_seleccionadas([self.c1, self.c3])
        self.assertEqual(self.modelo.estado_de(self.c1), "Cancelada")
        self.assertEqual(self.modelo.estado_de(self.c3), "Pendiente")
        self.assertIn("1 cita no se pudo cancelar", self.vista.avisos[-1])

    def test_cita_que_ya_cambio_de_estado(self):
        self.preparar()
        self.controlador.cancelar_seleccionadas([self.c4])
        self.assertEqual(self.modelo.estado_de(self.c4), "Finalizada")
        self.assertIn("No se canceló ninguna", self.vista.avisos[-1])

    def test_mysql_apagado_al_cancelar(self):
        self.preparar()
        self.modelo.error = ConnectionError()
        self.controlador.cancelar_seleccionadas([self.c1])
        self.assertIn("No se canceló ninguna cita", self.vista.avisos[-1])

    # ---------------- Reprogramar y volver ----------------
    def test_reprogramar_una_abre_la_pantalla(self):
        self.preparar()
        self.controlador.reprogramar_seleccionada([self.c2])
        self.assertEqual(self.vista.reprogramar_abierta, self.c2)

    def test_reprogramar_pide_una_sola(self):
        self.preparar()
        self.controlador.reprogramar_seleccionada([self.c1, self.c2])
        self.assertIsNone(self.vista.reprogramar_abierta)
        self.assertIn("una sola cita", self.vista.avisos[-1])

    def test_volver(self):
        self.preparar()
        self.controlador.volver()
        self.assertTrue(self.vista.volvio)


if __name__ == "__main__":
    unittest.main()
