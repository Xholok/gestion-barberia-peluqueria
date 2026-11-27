import unittest
from datetime import date, datetime, time

from controlador.panel_principal_controlador import PanelPrincipalControlador
from pruebas.dobles import VistaFalsa, SesionFalsa, ReservaModeloFalso, ActualizadorFalso

HOY = date(2026, 11, 4)
MANANA = date(2026, 11, 5)
IVAN = 2
ESTEBAN = 3


def reloj_fijo():
    return datetime(2026, 11, 4, 9, 30)


class PruebasPanelPrincipalControlador(unittest.TestCase):

    def preparar(self, sesion=None, error=None, error_actualizador=None):
        if sesion is None:
            sesion = SesionFalsa(id_usuario=1, nombre="Ana López", rol="administrador")
        self.vista = VistaFalsa()
        self.modelo = ReservaModeloFalso(error=error)
        self.actualizador = ActualizadorFalso(error_actualizador)
        self.controlador = PanelPrincipalControlador(
            self.vista, sesion, self.modelo, self.actualizador, reloj_fijo
        )

    def agregar(self, responsable, inicio, fin, estado="Pendiente", fecha=HOY):
        return self.modelo.agregar_reserva(responsable, fecha, inicio, fin, estado=estado)

    # ---------------- Datos del panel ----------------
    def test_muestra_usuario_rol_y_fecha_en_espanol(self):
        self.preparar()
        self.controlador.mostrar_panel()
        self.assertIn(("mostrar_usuario", "Ana López", "administrador"), self.vista.acciones)
        self.assertIn(("mostrar_fecha", "Miércoles, 4 de noviembre de 2026"), self.vista.acciones)

    def test_al_pasar_la_medianoche_cambian_la_fecha_y_los_turnos(self):
        momento = {"ahora": datetime(2026, 11, 4, 23, 59)}

        def reloj():
            return momento["ahora"]

        self.vista = VistaFalsa()
        self.modelo = ReservaModeloFalso()
        self.modelo.agregar_reserva(IVAN, MANANA, time(9, 0), time(10, 0))
        controlador = PanelPrincipalControlador(
            self.vista, SesionFalsa(rol="administrador"), self.modelo, ActualizadorFalso(), reloj
        )
        controlador.mostrar_panel()
        self.assertEqual(self.vista.turnos, [])
        momento["ahora"] = datetime(2026, 11, 5, 0, 0)
        controlador.mostrar_turnos_del_dia()
        self.assertIn(("mostrar_fecha", "Jueves, 5 de noviembre de 2026"), self.vista.acciones)
        self.assertEqual(len(self.vista.turnos), 1)

    def test_botones_de_modulos(self):
        self.preparar()
        self.controlador.abrir_modulo_clientes()
        self.controlador.abrir_modulo_reservas()
        self.assertEqual(self.vista.acciones, ["abrir_gestion_clientes", "abrir_gestion_reservas"])

    # ---------------- Agenda del día ----------------
    def test_antes_de_mostrar_pone_al_dia_los_estados(self):
        self.preparar()
        self.controlador.mostrar_panel()
        self.assertEqual(self.actualizador.llamadas, 1)

    def test_sin_turnos(self):
        self.preparar()
        self.controlador.mostrar_turnos_del_dia()
        self.assertEqual(self.vista.turnos, [])
        self.assertEqual(self.vista.mensaje_turnos, "Aún no hay turnos para hoy.")

    def test_barbero_ve_solo_sus_turnos_de_hoy(self):
        self.preparar(sesion=SesionFalsa(id_usuario=IVAN, rol="barbero"))
        self.agregar(IVAN, time(10, 0), time(11, 0))
        self.agregar(ESTEBAN, time(10, 0), time(11, 0))
        self.agregar(IVAN, time(10, 0), time(11, 0), fecha=MANANA)
        self.controlador.mostrar_turnos_del_dia()
        self.assertEqual(len(self.vista.turnos), 1)
        self.assertEqual(self.vista.turnos[0]["hora"], "10:00 a. m. a 11:00 a. m.")
        self.assertEqual(self.vista.turnos[0]["detalle"], "Servicio 1")

    def test_administrador_ve_los_turnos_de_todos_con_su_barbero(self):
        self.preparar()
        self.agregar(IVAN, time(10, 0), time(11, 0))
        self.agregar(ESTEBAN, time(9, 0), time(10, 0))
        self.controlador.mostrar_turnos_del_dia()
        self.assertEqual(len(self.vista.turnos), 2)
        self.assertEqual(self.vista.turnos[0]["detalle"], "Servicio 1 · Juan Esteban Montoya")

    def test_solo_las_pendientes_se_pueden_confirmar(self):
        self.preparar()
        self.agregar(IVAN, time(9, 0), time(10, 0), "Confirmada")
        self.agregar(IVAN, time(11, 0), time(12, 0), "Pendiente")
        self.agregar(IVAN, time(14, 0), time(15, 0), "No asistió")
        self.controlador.mostrar_turnos_del_dia()
        permitidos = []
        for turno in self.vista.turnos:
            permitidos.append((turno["estado"], turno["se_puede_confirmar"]))
        self.assertEqual(permitidos, [("Confirmada", False), ("Pendiente", True), ("No asistió", False)])
        self.assertEqual(self.vista.resumen_turnos, "3 turnos · 1 por confirmar")

    def test_base_de_datos_apagada(self):
        self.preparar(error_actualizador=ConnectionError())
        self.controlador.mostrar_turnos_del_dia()
        self.assertEqual(self.vista.turnos, [])
        self.assertIn("No se pudo conectar", self.vista.mensaje_turnos)

    # ---------------- Confirmar ----------------
    def test_confirmar_una_pendiente_de_hoy(self):
        self.preparar(sesion=SesionFalsa(id_usuario=IVAN, rol="barbero"))
        reserva = self.agregar(IVAN, time(11, 0), time(12, 0))
        self.controlador.confirmar_turno(reserva)
        self.assertEqual(self.modelo.estado_de(reserva), "Confirmada")
        self.assertEqual(self.vista.avisos, [])
        self.assertEqual(self.vista.turnos[0]["estado"], "Confirmada")

    def test_confirmar_pone_al_dia_los_estados_antes(self):
        self.preparar()
        reserva = self.agregar(IVAN, time(11, 0), time(12, 0))
        self.controlador.confirmar_turno(reserva)
        self.assertGreaterEqual(self.actualizador.llamadas, 1)

    def test_no_se_confirma_una_reserva_de_otro_dia(self):
        self.preparar()
        reserva = self.agregar(IVAN, time(11, 0), time(12, 0), fecha=MANANA)
        self.controlador.confirmar_turno(reserva)
        self.assertEqual(self.modelo.estado_de(reserva), "Pendiente")
        self.assertIn("No se pudo confirmar", self.vista.avisos[0])

    def test_barbero_no_confirma_turnos_de_otro(self):
        self.preparar(sesion=SesionFalsa(id_usuario=IVAN, rol="barbero"))
        reserva = self.agregar(ESTEBAN, time(11, 0), time(12, 0))
        self.controlador.confirmar_turno(reserva)
        self.assertEqual(self.modelo.estado_de(reserva), "Pendiente")

    def test_administrador_confirma_turnos_de_cualquiera(self):
        self.preparar()
        reserva = self.agregar(ESTEBAN, time(11, 0), time(12, 0))
        self.controlador.confirmar_turno(reserva)
        self.assertEqual(self.modelo.estado_de(reserva), "Confirmada")

    def test_no_se_confirma_si_ya_no_asistio(self):
        self.preparar()
        reserva = self.agregar(IVAN, time(9, 0), time(10, 0), "No asistió")
        self.controlador.confirmar_turno(reserva)
        self.assertIn("No asistió", self.vista.avisos[0])

    def test_confirmar_sin_sesion(self):
        self.preparar(sesion=SesionFalsa(id_usuario=None))
        reserva = self.agregar(IVAN, time(11, 0), time(12, 0))
        self.controlador.confirmar_turno(reserva)
        self.assertEqual(self.modelo.estado_de(reserva), "Pendiente")


if __name__ == "__main__":
    unittest.main()
