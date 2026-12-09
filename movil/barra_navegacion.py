import flet as ft

from movil import estilos


def barra_navegacion(seleccionada, al_ir_a_agenda, al_ir_a_citas, al_ir_a_clientes):
    """
    Barra de abajo con las secciones del teléfono: Agenda, Citas y Clientes.
    'seleccionada' es 0 para Agenda, 1 para Citas y 2 para Clientes. Si una sección todavía
    no está disponible, su función llega como None y la pestaña se ve apagada.
    """
    destinos = [
        ("Agenda", ft.Icons.CALENDAR_TODAY_OUTLINED, al_ir_a_agenda),
        ("Citas", ft.Icons.EVENT_BUSY_OUTLINED, al_ir_a_citas),
        ("Clientes", ft.Icons.PEOPLE_OUTLINE, al_ir_a_clientes),
    ]
    pestanas = []
    for posicion, (nombre, icono, al_presionar) in enumerate(destinos):
        activa = posicion == seleccionada
        disponible = al_presionar is not None or activa
        if activa:
            color = estilos.VERDE_RESALTE
        elif disponible:
            color = estilos.TEXTO_SUAVE
        else:
            color = ft.Colors.with_opacity(0.35, estilos.TEXTO_SUAVE)
        pestanas.append(ft.Container(
            content=ft.Column(
                [ft.Icon(icono, color=color, size=24), estilos.texto(nombre, 12, color, negrita=activa)],
                spacing=4,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            expand=True,
            padding=ft.Padding.symmetric(vertical=8),
            on_click=None if (activa or al_presionar is None) else (lambda evento, ir=al_presionar: ir()),
        ))
    return ft.Container(
        content=ft.Row(pestanas),
        bgcolor=ft.Colors.with_opacity(0.92, estilos.FONDO_BARRA),
        border=ft.Border.only(top=ft.BorderSide(1, ft.Colors.with_opacity(0.10, "#FFFFFF"))),
        padding=ft.Padding.only(left=12, top=4, right=12, bottom=14),
    )
