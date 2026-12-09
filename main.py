import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QWidget, QMessageBox

from modelo.verificacion_login import VerificacionLogin
from modelo.cliente_modelo import ClienteModelo
from modelo.reserva_modelo import ReservaModelo
from modelo.verificacion_base_datos import VerificacionBaseDatos
from modelo.sesion import Sesion
from vista.login_vista import LoginVista
from vista.panel_principal_vista import PanelPrincipalVista
from vista.gestion_clientes_vista import GestionClientesVista
from vista.registro_cliente_vista import RegistroClienteVista
from vista.consulta_clientes_vista import ConsultaClientesVista
from vista.modificar_cliente_vista import ModificarClienteVista
from vista.gestion_reservas_vista import GestionReservasVista
from vista.crear_reserva_vista import CrearReservaVista
from vista.cancelar_reprogramar_vista import CancelarReprogramarVista
from vista.reprogramar_reserva_vista import ReprogramarReservaVista
from vista.recursos import icono_aplicacion
from controlador.login_controlador import LoginControlador
from controlador.panel_principal_controlador import PanelPrincipalControlador
from controlador.gestion_clientes_controlador import GestionClientesControlador
from controlador.cliente_controlador import ClienteControlador
from controlador.consulta_clientes_controlador import ConsultaClientesControlador
from controlador.modificar_cliente_controlador import ModificarClienteControlador
from controlador.gestion_reservas_controlador import GestionReservasControlador
from controlador.crear_reserva_controlador import CrearReservaControlador
from controlador.cancelar_reprogramar_controlador import CancelarReprogramarControlador
from controlador.reprogramar_reserva_controlador import ReprogramarReservaControlador
from controlador.actualizacion_estados_reservas import ActualizacionEstadosReservas

# Cada cuánto el programa revisa los estados de las reservas (1 minuto).
INTERVALO_ACTUALIZACION_MS = 60 * 1000


def base_de_datos_al_dia():
    """
    Antes de abrir el login, revisa que la base de datos tenga todas las
    actualizaciones. Si falta alguna, avisa cuáles ejecutar y no deja seguir.
    Si MySQL está apagado no avisa aquí: el login ya muestra ese mensaje.
    """
    try:
        pendientes = VerificacionBaseDatos().revisar_actualizaciones_pendientes()
    except ConnectionError:
        return True
    if len(pendientes) == 0:
        return True

    mensaje = (
        "La base de datos está desactualizada.\n\n"
        "Ejecute en MySQL Workbench, en este orden y una sola vez cada uno:\n"
    )
    for pendiente in pendientes:
        mensaje = mensaje + "\n• " + pendiente["script"] + "\n   (" + pendiente["motivo"] + ")"
    mensaje = mensaje + "\n\nDespués vuelva a abrir el programa."
    QMessageBox.warning(None, "Base de datos desactualizada", mensaje)
    return False


def mostrar_icono_en_barra_de_tareas():
    """
    En Windows, al ejecutar con Python la barra de tareas muestra el icono de
    Python. Con un identificador propio muestra el logo de la barbería.
    """
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Barberia.GestionReservas")


