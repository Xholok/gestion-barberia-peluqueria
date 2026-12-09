# Gestión de reservas para barbería y peluquería

Aplicación de escritorio para que barberos y peluqueros gestionen sus clientes y turnos sin papel, evitando errores como el cruce de dos turnos.

Proyecto académico desarrollado en **Python** con **PySide6** (interfaz), **MySQL/MariaDB** (base de datos) y arquitectura **MVC**.

## Funcionalidades

| Funcionalidad | Módulo | Estado |
|---|---|---|
| Iniciar sesión (administrador, barbero o peluquero) | Acceso | Terminada |
| F-01 Registrar cliente | Gestión de clientes | Terminada |
| Consultar clientes (búsqueda y detalle) | Gestión de clientes | Terminada |
| Modificar cliente (desde Consultar clientes) | Gestión de clientes | Terminada |
| Eliminar cliente: desactivar o eliminar definitivamente (desde Consultar clientes) | Gestión de clientes | Terminada |
| F-02 Crear reserva | Gestión de reservas | Terminada |
| Agenda del día en el inicio (ver y confirmar los turnos de hoy) | Panel principal | Terminada |
| Estados automáticos (en proceso, finalizada, no asistió) | Gestión de reservas | Terminada |
| Cancelar o reprogramar citas (por cliente o rango de fechas; cancelar varias con motivo) | Gestión de reservas | Terminada |

Detalles importantes:

- **Teléfono internacional:** se elige el país (Colombia +57 por defecto) y se escribe el número. Se valida con la librería `phonenumbers` y se guarda en formato internacional (`+573001234567`).
- **Sin datos duplicados:** un usuario del sistema (barbero, peluquero o administrador) no se registra como cliente. Si su teléfono se escribe en el registro, el sistema avisa que ya es usuario. Cuando exista el módulo de reservas, el usuario se elegirá directamente.
- **Eliminar:** cualquier usuario puede *desactivar* un cliente (deja de salir en las búsquedas y se puede reactivar). Solo el **administrador** puede *eliminar definitivamente* sus datos (cuando el cliente lo pide, Ley 1581 de 2012), con doble confirmación.

- **Estados de la reserva:** toda reserva nace *Pendiente* y se confirma el mismo día desde la agenda del inicio. Después el programa la mueve solo: *En proceso* a su hora de inicio y *Finalizada* a su hora de fin. Si nadie la confirma, espera de 10 a 30 minutos (según el tiempo libre después del turno) y la pasa a *No asistió*, liberando el horario. Ver `docs/diagramas/estados_reserva.png`.
- **Cada barbero maneja su agenda:** un barbero o peluquero crea reservas para sí mismo; el administrador elige a quién asignarlas.
- **Reservas sin cruces:** se muestran las horas del día cada 20 minutos (y justo al terminar otro turno): libres en blanco, ocupadas en rojo y sin tiempo suficiente en gris. Solo se pueden elegir las libres dentro del horario laboral del barbero o peluquero, donde cabe todo el servicio. Al guardar se vuelve a revisar en la base de datos, con el barbero bloqueado mientras tanto, así dos usuarios no pueden tomar el mismo horario.
- **Reserva para clientes o usuarios:** se puede reservar a un cliente activo o a un usuario del sistema (por ejemplo, un barbero que se corta con otro), sin duplicar sus datos.

## Estructura del proyecto

```
bd/               Scripts SQL: barberia.sql (crear la base) y actualizaciones
modelo/           Acceso a la base de datos y datos de la sesión
vista/            Ventanas hechas con PySide6
controlador/      Reglas y validaciones; conecta las vistas con los modelos
pruebas/          Pruebas unitarias
docs/             Bitácora de cambios y diagramas (por ejemplo, los estados de una reserva)
main.py           Punto de entrada: abre el inicio de sesión y conecta las pantallas
crear_usuario.py  Script para crear usuarios del sistema (con contraseña cifrada)
requirements.txt  Lista de librerías que necesita el proyecto
```

Archivos principales del módulo de clientes:

| Capa | Archivo | Qué hace |
|---|---|---|
| Modelo | `modelo/cliente_modelo.py` | Guardar, listar, buscar, consultar, modificar, desactivar y eliminar clientes |
| Controlador | `controlador/validacion_telefono.py` | Valida y da formato a teléfonos de varios países |
| Controlador | `controlador/validacion_cliente.py` | Reglas del nombre, teléfono y observaciones (las comparten registrar y modificar) |
| Controlador | `controlador/cliente_controlador.py` | Registrar cliente |
| Controlador | `controlador/consulta_clientes_controlador.py` | Consultar: buscar, ver detalle, desactivar, reactivar y eliminar |
| Controlador | `controlador/modificar_cliente_controlador.py` | Modificar cliente |
| Vista | `vista/formulario_cliente.py` | Campos del cliente (los usan registrar y modificar) |
| Vista | `vista/pantalla_formulario_cliente.py` | Marco común de las pantallas de registrar y modificar |
| Vista | `vista/registro_cliente_vista.py`, `vista/modificar_cliente_vista.py` | Pantallas de registrar y modificar |
| Vista | `vista/consulta_clientes_vista.py` | Consultar clientes: búsqueda, tabla y panel de detalle |

