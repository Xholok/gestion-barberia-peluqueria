"""
Demo de la versión para teléfono (Flet).

Es solo otra cara del mismo programa: reutiliza sin cambios los
controladores, los modelos y la base de datos local (XAMPP). Aquí solo se
crean las pantallas del teléfono y se conectan con sus controladores, igual
que hace main.py con las ventanas de escritorio.

Cómo abrirla (desde la carpeta del proyecto, con XAMPP encendido):
    python -m movil.app_movil
"""
import asyncio
import os

import flet as ft

from modelo.verificacion_login import VerificacionLogin
from modelo.reserva_modelo import ReservaModelo
from modelo.verificacion_base_datos import VerificacionBaseDatos
from modelo.sesion import Sesion
from controlador.login_controlador import LoginControlador
from controlador.panel_principal_controlador import PanelPrincipalControlador
from controlador.actualizacion_estados_reservas import ActualizacionEstadosReservas
from movil.login_movil import LoginMovil
from movil.agenda_movil import AgendaMovil

CARPETA_RECURSOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recursos")
SEGUNDOS_ENTRE_ACTUALIZACIONES = 60
ANCHO_TELEFONO = 400
ALTO_TELEFONO = 800


def texto_base_de_datos_desactualizada():
    """
    Revisa que la base de datos tenga todas las actualizaciones, igual que
    al abrir la versión de escritorio. Devuelve el aviso o "" si está al día.
    Si MySQL está apagado no avisa aquí: el login ya muestra ese mensaje.
    """
    try:
        pendientes = VerificacionBaseDatos().revisar_actualizaciones_pendientes()
    except ConnectionError:
        return ""
    if len(pendientes) == 0:
        return ""
    return "La base de datos está desactualizada. Abra primero la versión de escritorio para ver qué scripts ejecutar."


def main(page: ft.Page):
    page.title = "Gestión de reservas"
    page.padding = 0
    page.bgcolor = "#121A20"
    page.theme_mode = ft.ThemeMode.DARK
    page.window.width = ANCHO_TELEFONO
    page.window.height = ALTO_TELEFONO

    sesion = Sesion()
    actualizador = ActualizacionEstadosReservas(ReservaModelo())
    pantalla = {"nombre": None, "controlador": None}

    def mostrar(nombre, vista, controlador):
        pantalla["nombre"] = nombre
        pantalla["controlador"] = controlador
        page.controls.clear()
        page.add(vista.control)

    def abrir_login():
        vista_login = LoginMovil(al_ingresar=abrir_agenda)
        controlador_login = LoginControlador(vista_login, VerificacionLogin(), sesion)
        vista_login.asignar_controlador(controlador_login)
        mostrar("login", vista_login, controlador_login)
        aviso = texto_base_de_datos_desactualizada()
        if aviso != "":
            vista_login.mostrar_error(aviso)

    def abrir_agenda():
        vista_agenda = AgendaMovil(al_salir=cerrar_sesion, al_ir_a_citas=None)
        controlador_agenda = PanelPrincipalControlador(vista_agenda, sesion, ReservaModelo(), actualizador)
        vista_agenda.asignar_controlador(controlador_agenda)
        controlador_agenda.mostrar_panel()
        mostrar("agenda", vista_agenda, controlador_agenda)

    def cerrar_sesion():
        sesion.guardar(None, None, None)
        abrir_login()

    async def actualizar_cada_minuto():
        """
        Cada minuto refresca la agenda abierta (y con ella los estados de las
        reservas según la hora), igual que el temporizador de escritorio.
        """
        while True:
            await asyncio.sleep(SEGUNDOS_ENTRE_ACTUALIZACIONES)
            if pantalla["nombre"] == "agenda":
                pantalla["controlador"].mostrar_turnos_del_dia()
                page.update()

    abrir_login()
    page.run_task(actualizar_cada_minuto)


if __name__ == "__main__":
    ft.run(main, assets_dir=CARPETA_RECURSOS)
