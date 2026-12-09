import flet as ft

from movil import estilos
from movil.barra_navegacion import barra_navegacion


class AgendaMovil:
    """
    Clase: AgendaMovil
    Descripción: Turnos del día en el teléfono. Tiene los mismos métodos que
    el panel principal de escritorio (mostrar_usuario, mostrar_fecha,
    mostrar_turnos, mostrar_resumen_turnos, mostrar_aviso), así
    PanelPrincipalControlador se usa sin cambios.
    """

    def __init__(self, al_salir, al_ir_a_citas):
        self.__controlador = None
        self.__al_salir = al_salir
        self.__etiqueta_nombre = estilos.texto("", 16, negrita=True)
        self.__etiqueta_rol = estilos.texto("", 13, estilos.TEXTO_ROL)
        self.__etiqueta_fecha = estilos.texto("", 13, estilos.TEXTO_ROL)
        self.__etiqueta_resumen = estilos.texto("", 13, "#E2E8F0", negrita=True)
        self.__lista_turnos = ft.ListView(spacing=10, expand=True, padding=ft.Padding.only(bottom=10))
        self.__aviso = ft.SnackBar(content="")
        self.control = self.__construir(al_ir_a_citas)

    def asignar_controlador(self, controlador):
        self.__controlador = controlador

    def __construir(self, al_ir_a_citas):
        icono_usuario = ft.Container(
            content=ft.Icon(ft.Icons.PERSON_OUTLINE, color="#FFFFFF", size=22),
            width=44, height=44, border_radius=22, bgcolor="#2A1F3D",
            alignment=ft.Alignment.CENTER,
        )
        boton_salir = ft.TextButton(
            content=estilos.texto("Salir", 13, estilos.TEXTO_SUAVE),
            on_click=lambda evento: self.__al_salir(),
        )
        encabezado = ft.Row(
            [
                icono_usuario,
                ft.Column([self.__etiqueta_nombre, self.__etiqueta_rol], spacing=2, expand=True),
                boton_salir,
            ],
            spacing=12,
        )
        titulo = ft.Column(
            [
                estilos.texto("Turnos del día", 24, negrita=True),
                self.__etiqueta_fecha,
                self.__etiqueta_resumen,
            ],
            spacing=4,
        )
        nota = ft.Text(
            "Se actualiza sola cada minuto. Una cita Pendiente pasa a «No asistió» "
            "si no se confirma a tiempo.",
            size=12, color=estilos.TEXTO_APAGADO,
        )
        cuerpo = ft.Container(
            content=ft.Column([encabezado, titulo, self.__lista_turnos, nota], spacing=14, expand=True),
            padding=ft.Padding.only(left=18, top=40, right=18, bottom=10),
            expand=True,
        )
        contenido = ft.Column(
            [cuerpo, barra_navegacion(0, None, al_ir_a_citas, None)],
            spacing=0, expand=True,
        )
        return estilos.pantalla_con_fondo("fondos/inicio.jpg", contenido)

    def mostrar_usuario(self, nombre, rol):
        self.__etiqueta_nombre.value = nombre
        self.__etiqueta_rol.value = rol.capitalize()

    def mostrar_fecha(self, texto):
        self.__etiqueta_fecha.value = texto

    def mostrar_resumen_turnos(self, texto):
        self.__etiqueta_resumen.value = texto
        self.__etiqueta_resumen.visible = texto != ""

    def mostrar_turnos(self, turnos, mensaje_vacio):
        self.__lista_turnos.controls.clear()
        for turno in turnos:
            self.__lista_turnos.controls.append(self.__crear_tarjeta_turno(turno))
        if len(turnos) == 0:
            self.__lista_turnos.controls.append(estilos.texto(mensaje_vacio, 14, estilos.TEXTO_SUAVE))
            self.mostrar_resumen_turnos("")

    def mostrar_aviso(self, mensaje):
        self.__aviso.content = mensaje
        self.control.page.show_dialog(self.__aviso)

    def __crear_tarjeta_turno(self, turno):
        filas = [
            ft.Row(
                [estilos.texto(turno["hora"], 15, negrita=True), estilos.etiqueta_estado(turno["estado"])],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            estilos.texto(turno["cliente"], 15),
            estilos.texto(turno["detalle"], 13, estilos.TEXTO_APAGADO),
        ]
        if turno["se_puede_confirmar"]:
            id_reserva = turno["id_reserva"]
            filas.append(ft.Container(height=4))
            filas.append(estilos.boton(
                "Confirmar", estilos.VERDE_CONFIRMAR,
                lambda evento: self.__al_presionar_confirmar(id_reserva),
            ))
        return estilos.tarjeta(ft.Column(filas, spacing=4, horizontal_alignment=ft.CrossAxisAlignment.STRETCH))

    def __al_presionar_confirmar(self, id_reserva):
        self.__controlador.confirmar_turno(id_reserva)
        self.control.update()