Archivos principales del módulo de reservas:

| Capa | Archivo | Qué hace |
|---|---|---|
| Modelo | `modelo/reserva_modelo.py` | Servicios, barberos, personas, horario, agenda, guardar sin cruces y confirmar |
| Controlador | `controlador/calculo_disponibilidad.py` | Calcula las horas libres y propone horarios cercanos |
| Controlador | `controlador/crear_reserva_controlador.py` | Reglas de la pantalla de crear reserva |
| Controlador | `controlador/gestion_reservas_controlador.py` | Permisos del módulo |
| Vista | `vista/gestion_reservas_vista.py`, `vista/crear_reserva_vista.py` | Pantallas del módulo |

## Requisitos previos

- Python 3.12 o superior
- XAMPP (MySQL/MariaDB) con el usuario `root` sin contraseña
- Git

## Instalación (Windows)

1. Clonar el repositorio y entrar a la carpeta:

   ```
   git clone <enlace del repositorio>
   cd <carpeta del proyecto>
   ```

2. Crear y activar el entorno virtual, e instalar las librerías:

   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Encender **MySQL** en el panel de XAMPP.

4. Crear la base de datos: abrir `bd/barberia.sql` en MySQL Workbench y ejecutarlo.
   **Atención:** el script borra y vuelve a crear la base de datos `barberia`.

5. Crear al menos un usuario para iniciar sesión:

   ```
   python crear_usuario.py
   ```

Los barberos y peluqueros que crea `crear_usuario.py` quedan con horario de lunes a domingo, de 9:00 a. m. a 9:00 p. m., con almuerzo de 12:00 a 2:00 p. m.

Los servicios que trae `barberia.sql` son **de ejemplo**: cambie nombres y duraciones en la tabla `servicio` por los reales del local.

### Si ya tenía la base de datos de antes

Para no borrar los datos, ejecute en Workbench, **en orden y una sola vez cada uno**:

1. `bd/actualizacion_01_telefono_internacional.sql` (si no lo ha ejecutado).
2. `bd/actualizacion_02_reservas.sql`: crea las tablas de servicios, horarios y reservas, y da el horario por defecto a los barberos y peluqueros que ya existen.
3. `bd/actualizacion_03_horarios_y_duraciones.sql`: tabla de versión y primer ajuste de horarios.
4. `bd/actualizacion_04_horario_9_a_9.sql`: horario de 9 a. m. a 9 p. m. con almuerzo de 12 a 2, corte de 60 minutos.
5. `bd/actualizacion_05_estados_automaticos.sql`: estados *En proceso* y *Finalizada* de las reservas.
6. `bd/actualizacion_06_cancelar_reprogramar.sql`: guarda el motivo, la fecha y el usuario de cada cancelación.

Si falta alguno, el programa lo avisa al abrir y dice cuál ejecutar.

El script 01:

- agrega el prefijo `+57` a los teléfonos guardados con 10 dígitos,
- obliga a que todo teléfono nuevo esté en formato internacional,
- borra los registros de cliente que duplicaban a un usuario del sistema (la persona y su usuario se conservan),
- crea un índice para listar los clientes más rápido.

## Ejecutar la aplicación

Con el entorno virtual activo y MySQL encendido:

```
python main.py
```

## Ejecutar las pruebas unitarias

Desde la carpeta principal del proyecto:

```
python -m unittest discover -s pruebas -t . -v
```

Las pruebas no necesitan MySQL encendido: usan objetos de prueba en lugar de la base de datos real.

## Crear el ejecutable

```
pyinstaller Barberia.spec
```

El archivo `.spec` ya incluye `mysql.connector` y `phonenumbers`, que PyInstaller no encuentra solo.
También incluye la carpeta `recursos/` y pone `recursos/logo.ico` como icono del `.exe`.

El programa queda en `dist/Barberia/`: se abre con `Barberia.exe` y necesita la carpeta `_internal` que está a su lado (para compartirlo, se copia la carpeta `Barberia` completa). MySQL (XAMPP) debe estar encendido.

## Seguridad y datos personales

- Las contraseñas se guardan cifradas con **bcrypt**, nunca en texto plano.
- Las consultas usan parámetros para evitar **inyección SQL**.
- Solo se piden los datos necesarios del cliente (sin documento de identidad) y se exige su autorización de tratamiento de datos.
- El cliente puede pedir la eliminación de sus datos: el administrador lo hace desde *Eliminar cliente*.
