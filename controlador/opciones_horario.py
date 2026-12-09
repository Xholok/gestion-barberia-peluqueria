"""
Arma la información de los botones de hora que ven Crear reserva y
Reprogramar cita: el texto de la hora, su estado (libre, ocupado o
sin tiempo) y, si no se puede elegir, la explicación de por qué.
Las dos pantallas usan estas mismas funciones para verse y funcionar igual.
"""
from controlador.formato_reserva import formatear_hora, formatear_turno


def preparar_opciones(horarios):
    """
    Recibe la lista de CalculoDisponibilidad.estado_de_horarios y devuelve
    (opciones para la vista, cantidad de horarios libres).
    """
    opciones = []
    cantidad_libres = 0
    for horario in horarios:
        if horario["estado"] == "libre":
            cantidad_libres = cantidad_libres + 1
        opciones.append({
            "valor": horario["hora"],
            "texto": formatear_hora(horario["hora"]),
            "estado": horario["estado"],
            "detalle": explicar_horario(horario)
        })
    return opciones, cantidad_libres


def mensaje_de_libres(cantidad_libres):
    if cantidad_libres == 0:
        return "No quedan horarios libres ese día para este servicio."
    if cantidad_libres == 1:
        return "1 horario libre."
    return str(cantidad_libres) + " horarios libres."


def explicar_horario(horario):
    """
    Texto que se ve al pasar el mouse sobre una hora que no se puede elegir.
    """
    if horario["estado"] == "ocupado":
        turno = horario["turno"]
        return (
            "Ocupado: " + turno["cliente"] + " · " + turno["servicio"] + " · "
            + formatear_turno(turno["hora_inicio"], turno["hora_fin"])
        )
    if horario["estado"] == "sin_tiempo":
        return (
            "No alcanza el tiempo: el servicio no termina antes del siguiente turno, "
            "del almuerzo o del cierre."
        )
    return ""
