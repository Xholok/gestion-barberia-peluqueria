import mysql.connector

from modelo.texto_busqueda import nombre_completo, solo_digitos, escapar_like

ERROR_DUPLICADO = 1062
ERROR_REFERENCIA = 1451
ESTADOS_VALIDOS = ["Activo", "Inactivo"]
MINIMO_DIGITOS_BUSQUEDA_TELEFONO = 3


class TelefonoRepetidoError(Exception):
    """
    Se lanza cuando el teléfono ya pertenece a otra persona.
    """
    pass


class ClienteConReservasError(Exception):
    """
    Se lanza cuando se intenta eliminar definitivamente un cliente que tiene
    información relacionada (por ejemplo, reservas) y la base de datos no lo permite.
    """
    pass


class ClienteModelo:
    """
    Clase: ClienteModelo
    Descripción: Se encarga de los datos de los clientes en la base de datos:
    registrar, buscar, consultar el detalle, modificar, desactivar o reactivar
    y eliminar. Un usuario del sistema no se registra como cliente.
    Si no se puede usar la base de datos, avisa con un ConnectionError.
    """

    def generar_codigo(self, id_cliente):
        """
        Convierte el número interno del cliente en su código visible.
        Ejemplo: 1 se convierte en CL-0001.
        """
        return "CL-" + str(id_cliente).zfill(4)

    def buscar_por_telefono(self, telefono):
        """
        Busca en la tabla persona (usuarios y clientes) quién tiene ese teléfono.
        Devuelve un diccionario con el id de la persona, su nombre, si es cliente
        y si es usuario, o None si el teléfono no está registrado.
        """
        consulta = (
            "SELECT p.id_persona, p.nombres, p.apellidos, c.id_cliente, u.id_usuario "
            "FROM persona p "
            "LEFT JOIN cliente c ON c.id_persona = p.id_persona "
            "LEFT JOIN usuario u ON u.id_persona = p.id_persona "
            "WHERE p.telefono = %s"
        )
        fila = self.__consultar_una(consulta, (telefono,))
        if fila is None:
            return None
        return {
            "id_persona": fila[0],
            "nombre": nombre_completo(fila[1], fila[2]),
            "es_cliente": fila[3] is not None,
            "es_usuario": fila[4] is not None
        }

    def guardar_cliente(self, nombre, telefono, usa_whatsapp, observaciones,
                        autoriza_datos, id_usuario_registro):
        """
        Guarda a la persona y al cliente. Si algo falla, no queda nada
        guardado a medias. Devuelve un diccionario con el id de la persona,
        el código, la fecha y el nombre guardado.
        Lanza TelefonoRepetidoError si el teléfono ya es de otra persona.
        """
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()

            cursor.execute(
                "INSERT INTO persona (nombres, apellidos, telefono) VALUES (%s, NULL, %s)",
                (nombre, telefono)
            )
            id_persona = cursor.lastrowid

            cursor.execute(
                "INSERT INTO cliente (id_persona, usa_whatsapp, observaciones, "
                "autoriza_datos, id_usuario_registro) VALUES (%s, %s, %s, %s, %s)",
                (id_persona, usa_whatsapp, observaciones, autoriza_datos, id_usuario_registro)
            )
            id_cliente = cursor.lastrowid

            cursor.execute(
                "SELECT fecha_registro FROM cliente WHERE id_cliente = %s",
                (id_cliente,)
            )
            fecha_registro = cursor.fetchone()[0]

            conexion.commit()
            cursor.close()
        except mysql.connector.IntegrityError as error:
            self.__deshacer(conexion)
            if error.errno == ERROR_DUPLICADO:
                raise TelefonoRepetidoError()
            raise ConnectionError("No se pudo guardar el cliente")
        except mysql.connector.Error:
            self.__deshacer(conexion)
            raise ConnectionError("No se pudo guardar el cliente")
        finally:
            self.__cerrar(conexion)

        return {
            "id_persona": id_persona,
            "codigo": self.generar_codigo(id_cliente),
            "fecha_registro": fecha_registro,
            "nombre": nombre
        }

    def listar_clientes(self, texto_busqueda, limite, incluir_inactivos=False):
        """
        Devuelve una lista de clientes, cada uno con su id, nombre, teléfono y estado.
        - Sin texto: los registrados más recientemente.
        - Con letras: los clientes cuyo nombre (o alguna de sus palabras) empieza
          por ese texto. No distingue mayúsculas ni tildes.
        - Solo con números (al menos 3): los clientes cuyo teléfono contiene esos
          números, sin importar el prefijo del país.
        Por defecto no trae los clientes inactivos.
        """
        texto_busqueda = texto_busqueda.strip()

        consulta = (
            "SELECT c.id_cliente, p.nombres, p.apellidos, p.telefono, c.estado "
            "FROM cliente c "
            "INNER JOIN persona p ON p.id_persona = c.id_persona "
        )
        condiciones = []
        parametros = []

        if not incluir_inactivos:
            condiciones.append("c.estado = 'Activo'")

        if texto_busqueda != "":
            digitos = solo_digitos(texto_busqueda)
            if digitos is not None and len(digitos) >= MINIMO_DIGITOS_BUSQUEDA_TELEFONO:
                condiciones.append("p.telefono LIKE %s")
                parametros.append("%" + digitos + "%")
            else:
                texto_seguro = escapar_like(texto_busqueda)
                condiciones.append(
                    "(CONCAT_WS(' ', p.nombres, p.apellidos) LIKE %s "
                    "OR CONCAT_WS(' ', p.nombres, p.apellidos) LIKE %s)"
                )
                parametros.append(texto_seguro + "%")
                parametros.append("% " + texto_seguro + "%")

        if len(condiciones) > 0:
            consulta = consulta + "WHERE " + " AND ".join(condiciones) + " "

        consulta = consulta + "ORDER BY c.fecha_registro DESC, c.id_cliente DESC LIMIT %s"
        parametros.append(limite)

        filas = self.__consultar_varias(consulta, tuple(parametros))

        clientes = []
        for fila in filas:
            clientes.append({
                "id_cliente": fila[0],
                "nombre": nombre_completo(fila[1], fila[2]),
                "telefono": fila[3],
                "estado": fila[4]
            })
        return clientes

    def obtener_cliente(self, id_cliente):
        """
        Devuelve toda la información de un cliente, o None si no existe.
        """
        consulta = (
            "SELECT c.id_cliente, p.id_persona, p.nombres, p.apellidos, p.telefono, "
            "c.usa_whatsapp, c.observaciones, c.autoriza_datos, c.estado, "
            "c.fecha_registro, pr.nombres, pr.apellidos "
            "FROM cliente c "
            "INNER JOIN persona p ON p.id_persona = c.id_persona "
            "INNER JOIN usuario u ON u.id_usuario = c.id_usuario_registro "
            "INNER JOIN persona pr ON pr.id_persona = u.id_persona "
            "WHERE c.id_cliente = %s"
        )
        fila = self.__consultar_una(consulta, (id_cliente,))
        if fila is None:
            return None
        return {
            "id_cliente": fila[0],
            "id_persona": fila[1],
            "codigo": self.generar_codigo(fila[0]),
            "nombre": nombre_completo(fila[2], fila[3]),
            "telefono": fila[4],
            "usa_whatsapp": bool(fila[5]),
            "observaciones": fila[6] if fila[6] is not None else "",
            "autoriza_datos": bool(fila[7]),
            "estado": fila[8],
            "fecha_registro": fila[9],
            "registrado_por": nombre_completo(fila[10], fila[11])
        }

    def actualizar_cliente(self, id_cliente, nombre, telefono, usa_whatsapp, observaciones):
        """
        Cambia los datos de un cliente. El nombre y el teléfono están en la tabla
        persona; WhatsApp y observaciones, en la tabla cliente. Se cambian juntos:
        si algo falla, no queda nada a medias.
        Devuelve True si el cliente existía y se actualizó, False si no existe.
        Lanza TelefonoRepetidoError si el teléfono nuevo es de otra persona.
        """
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()

            cursor.execute(
                "SELECT id_persona FROM cliente WHERE id_cliente = %s FOR UPDATE",
                (id_cliente,)
            )
            fila = cursor.fetchone()
            if fila is None:
                conexion.rollback()
                cursor.close()
                return False
            id_persona = fila[0]

            cursor.execute(
                "UPDATE persona SET nombres = %s, apellidos = NULL, telefono = %s "
                "WHERE id_persona = %s",
                (nombre, telefono, id_persona)
            )
            cursor.execute(
                "UPDATE cliente SET usa_whatsapp = %s, observaciones = %s WHERE id_cliente = %s",
                (usa_whatsapp, observaciones, id_cliente)
            )

            conexion.commit()
            cursor.close()
        except mysql.connector.IntegrityError as error:
            self.__deshacer(conexion)
            if error.errno == ERROR_DUPLICADO:
                raise TelefonoRepetidoError()
            raise ConnectionError("No se pudo modificar el cliente")
        except mysql.connector.Error:
            self.__deshacer(conexion)
            raise ConnectionError("No se pudo modificar el cliente")
        finally:
            self.__cerrar(conexion)
        return True

    def cambiar_estado(self, id_cliente, estado):
        """
        Pone al cliente en estado Activo o Inactivo (desactivar no borra sus datos).
        Devuelve True si el cliente existe.
        """
        if estado not in ESTADOS_VALIDOS:
            raise ValueError("Estado no válido: " + str(estado))
        filas_afectadas = self.__ejecutar(
            "UPDATE cliente SET estado = %s WHERE id_cliente = %s",
            (estado, id_cliente)
        )
        return filas_afectadas > 0 or self.obtener_cliente(id_cliente) is not None

    def eliminar_definitivamente(self, id_cliente):
        """
        Borra al cliente y sus datos de persona (por ejemplo, cuando el cliente
        pide la eliminación de sus datos). La persona solo se borra si no es
        usuario del sistema. Devuelve True si el cliente existía.
        Lanza ClienteConReservasError si la base de datos no permite borrarlo
        porque tiene información relacionada.
        """
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()

            cursor.execute(
                "SELECT id_persona FROM cliente WHERE id_cliente = %s FOR UPDATE",
                (id_cliente,)
            )
            fila = cursor.fetchone()
            if fila is None:
                conexion.rollback()
                cursor.close()
                return False
            id_persona = fila[0]

            cursor.execute("DELETE FROM cliente WHERE id_cliente = %s", (id_cliente,))
            cursor.execute(
                "DELETE FROM persona WHERE id_persona = %s "
                "AND id_persona NOT IN (SELECT id_persona FROM usuario)",
                (id_persona,)
            )

            conexion.commit()
            cursor.close()
        except mysql.connector.IntegrityError as error:
            self.__deshacer(conexion)
            if error.errno == ERROR_REFERENCIA:
                raise ClienteConReservasError()
            raise ConnectionError("No se pudo eliminar el cliente")
        except mysql.connector.Error:
            self.__deshacer(conexion)
            raise ConnectionError("No se pudo eliminar el cliente")
        finally:
            self.__cerrar(conexion)
        return True

    # ------------------------------------------------------------------
    # Apoyo interno: conexión y consultas
    # ------------------------------------------------------------------
    def __conectar(self):
        """
        sql_mode estricto: si un dato no cabe en su columna, MySQL da error en
        vez de cortarlo en silencio (XAMPP viene sin modo estricto).
        """
        return mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="",
            database="barberia",
            use_pure=True,
            sql_mode="STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION"
        )

    def __consultar_una(self, consulta, parametros):
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()
            cursor.execute(consulta, parametros)
            fila = cursor.fetchone()
            cursor.close()
        except mysql.connector.Error:
            raise ConnectionError("No se pudo acceder a la base de datos")
        finally:
            self.__cerrar(conexion)
        return fila

    def __consultar_varias(self, consulta, parametros):
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()
            cursor.execute(consulta, parametros)
            filas = cursor.fetchall()
            cursor.close()
        except mysql.connector.Error:
            raise ConnectionError("No se pudo acceder a la base de datos")
        finally:
            self.__cerrar(conexion)
        return filas

    def __ejecutar(self, consulta, parametros):
        conexion = None
        try:
            conexion = self.__conectar()
            cursor = conexion.cursor()
            cursor.execute(consulta, parametros)
            filas_afectadas = cursor.rowcount
            conexion.commit()
            cursor.close()
        except mysql.connector.Error:
            self.__deshacer(conexion)
            raise ConnectionError("No se pudo acceder a la base de datos")
        finally:
            self.__cerrar(conexion)
        return filas_afectadas

    def __deshacer(self, conexion):
        if conexion is not None and conexion.is_connected():
            conexion.rollback()

    def __cerrar(self, conexion):
        if conexion is not None and conexion.is_connected():
            conexion.close()
