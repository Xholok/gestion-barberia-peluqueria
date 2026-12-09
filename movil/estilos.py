"""
Colores y piezas visuales que comparten todas las pantallas del teléfono.
Solo dibuja: no sabe nada de reservas ni de la base de datos.
"""
import flet as ft

TEXTO_CLARO = "#F1F5F9"
TEXTO_SUAVE = "#CBD5E1"
TEXTO_APAGADO = "#94A3B8"
TEXTO_ROL = "#C4B5FD"
TEXTO_ERROR = "#FCA5A5"
VERDE_PRINCIPAL = "#4D7C0F"
VERDE_CONFIRMAR = "#15803D"
VERDE_RESALTE = "#BEF264"
ROJO = "#DC2626"
FONDO_BARRA = "#0C1218"

# Colores de la etiqueta de cada estado: (texto, fondo, opacidad del fondo).
COLORES_ESTADO = {
    "Pendiente": ("#FDE68A", "#FBBF24", 0.20),
    "Confirmada": ("#BBF7D0", "#22C55E", 0.22),
    "En proceso": ("#93C5FD", "#3B82F6", 0.22),
    "Finalizada": ("#F1F5F9", "#94A3B8", 0.25),
    "No asistió": ("#FCA5A5", "#EF4444", 0.22),
    "Cancelada": ("#FCA5A5", "#EF4444", 0.22),
}


def pantalla_con_fondo(foto, contenido):
    """
    Pone la foto de fondo (cubriendo toda la pantalla) y encima una capa
    oscura, igual que en la versión de escritorio, para que el texto se lea.
    """
    capa_oscura = ft.Container(
        content=contenido,
        expand=True,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_LEFT,
            end=ft.Alignment.BOTTOM_RIGHT,
            colors=[
                ft.Colors.with_opacity(0.80, "#121A20"),
                ft.Colors.with_opacity(0.94, "#121A20"),
            ],
        ),
    )
    return ft.Container(
        content=capa_oscura,
        expand=True,
        image=ft.DecorationImage(src=foto, fit=ft.BoxFit.COVER),
    )


def texto(valor, tamano=15, color=TEXTO_CLARO, negrita=False):
    peso = ft.FontWeight.W_700 if negrita else ft.FontWeight.W_400
    return ft.Text(valor, size=tamano, color=color, weight=peso)


def etiqueta_estado(estado):
    color_texto, color_fondo, opacidad = COLORES_ESTADO.get(estado, (TEXTO_CLARO, "#94A3B8", 0.25))
    return ft.Container(
        content=texto(estado, 12, color_texto, negrita=True),
        bgcolor=ft.Colors.with_opacity(opacidad, color_fondo),
        border_radius=9,
        padding=ft.Padding.symmetric(horizontal=10, vertical=3),
    )


def tarjeta(contenido):
    """Recuadro semitransparente donde va cada turno o cita."""
    return ft.Container(
        content=contenido,
        bgcolor=ft.Colors.with_opacity(0.08, "#FFFFFF"),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.14, "#FFFFFF")),
        border_radius=14,
        padding=14,
    )


def boton(texto_boton, color_fondo, al_presionar, alto=48):
    return ft.Button(
        content=texto_boton,
        bgcolor=color_fondo,
        color="#FFFFFF",
        height=alto,
        on_click=al_presionar,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            text_style=ft.TextStyle(size=15, weight=ft.FontWeight.W_700),
        ),
    )


def campo_de_texto(es_contrasena=False, al_enviar=None):
    return ft.TextField(
        password=es_contrasena,
        can_reveal_password=es_contrasena,
        filled=True,
        bgcolor="#FFFFFF",
        color="#1F2937",
        border_radius=10,
        on_submit=al_enviar,
    )


def con_titulo(titulo, campo):
    """Pone el nombre del campo encima de él (como en el diseño aprobado)."""
    return ft.Column([texto(titulo, 13, "#E2E8F0", negrita=True), campo], spacing=6,
                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
