import flet as ft

from movil import estilos


class LoginMovil:
    """
    Clase: LoginMovil
    Descripción: Pantalla de inicio de sesión del teléfono. Tiene los mismos
    métodos que la vista de escritorio (mostrar_error y
    abrir_pantalla_principal), así LoginControlador se usa sin cambios.
    """

    def __init__(self, al_ingresar):
        self.__controlador = None
        self.__al_ingresar = al_ingresar
        self.__campo_usuario = estilos.campo_de_texto(al_enviar=self.__al_presionar_ingresar)
        self.__campo_contrasena = estilos.campo_de_texto(es_contrasena=True, al_enviar=self.__al_presionar_ingresar)
        self.__etiqueta_error = estilos.texto("", 13, estilos.TEXTO_ERROR)
        self.control = self.__construir()

    def asignar_controlador(self, controlador):
        self.__controlador = controlador

    def __construir(self):
        encabezado = ft.Column(
            [
                ft.Image(src="logo.png", width=132, height=132, fit=ft.BoxFit.CONTAIN),
                estilos.texto("Gestión de reservas", 26, negrita=True),
                estilos.texto("Barbería y peluquería", 14, estilos.TEXTO_SUAVE),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        )
        formulario = ft.Column(
            [
                estilos.con_titulo("Usuario", self.__campo_usuario),
                estilos.con_titulo("Contraseña", self.__campo_contrasena),
                self.__etiqueta_error,
                estilos.boton("Iniciar sesión", estilos.VERDE_PRINCIPAL, self.__al_presionar_ingresar, alto=52),
            ],
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        pie = ft.Text(
            "Las cuentas las crea el administrador.",
            size=12,
            color=estilos.TEXTO_APAGADO,
            text_align=ft.TextAlign.CENTER,
        )
        contenido = ft.Container(
            content=ft.Column(
                [encabezado, ft.Container(height=30), formulario, ft.Container(expand=True), pie],
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.Padding.only(left=28, top=60, right=28, bottom=30),
            expand=True,
        )
        return estilos.pantalla_con_fondo("fondos/inicio.jpg", contenido)

    def __al_presionar_ingresar(self, evento):
        self.__etiqueta_error.value = ""
        self.__controlador.iniciar_sesion(self.__campo_usuario.value, self.__campo_contrasena.value)

    def mostrar_error(self, mensaje):
        self.__etiqueta_error.value = mensaje
        self.__etiqueta_error.update()

    def abrir_pantalla_principal(self):
        self.__campo_contrasena.value = ""
        self.__al_ingresar()
