import unittest

from controlador.gestion_reservas_controlador import GestionReservasControlador
from controlador.panel_principal_controlador import PanelPrincipalControlador
from pruebas.dobles import VistaFalsa, SesionFalsa, ReservaModeloFalso, ActualizadorFalso


class PruebasGestionReservasControlador(unittest.TestCase):

    def test_panel_abre_el_modulo_de_reservas(self):
        vista = VistaFalsa()
        PanelPrincipalControlador(
            vista, SesionFalsa(), ReservaModeloFalso(), ActualizadorFalso()
        ).abrir_modulo_reservas()
        self.assertEqual(vista.acciones, ["abrir_gestion_reservas"])

    def test_los_tres_roles_pueden_crear_reservas(self):
        for rol in ["administrador", "barbero", "peluquero"]:
            with self.subTest(rol=rol):
                vista = VistaFalsa()
                GestionReservasControlador(vista, SesionFalsa(rol=rol)).abrir_crear_reserva()
                self.assertEqual(vista.acciones, ["abrir_crear_reserva"])

    def test_sin_sesion_pide_iniciar_sesion(self):
        vista = VistaFalsa()
        GestionReservasControlador(vista, SesionFalsa(id_usuario=None)).abrir_crear_reserva()
        self.assertEqual(vista.acciones, ["solicitar_inicio_sesion"])

    def test_rol_desconocido_es_rechazado(self):
        vista = VistaFalsa()
        GestionReservasControlador(vista, SesionFalsa(rol="invitado")).abrir_crear_reserva()
        self.assertEqual(vista.acciones, [])
        self.assertIn("Acceso denegado", vista.avisos[0])

    def test_los_tres_roles_pueden_cancelar_o_reprogramar(self):
        for rol in ["administrador", "barbero", "peluquero"]:
            with self.subTest(rol=rol):
                vista = VistaFalsa()
                GestionReservasControlador(vista, SesionFalsa(rol=rol)).abrir_cancelar_reprogramar()
                self.assertEqual(vista.acciones, ["abrir_cancelar_reprogramar"])

    def test_cancelar_o_reprogramar_sin_sesion(self):
        vista = VistaFalsa()
        GestionReservasControlador(vista, SesionFalsa(id_usuario=None)).abrir_cancelar_reprogramar()
        self.assertEqual(vista.acciones, ["solicitar_inicio_sesion"])

    def test_cancelar_o_reprogramar_rol_desconocido(self):
        vista = VistaFalsa()
        GestionReservasControlador(vista, SesionFalsa(rol="invitado")).abrir_cancelar_reprogramar()
        self.assertEqual(vista.acciones, [])
        self.assertIn("cancelar ni reprogramar", vista.avisos[0])

    def test_volver_al_panel(self):
        vista = VistaFalsa()
        GestionReservasControlador(vista, SesionFalsa()).volver_al_panel()
        self.assertEqual(vista.acciones, ["volver_al_panel"])


if __name__ == "__main__":
    unittest.main()
