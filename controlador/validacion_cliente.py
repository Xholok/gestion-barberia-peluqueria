from controlador.validacion_telefono import ValidadorTelefono

LARGO_MINIMO_NOMBRE = 2
LARGO_MAXIMO_NOMBRE = 60
LARGO_MAXIMO_OBSERVACIONES = 200


class ValidadorCliente:
    """
    Clase: ValidadorCliente
    Descripción: Reúne las reglas de los datos de un cliente (nombre, teléfono
    y observaciones). La usan tanto el registro como la modificación de
    clientes, así las reglas están escritas en un solo lugar.
    """

    def __init__(self):
        self.__validador_telefono = ValidadorTelefono()

    def limpiar_nombre(self, nombre):
        """
        Quita los espacios del inicio y del final, y deja un solo espacio
        entre palabras. "  Juan   Pérez " se convierte en "Juan Pérez".
        """
        return " ".join(nombre.split())

    def revisar_datos(self, nombre, codigo_pais, numero, observaciones):
        """
        Revisa los datos del formulario, ya limpios.
        Devuelve un diccionario con dos partes:
        - "errores": el mensaje de cada campo con problema (vacío si todo está bien).
        - "telefono": el teléfono en formato internacional, o None si es inválido.
        """
        errores = {}

        mensaje_nombre = self.revisar_nombre(nombre)
        if mensaje_nombre != "":
            errores["nombre"] = mensaje_nombre

        resultado_telefono = self.__validador_telefono.normalizar(codigo_pais, numero)
        if resultado_telefono["mensaje"] != "":
            errores["telefono"] = resultado_telefono["mensaje"]

        if len(observaciones) > LARGO_MAXIMO_OBSERVACIONES:
            errores["observaciones"] = (
                "Las observaciones no pueden pasar de "
                + str(LARGO_MAXIMO_OBSERVACIONES) + " caracteres."
            )

        return {"errores": errores, "telefono": resultado_telefono["telefono"]}

    def revisar_nombre(self, nombre):
        """
        Devuelve el mensaje de error del nombre, o un texto vacío si está bien.
        """
        if nombre == "":
            return "El nombre es obligatorio."
        if len(nombre) < LARGO_MINIMO_NOMBRE or len(nombre) > LARGO_MAXIMO_NOMBRE:
            return (
                "El nombre debe tener entre " + str(LARGO_MINIMO_NOMBRE)
                + " y " + str(LARGO_MAXIMO_NOMBRE) + " caracteres."
            )
        for caracter in nombre:
            if not caracter.isalpha() and caracter != " ":
                return "El nombre solo puede tener letras y espacios."
        return ""

    def mensaje_telefono_ocupado(self, dueno):
        """
        Arma el mensaje cuando el teléfono ya pertenece a otra persona.
        Un usuario del sistema no se registra como cliente: se elegirá
        directamente cuando se cree una reserva.
        """
        if dueno["es_usuario"]:
            return (
                "Este teléfono es de " + dueno["nombre"] + ", que ya es usuario del sistema. "
                "Los usuarios no se registran como clientes: podrán elegirse "
                "directamente al crear una reserva."
            )
        return "Este teléfono ya está registrado a nombre de " + dueno["nombre"] + "."
