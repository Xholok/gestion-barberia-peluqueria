"""
Funciones de apoyo para buscar personas por nombre o teléfono.
Las usan el modelo de clientes y el de reservas, para que las dos
búsquedas funcionen exactamente igual.
"""


def nombre_completo(nombres, apellidos):
    """
    Une nombres y apellidos. Si no hay apellidos, devuelve solo los nombres.
    """
    if apellidos is None or apellidos == "":
        return nombres
    return nombres + " " + apellidos


def solo_digitos(texto):
    """
    Si el texto parece un teléfono (números con espacios, guiones o +),
    devuelve solo sus números. Si tiene letras u otros signos, devuelve None.
    """
    digitos = ""
    for caracter in texto:
        if caracter in "0123456789":
            digitos = digitos + caracter
        elif caracter not in " +-()":
            return None
    return digitos


def escapar_like(texto):
    """
    Los caracteres % y _ tienen significado especial en LIKE; se escapan
    para que se busquen como texto normal.
    """
    texto = texto.replace("\\", "\\\\")
    texto = texto.replace("%", "\\%")
    texto = texto.replace("_", "\\_")
    return texto
