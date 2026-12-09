import mysql.connector

LARGO_MINIMO_TELEFONO = 16

# Actualizaciones que se controlan con la tabla version_bd (desde la 03).
# Para agregar una nueva: crear el script, que anote su número en version_bd,
# y añadirlo a esta lista.
ACTUALIZACIONES_CON_VERSION = [
    (3, "bd/actualizacion_03_horarios_y_duraciones.sql",
     "falta la tabla de versión y el primer ajuste de horarios"),
    (4, "bd/actualizacion_04_horario_9_a_9.sql",
     "falta el horario de 9 a. m. a 9 p. m. con almuerzo de 12 a 2 y las duraciones nuevas"),
    (5, "bd/actualizacion_05_estados_automaticos.sql",
     "faltan los estados En proceso y Finalizada de las reservas"),
    (6, "bd/actualizacion_06_cancelar_reprogramar.sql",
     "falta guardar el motivo, la fecha y el usuario de cada cancelación")
]


class VerificacionBaseDatos:
    """
    Clase: VerificacionBaseDatos
    Descripción: Al abrir el programa revisa si a la base de datos le falta
    alguno de los scripts de actualización de la carpeta bd. Sirve para que,
    si alguien descarga el código nuevo pero tiene la base de datos vieja,
    el programa avise en vez de guardar datos cortados o fallar más adelante.
    """

    def revisar_actualizaciones_pendientes(self):
        """
        Devuelve la lista de scripts que faltan, cada uno con el motivo.
        Lista vacía si la base de datos está al día.
        Si no se puede conectar, lanza ConnectionError.
        """
        pendientes = []
        largo_telefono = self.__consultar_valor(
            "SELECT CHARACTER_MAXIMUM_LENGTH FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = 'barberia' AND TABLE_NAME = 'persona' "
            "AND COLUMN_NAME = 'telefono'"
        )
        if largo_telefono is not None and largo_telefono < LARGO_MINIMO_TELEFONO:
            pendientes.append({
                "script": "bd/actualizacion_01_telefono_internacional.sql",
                "motivo": "los teléfonos solo admiten " + str(largo_telefono)
                          + " caracteres y se cortarían al guardar con el prefijo del país"
            })

        tablas_reserva = self.__consultar_valor(
            "SELECT COUNT(*) FROM information_schema.TABLES "
            "WHERE TABLE_SCHEMA = 'barberia' AND TABLE_NAME = 'reserva'"
        )
        if tablas_reserva == 0:
            pendientes.append({
                "script": "bd/actualizacion_02_reservas.sql",
                "motivo": "faltan las tablas del módulo de reservas"
            })

        version = self.__version_actual()
        for numero, script, motivo in ACTUALIZACIONES_CON_VERSION:
            if version < numero:
                pendientes.append({"script": script, "motivo": motivo})
        return pendientes

    def __version_actual(self):
        """
        Lee el número de la última actualización aplicada (tabla version_bd).
        Si la tabla no existe, la base es anterior a la actualización 03.
        """
        existe_tabla = self.__consultar_valor(
            "SELECT COUNT(*) FROM information_schema.TABLES "
            "WHERE TABLE_SCHEMA = 'barberia' AND TABLE_NAME = 'version_bd'"
        )
        if existe_tabla == 0:
            return 0
        version = self.__consultar_valor("SELECT MAX(numero) FROM version_bd")
        if version is None:
            return 0
        return version

    def __consultar_valor(self, consulta):
        conexion = None
        try:
            conexion = mysql.connector.connect(
                host="127.0.0.1",
                user="root",
                password="",
                database="barberia",
                use_pure=True
            )
            cursor = conexion.cursor()
            cursor.execute(consulta)
            fila = cursor.fetchone()
            cursor.close()
        except mysql.connector.Error:
            raise ConnectionError("No se pudo acceder a la base de datos")
        finally:
            if conexion is not None and conexion.is_connected():
                conexion.close()
        if fila is None:
            return None
        return fila[0]