def main():
    mostrar_icono_en_barra_de_tareas()
    app = QApplication(sys.argv)
    app.setWindowIcon(icono_aplicacion())

    if not base_de_datos_al_dia():
        sys.exit(1)

    sesion = Sesion()
    actualizador = ActualizacionEstadosReservas(ReservaModelo())

    ventanas = {}

    def actualizar_estados():
        """
        Cada minuto: pone al día los estados de las reservas según la hora
        (en proceso, finalizada, no asistió) y refresca la pantalla abierta.
        """
        panel = ventanas.get("panel")
        if panel is not None and panel.isVisible():
            ventanas["controlador_panel"].mostrar_turnos_del_dia()
        else:
            try:
                actualizador.actualizar()
            except ConnectionError:
                return
        pantallas_que_se_refrescan = [
            ("crear_reserva", "controlador_crear_reserva"),
            ("cancelar_reprogramar", "controlador_cancelar_reprogramar"),
            ("reprogramar_reserva", "controlador_reprogramar_reserva")
        ]
        for nombre_vista, nombre_controlador in pantallas_que_se_refrescan:
            vista = ventanas.get(nombre_vista)
            if vista is not None and vista.isVisible():
                ventanas[nombre_controlador].refrescar()

    temporizador = QTimer()
    temporizador.setInterval(INTERVALO_ACTUALIZACION_MS)
    temporizador.timeout.connect(actualizar_estados)
    ventanas["temporizador"] = temporizador

    def abrir_panel_principal():
        vista_panel = PanelPrincipalVista()
        controlador_panel = PanelPrincipalControlador(vista_panel, sesion, ReservaModelo(), actualizador)
        vista_panel.asignar_controlador(controlador_panel)
        vista_panel.gestion_clientes_solicitada.connect(abrir_gestion_clientes)
        vista_panel.gestion_reservas_solicitada.connect(abrir_gestion_reservas)
        controlador_panel.mostrar_panel()

        ventanas["panel"] = vista_panel
        ventanas["controlador_panel"] = controlador_panel

        vista_panel.show()
        ventanas["login"].close()
        ventanas["temporizador"].start()

    def abrir_gestion_clientes():
        vista_gestion = GestionClientesVista()
        controlador_gestion = GestionClientesControlador(vista_gestion, sesion)
        vista_gestion.asignar_controlador(controlador_gestion)
        vista_gestion.volver_solicitado.connect(volver_al_panel)
        vista_gestion.registro_cliente_solicitado.connect(abrir_registro_cliente)
        vista_gestion.inicio_sesion_solicitado.connect(pedir_inicio_sesion)
        vista_gestion.consulta_clientes_solicitada.connect(abrir_consulta_clientes)

        ventanas["gestion_clientes"] = vista_gestion
        ventanas["controlador_gestion_clientes"] = controlador_gestion

        vista_gestion.setGeometry(ventanas["panel"].geometry())
        vista_gestion.show()
        ventanas["panel"].hide()

    def volver_al_panel():
        ventanas["panel"].setGeometry(ventanas["gestion_clientes"].geometry())
        ventanas["panel"].show()
        ventanas["gestion_clientes"].close()

    def abrir_registro_cliente():
        vista_registro = RegistroClienteVista()
        modelo_cliente = ClienteModelo()
        controlador_cliente = ClienteControlador(vista_registro, modelo_cliente, sesion)
        vista_registro.asignar_controlador(controlador_cliente)
        vista_registro.volver_solicitado.connect(volver_a_gestion_clientes)
        controlador_cliente.preparar_formulario()

        ventanas["registro_cliente"] = vista_registro
        ventanas["controlador_cliente"] = controlador_cliente

        vista_registro.setGeometry(ventanas["gestion_clientes"].geometry())
        vista_registro.show()
        ventanas["gestion_clientes"].hide()

    def volver_a_gestion_clientes():
        ventanas["gestion_clientes"].setGeometry(ventanas["registro_cliente"].geometry())
        ventanas["gestion_clientes"].show()
        ventanas["registro_cliente"].close()

    def abrir_consulta_clientes():
        vista_consulta = ConsultaClientesVista()
        controlador_consulta = ConsultaClientesControlador(vista_consulta, ClienteModelo(), sesion)
        vista_consulta.asignar_controlador(controlador_consulta)
        vista_consulta.volver_solicitado.connect(volver_de_consulta_clientes)
        vista_consulta.modificar_solicitado.connect(abrir_modificar_cliente)

        ventanas["consulta_clientes"] = vista_consulta
        ventanas["controlador_consulta_clientes"] = controlador_consulta

        vista_consulta.setGeometry(ventanas["gestion_clientes"].geometry())
        controlador_consulta.mostrar_recientes()
        vista_consulta.show()
        ventanas["gestion_clientes"].hide()

    def volver_de_consulta_clientes():
        ventanas["gestion_clientes"].setGeometry(ventanas["consulta_clientes"].geometry())
        ventanas["gestion_clientes"].show()
        ventanas["consulta_clientes"].close()

    def abrir_modificar_cliente(id_cliente):
        vista_modificar = ModificarClienteVista()
        controlador_modificar = ModificarClienteControlador(vista_modificar, ClienteModelo(), sesion)
        vista_modificar.asignar_controlador(controlador_modificar)
        vista_modificar.volver_solicitado.connect(volver_de_modificar_cliente)

        if not controlador_modificar.cargar_cliente(id_cliente):
            ventanas["controlador_consulta_clientes"].actualizar_tras_cambios()
            return

        ventanas["modificar_cliente"] = vista_modificar
        ventanas["controlador_modificar_cliente"] = controlador_modificar

        vista_modificar.setGeometry(ventanas["consulta_clientes"].geometry())
        vista_modificar.show()
        ventanas["consulta_clientes"].hide()

    def volver_de_modificar_cliente():
        ventanas["consulta_clientes"].setGeometry(ventanas["modificar_cliente"].geometry())
        ventanas["controlador_consulta_clientes"].actualizar_tras_cambios()
        ventanas["consulta_clientes"].show()
        ventanas["modificar_cliente"].close()

    # ------------------------------------------------------------------
    # Módulo de reservas
    # ------------------------------------------------------------------
    def abrir_gestion_reservas():
        vista_gestion = GestionReservasVista()
        controlador_gestion = GestionReservasControlador(vista_gestion, sesion)
        vista_gestion.asignar_controlador(controlador_gestion)
        vista_gestion.volver_solicitado.connect(volver_al_panel_desde_reservas)
        vista_gestion.crear_reserva_solicitada.connect(abrir_crear_reserva)
        vista_gestion.cancelar_reprogramar_solicitada.connect(abrir_cancelar_reprogramar)
        vista_gestion.inicio_sesion_solicitado.connect(pedir_inicio_sesion)

        ventanas["gestion_reservas"] = vista_gestion
        ventanas["controlador_gestion_reservas"] = controlador_gestion

        vista_gestion.setGeometry(ventanas["panel"].geometry())
        vista_gestion.show()
        ventanas["panel"].hide()

    def volver_al_panel_desde_reservas():
        ventanas["panel"].setGeometry(ventanas["gestion_reservas"].geometry())
        ventanas["panel"].show()
        ventanas["gestion_reservas"].close()

    def abrir_crear_reserva():
        vista_reserva = CrearReservaVista()
        controlador_reserva = CrearReservaControlador(vista_reserva, ReservaModelo(), sesion)
        vista_reserva.asignar_controlador(controlador_reserva)
        vista_reserva.volver_solicitado.connect(volver_de_crear_reserva)
        vista_reserva.registro_cliente_solicitado.connect(abrir_registro_desde_reserva)
        controlador_reserva.preparar_formulario()

        ventanas["crear_reserva"] = vista_reserva
        ventanas["controlador_crear_reserva"] = controlador_reserva

        vista_reserva.setGeometry(ventanas["gestion_reservas"].geometry())
        vista_reserva.show()
        ventanas["gestion_reservas"].hide()

    def volver_de_crear_reserva():
        ventanas["gestion_reservas"].setGeometry(ventanas["crear_reserva"].geometry())
        ventanas["gestion_reservas"].show()
        ventanas["crear_reserva"].close()

    def abrir_cancelar_reprogramar():
        vista_citas = CancelarReprogramarVista()
        controlador_citas = CancelarReprogramarControlador(vista_citas, ReservaModelo(), sesion)
        vista_citas.asignar_controlador(controlador_citas)
        vista_citas.volver_solicitado.connect(volver_de_cancelar_reprogramar)
        vista_citas.reprogramar_solicitado.connect(abrir_reprogramar_reserva)
        if controlador_citas.preparar():
            vista_citas.buscar_inicial()

        ventanas["cancelar_reprogramar"] = vista_citas
        ventanas["controlador_cancelar_reprogramar"] = controlador_citas

        vista_citas.setGeometry(ventanas["gestion_reservas"].geometry())
        vista_citas.show()
        ventanas["gestion_reservas"].hide()

    def volver_de_cancelar_reprogramar():
        ventanas["gestion_reservas"].setGeometry(ventanas["cancelar_reprogramar"].geometry())
        ventanas["gestion_reservas"].show()
        ventanas["cancelar_reprogramar"].close()

    def abrir_reprogramar_reserva(id_reserva):
        vista_reprogramar = ReprogramarReservaVista()
        controlador_reprogramar = ReprogramarReservaControlador(vista_reprogramar, ReservaModelo(), sesion)
        vista_reprogramar.asignar_controlador(controlador_reprogramar)
        vista_reprogramar.volver_solicitado.connect(volver_de_reprogramar)
        if not controlador_reprogramar.cargar(id_reserva):
            ventanas["controlador_cancelar_reprogramar"].refrescar()
            return

        ventanas["reprogramar_reserva"] = vista_reprogramar
        ventanas["controlador_reprogramar_reserva"] = controlador_reprogramar

        vista_reprogramar.setGeometry(ventanas["cancelar_reprogramar"].geometry())
        vista_reprogramar.show()
        ventanas["cancelar_reprogramar"].hide()

    def volver_de_reprogramar():
        ventanas["cancelar_reprogramar"].setGeometry(ventanas["reprogramar_reserva"].geometry())
        ventanas["controlador_cancelar_reprogramar"].refrescar()
        ventanas["cancelar_reprogramar"].show()
        ventanas["reprogramar_reserva"].close()

    def abrir_registro_desde_reserva():
        vista_registro = RegistroClienteVista("Volver a Crear reserva")
        controlador_cliente = ClienteControlador(vista_registro, ClienteModelo(), sesion)
        vista_registro.asignar_controlador(controlador_cliente)
        vista_registro.volver_solicitado.connect(volver_de_registro_a_reserva)
        vista_registro.cliente_registrado.connect(usar_cliente_nuevo_en_reserva)
        controlador_cliente.preparar_formulario()

        ventanas["registro_desde_reserva"] = vista_registro
        ventanas["controlador_registro_desde_reserva"] = controlador_cliente

        vista_registro.setGeometry(ventanas["crear_reserva"].geometry())
        vista_registro.show()
        ventanas["crear_reserva"].hide()

    def volver_de_registro_a_reserva():
        ventanas["crear_reserva"].setGeometry(ventanas["registro_desde_reserva"].geometry())
        ventanas["crear_reserva"].show()
        ventanas["registro_desde_reserva"].close()

    def usar_cliente_nuevo_en_reserva(id_persona):
        volver_de_registro_a_reserva()
        ventanas["controlador_crear_reserva"].elegir_persona(id_persona)

    def pedir_inicio_sesion():
        for nombre in ventanas:
            ventana = ventanas[nombre]
            if nombre != "login" and isinstance(ventana, QWidget):
                ventana.close()
        ventanas["login"].show()

    vista_login = LoginVista()
    modelo = VerificacionLogin()
    controlador_login = LoginControlador(vista_login, modelo, sesion)
    vista_login.asignar_controlador(controlador_login)
    vista_login.ingreso_exitoso.connect(abrir_panel_principal)

    ventanas["login"] = vista_login
    ventanas["controlador_login"] = controlador_login

    vista_login.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()