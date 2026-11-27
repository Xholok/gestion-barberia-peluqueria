import bcrypt
import mysql.connector

from controlador.validacion_telefono import ValidadorTelefono, PAIS_POR_DEFECTO

ROLES_CON_AGENDA = ["barbero", "peluquero"]
DIAS_LABORALES = [1, 2, 3, 4, 5, 6, 7]
# Jornada por defecto, todos los días: de 9:00 a. m. a 9:00 p. m., con almuerzo
# de 12:00 a 2:00 p. m. Cada barbero organiza después los días que trabaja distinto.
FRANJAS_POR_DEFECTO = [("09:00:00", "12:00:00"), ("14:00:00", "21:00:00")]


def pedir_dato_obligatorio(mensaje):
    """
    Pide un dato por teclado y lo vuelve a pedir mientras esté vacío.
    """
    dato = input(mensaje).strip()
    while dato == "":
        print("Este dato es obligatorio.")
        dato = input(mensaje).strip()
    return dato


def pedir_telefono():
    """
    Pide el país y el número, y los vuelve a pedir hasta que formen un teléfono
    válido. Devuelve el teléfono en formato internacional (por ejemplo +573001234567),
    igual que se guardan los teléfonos de los clientes.
    """
    validador = ValidadorTelefono()
    codigos = []
    for pais in validador.obtener_paises():
        codigos.append(pais["codigo"])
        print("  " + pais["codigo"] + " = " + pais["nombre"])

    while True:
        codigo_pais = input("País del teléfono (Enter = " + PAIS_POR_DEFECTO + "): ").strip().upper()
        if codigo_pais == "":
            codigo_pais = PAIS_POR_DEFECTO
        if codigo_pais not in codigos:
            print("Escriba uno de los códigos de la lista.")
            continue
        numero = input("Teléfono (sin el prefijo del país): ").strip()
        resultado = validador.normalizar(codigo_pais, numero)
        if resultado["telefono"] is not None:
            return resultado["telefono"]
        print(resultado["mensaje"])


def pedir_rol():
    """
    Pide el rol y lo vuelve a pedir hasta que sea uno de los tres que existen.
    """
    roles_validos = ["administrador", "barbero", "peluquero"]
    rol = input("Rol (administrador / barbero / peluquero): ").strip().lower()
    while rol not in roles_validos:
        print("Escriba exactamente: administrador, barbero o peluquero.")
        rol = input("Rol (administrador / barbero / peluquero): ").strip().lower()
    return rol


def crear_usuario(nombres, apellidos, telefono, nombre_usuario, contrasena, rol):
    """
    Guarda en la base de datos a la persona y a su usuario.
    La contraseña nunca se guarda tal cual: se convierte en hash con bcrypt.
    Si algo falla, no queda nada guardado a medias.
    """
    hash_contrasena = bcrypt.hashpw(
        contrasena.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    conexion = mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",
        database="barberia",
        use_pure=True,
        sql_mode="STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION"
    )
    cursor = conexion.cursor()

    try:
        # Buscar el id del rol escrito
        cursor.execute("SELECT id_rol FROM rol WHERE nombre_rol = %s", (rol,))
        fila_rol = cursor.fetchone()

        if fila_rol is None:
            print("Ese rol no existe en la base de datos.")
            return

        id_rol = fila_rol[0]

        # Primero se guarda la persona
        cursor.execute(
            "INSERT INTO persona (nombres, apellidos, telefono) VALUES (%s, %s, %s)",
            (nombres, apellidos, telefono)
        )
        id_persona = cursor.lastrowid

        # Después el usuario, enlazado a esa persona
        cursor.execute(
            "INSERT INTO usuario (id_persona, nombre_usuario, contrasena_hash, id_rol) "
            "VALUES (%s, %s, %s, %s)",
            (id_persona, nombre_usuario, hash_contrasena, id_rol)
        )
        id_usuario = cursor.lastrowid

        # Los barberos y peluqueros atienden turnos: se les da el horario por
        # defecto (todos los días de 9:00 a. m. a 9:00 p. m., almuerzo de 12 a 2 p. m.)
        if rol in ROLES_CON_AGENDA:
            for dia in DIAS_LABORALES:
                for franja in FRANJAS_POR_DEFECTO:
                    cursor.execute(
                        "INSERT INTO horario_laboral (id_usuario, dia_semana, hora_inicio, hora_fin) "
                        "VALUES (%s, %s, %s, %s)",
                        (id_usuario, dia, franja[0], franja[1])
                    )

        conexion.commit()
        print("Usuario creado correctamente.")

    except mysql.connector.IntegrityError:
        conexion.rollback()
        print("No se pudo crear: ese teléfono o ese nombre de usuario ya existen.")
    except mysql.connector.Error as error:
        conexion.rollback()
        print("No se pudo crear el usuario:", error)
    finally:
        cursor.close()
        conexion.close()


def main():
    print("=== Crear usuarios ===")
    seguir = "s"

    while seguir == "s":
        nombres = pedir_dato_obligatorio("Nombres: ")
        apellidos = input("Apellidos (Enter si no tiene): ").strip()
        if apellidos == "":
            apellidos = None
        telefono = pedir_telefono()
        nombre_usuario = pedir_dato_obligatorio("Nombre de usuario: ")
        contrasena = pedir_dato_obligatorio("Contraseña: ")
        rol = pedir_rol()

        crear_usuario(nombres, apellidos, telefono, nombre_usuario, contrasena, rol)

        seguir = input("¿Crear otro usuario? (s/n): ").strip().lower()


if __name__ == "__main__":
    main()