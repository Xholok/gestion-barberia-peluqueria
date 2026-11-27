import phonenumbers

PAIS_POR_DEFECTO = "CO"

PAISES = [
    ("Colombia", "CO"),
    ("Venezuela", "VE"),
    ("Ecuador", "EC"),
    ("Perú", "PE"),
    ("Panamá", "PA"),
    ("Chile", "CL"),
    ("Argentina", "AR"),
    ("México", "MX"),
    ("Estados Unidos", "US"),
    ("España", "ES"),
]

CARACTERES_PERMITIDOS = "0123456789 -()"


class ValidadorTelefono:
    """
    Clase: ValidadorTelefono
    Descripción: Revisa que un teléfono sea válido para el país elegido y lo
    convierte al formato internacional que se guarda en la base de datos
    (por ejemplo +573001234567). También lo vuelve a dar en un formato fácil
    de leer para mostrarlo en pantalla. Usa la librería phonenumbers, que
    conoce las reglas de numeración de cada país.
    """

    def obtener_paises(self):
        """
        Devuelve la lista de países que se pueden elegir, cada uno con su
        nombre para mostrar ("Colombia (+57)") y su código ("CO").
        """
        paises = []
        for nombre, codigo in PAISES:
            prefijo = phonenumbers.country_code_for_region(codigo)
            paises.append({"nombre": nombre + " (+" + str(prefijo) + ")", "codigo": codigo})
        return paises

    def normalizar(self, codigo_pais, numero):
        """
        Revisa el número escrito para el país elegido.
        Devuelve un diccionario: si es válido, "telefono" trae el número en
        formato internacional y "mensaje" viene vacío; si no, "telefono" es
        None y "mensaje" explica el error.
        """
        numero = numero.strip()
        if numero == "":
            return {"telefono": None, "mensaje": "El teléfono es obligatorio."}

        for caracter in numero:
            if caracter not in CARACTERES_PERMITIDOS:
                return {"telefono": None, "mensaje": "El teléfono solo puede tener números."}

        codigos_validos = []
        for nombre, codigo in PAISES:
            codigos_validos.append(codigo)
        if codigo_pais not in codigos_validos:
            return {"telefono": None, "mensaje": "Elija el país del teléfono."}

        try:
            numero_analizado = phonenumbers.parse(numero, codigo_pais)
        except phonenumbers.NumberParseException:
            return {"telefono": None, "mensaje": self.__mensaje_no_valido(codigo_pais)}

        if not phonenumbers.is_valid_number_for_region(numero_analizado, codigo_pais):
            return {"telefono": None, "mensaje": self.__mensaje_no_valido(codigo_pais)}

        telefono = phonenumbers.format_number(numero_analizado, phonenumbers.PhoneNumberFormat.E164)
        return {"telefono": telefono, "mensaje": ""}

    def formatear(self, telefono):
        """
        Convierte un teléfono guardado (+573001234567) en uno fácil de leer
        (+57 300 1234567). Si no se puede leer, lo devuelve tal como está.
        """
        try:
            numero_analizado = phonenumbers.parse(telefono, None)
        except phonenumbers.NumberParseException:
            return telefono
        return phonenumbers.format_number(numero_analizado, phonenumbers.PhoneNumberFormat.INTERNATIONAL)

    def separar(self, telefono):
        """
        Separa un teléfono guardado en su país y el número nacional, para
        poder mostrarlo en el formulario de modificar.
        Ejemplo: +573001234567 da {"codigo_pais": "CO", "numero": "3001234567"}.
        """
        try:
            numero_analizado = phonenumbers.parse(telefono, None)
        except phonenumbers.NumberParseException:
            return {"codigo_pais": PAIS_POR_DEFECTO, "numero": telefono}

        codigo_pais = phonenumbers.region_code_for_number(numero_analizado)
        if codigo_pais is None:
            codigo_pais = PAIS_POR_DEFECTO
        return {"codigo_pais": codigo_pais, "numero": str(numero_analizado.national_number)}

    def __mensaje_no_valido(self, codigo_pais):
        for nombre, codigo in PAISES:
            if codigo == codigo_pais:
                return "El número no es un teléfono válido de " + nombre + "."
        return "El número no es un teléfono válido."
