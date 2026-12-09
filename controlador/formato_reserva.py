"""
Funciones para mostrar fechas y horas de las reservas como se leen en
Colombia: "10:30 a. m.", "lunes 23/11/2026".
"""

DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
DIAS_SEMANA_CORTOS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
HORAS_MEDIO_DIA = 12


def formatear_hora(hora):
    """
    Convierte una hora de 24 horas al formato de 12 horas.
    Ej.: 08:00 -> "8:00 a. m.", 12:30 -> "12:30 p. m.", 17:00 -> "5:00 p. m."
    """
    if hora.hour < HORAS_MEDIO_DIA:
        sufijo = "a. m."
    else:
        sufijo = "p. m."
    hora_12 = hora.hour % HORAS_MEDIO_DIA
    if hora_12 == 0:
        hora_12 = HORAS_MEDIO_DIA
    return str(hora_12) + ":" + str(hora.minute).zfill(2) + " " + sufijo


def formatear_turno(hora_inicio, hora_fin):
    """Ej.: "10:00 a. m. a 10:30 a. m." """
    return formatear_hora(hora_inicio) + " a " + formatear_hora(hora_fin)


def formatear_fecha(fecha):
    """Ej.: "lunes 23/11/2026" """
    return DIAS_SEMANA[fecha.weekday()] + " " + fecha.strftime("%d/%m/%Y")


def formatear_fecha_corta(fecha):
    """Para tablas con poco espacio. Ej.: "lun 23/11/2026" """
    return DIAS_SEMANA_CORTOS[fecha.weekday()] + " " + fecha.strftime("%d/%m/%Y")
