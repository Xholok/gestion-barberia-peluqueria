import os
import unittest

from vista.recursos import ruta_recurso

FONDOS = ["inicio.jpg", "gestion_reservas.jpg", "gestion_clientes.jpg"]


class PruebasRecursos(unittest.TestCase):

    def test_existen_el_logo_y_los_fondos(self):
        archivos = ["logo.ico"] + ["fondos/" + nombre for nombre in FONDOS]
        for archivo in archivos:
            with self.subTest(archivo=archivo):
                self.assertTrue(os.path.isfile(ruta_recurso(archivo)), archivo + " no existe")


if __name__ == "__main__":
    unittest.main()
