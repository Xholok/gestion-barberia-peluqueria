# Bitácora de cambios

Registro de lo que se hace en el proyecto: qué cambió, por qué y qué documentos hay que actualizar.
Sirve de base para los md de cada funcionalidad, los diagramas, el backlog de Jira y los Sprint Review.

Formato de cada entrada: fecha, qué se hizo, por qué, archivos principales y documentos por actualizar.

---

## 26/11/2026 - Agenda del día en el inicio y estados automáticos de las reservas

**Qué se hizo**
1. **Agenda del día en el panel principal**: en "Turnos del día" se ven los turnos de hoy, con
   la hora, el cliente, el servicio y el estado en color. El barbero o peluquero ve los suyos; el
   administrador ve los de todos, con el nombre del barbero. Las reservas **pendientes** tienen el
   botón **Confirmar**. Desde el inicio **solo** se confirma: cancelar y reprogramar se harán en
   su propia función.
2. **Toda reserva nace Pendiente**: se quitó el botón Confirmar de Crear reserva. Solo se
   confirma **el mismo día de la reserva**; la base de datos lo exige al guardar, no solo la pantalla.
3. **Estados automáticos** (`ActualizacionEstadosReservas`):
   - Confirmada → **En proceso** a la hora de inicio → **Finalizada** a la hora de fin.
   - Pendiente al llegar la hora de inicio: se espera un tiempo; si nadie la confirma, pasa a
     **No asistió** y libera el horario.
   - **Tiempo de espera** = minutos libres después del turno (hasta el siguiente turno, el almuerzo
     o el cierre), mínimo 10 y máximo 30. Con turno seguido se esperan 10 min; con 20 min libres, 20;
     con la tarde libre, 30.
   - El programa revisa cada minuto mientras está abierto, y al abrirse pone al día lo que pasó
     mientras estuvo cerrado. Se puede ejecutar desde varios computadores sin problema.
4. **Gestión de reservas** queda con *Crear reserva* y *Cancelar o reprogramar* (próximamente).
   Se quitaron "Agenda del día" (ahora está en el inicio) y "Cerrar turno" (ahora es automático).
5. **Base de datos** (script 05): estados `En proceso` y `Finalizada` (antes `Realizada`), e índice
   `(estado, fecha)` para la revisión de cada minuto.
6. **Todos los scripts SQL empiezan con `SET NAMES utf8mb4;`**. Al probar apareció un error:
   ejecutado con el programa `mysql` de consola, la tilde de "No asistió" quedaba dañada y el
   cambio de estado fallaba. Workbench no tiene el problema, pero otra herramienta sí.

**Decisiones (cambios respecto a la idea original)**
- Cuando el cliente no llega se usa **"No asistió"** en vez de "Cancelada": permite saber quién
  falta (por ejemplo, para ver clientes que faltan seguido) y distinguirlo de una cancelación real.
- "Autónomo" en un programa de escritorio significa que lo hace el programa, no una persona. La
  alternativa (eventos de MySQL) exige activar el programador de eventos en cada XAMPP; se descartó.

**Limitaciones conocidas (para las próximas funciones)**
- Si una reserva **confirmada** no llega, pasa sola a Finalizada. Corregirla le corresponde a
  cancelar/reprogramar (o a una opción "marcar no asistió").
- Si el cliente llega tarde y se confirma dentro del tiempo de espera, el turno se finaliza a su
  hora de fin programada, aunque el servicio termine un poco después.
- Si llega alguien sin reserva y hay una pendiente esperando, hoy no se puede liberar ese horario
  antes de tiempo: lo resolverá *cancelar*.
- Los estados automáticos solo avanzan con el programa abierto en algún computador.

**Archivos**: `controlador/actualizacion_estados_reservas.py` (nuevo),
`controlador/calculo_disponibilidad.py` (`minutos_de_espera`), `controlador/panel_principal_controlador.py`,
`controlador/crear_reserva_controlador.py`, `modelo/reserva_modelo.py`, `vista/panel_principal_vista.py`,
`vista/gestion_reservas_vista.py`, `vista/crear_reserva_vista.py`, `main.py`, `bd/barberia.sql`,
`bd/actualizacion_05_estados_automaticos.sql` (nuevo), los demás scripts SQL (`SET NAMES`),
`modelo/verificacion_base_datos.py`, pruebas, `docs/diagramas/estados_reserva.puml` (nuevo).

**Pruebas**: 249 aprobadas. Probado con la base real y el reloj fijo a las 10:15: una confirmada
de 9 a 10 queda Finalizada, una de 10 a 11 En proceso, una pendiente con turno seguido No asistió,
una pendiente con libre hasta el almuerzo sigue esperando hasta las 10:20. Confirmar funciona solo
el día de la reserva y solo para el propio barbero (o el administrador). También se probó con el
programa completo que el reloj refresca la agenda solo.

**Documentos por actualizar**
- [x] md F-02 (estados, agenda del inicio, decisiones).
- [x] Diagrama de estados de la reserva (nuevo) y diagrama de clases (EstadoReserva).
- [ ] Plantilla y Jira: RF-40 (nace Pendiente), RF-41 (confirmar el mismo día, desde el inicio),
  requisitos nuevos de estados automáticos y tiempo de espera.
- [ ] Backlog: cancelar o reprogramar (incluye liberar una pendiente que está esperando y
  corregir una confirmada que no llegó).

---

## 26/11/2026 - Corrección con datos reales: horario de 9 a 9 y colores en los horarios

**Qué se hizo**
1. **Horario**: todos los días (lunes a domingo) de 9:00 a. m. a 9:00 p. m., con almuerzo
   de 12:00 a 2:00 p. m. (franjas 9:00-12:00 y 14:00-21:00). En la realidad el domingo termina
   más temprano y el lunes tiene otro horario; por ahora todos usan el mismo rango y cada barbero
   organiza su caso.
2. **Duraciones**: un corte dura de 1 hora a 1 hora y media; se usa **1 hora**. Corte y barba,
   90 min (60 + 30). Barba (30) y tinte (90) siguen aproximados.
3. **Colores en los botones de hora**: antes, una hora reservada desaparecía de la lista y solo se
   veía en la agenda. Ahora se muestran todas las horas del día:
   - **blanco**: libre, se puede elegir;
   - **rojo**: ocupado (ya hay un turno a esa hora); al pasar el mouse dice de quién y a qué hora;
   - **gris**: libre, pero el servicio no alcanza a terminar antes del siguiente turno, del
     almuerzo o del cierre.
   Debajo hay una leyenda con los tres colores. El mensaje cuenta solo los horarios libres.
4. **Script `bd/actualizacion_04_horario_9_a_9.sql`** (versión 4). La verificación al abrir ahora
   usa una lista de actualizaciones (`ACTUALIZACIONES_CON_VERSION`): para agregar una nueva solo
   se añade una línea.

**Por qué**
- Datos reales del compañero que conoce el oficio.
- Ver lo ocupado en otro color evita que el barbero piense que el sistema "perdió" horas, y
  le deja ver de un vistazo cómo está su día.

**Decisión por revisar**: con cortes de 1 a 1,5 horas se eligió 1 hora. Si los cortes suelen
pasar de la hora, conviene 90 minutos para no quedarse corto (se cambia en la tabla `servicio`).

**Base de datos**: ejecutar `bd/actualizacion_04_horario_9_a_9.sql` (después de la 01, 02 y 03).
Reemplaza el horario de todos los barberos y peluqueros (aún no hay pantalla para personalizarlo)
y no toca las reservas.

**Archivos**: `controlador/calculo_disponibilidad.py` (nuevo método `estado_de_horarios`),
`controlador/crear_reserva_controlador.py`, `vista/crear_reserva_vista.py`, `crear_usuario.py`,
`bd/barberia.sql`, `bd/actualizacion_04_horario_9_a_9.sql` (nuevo),
`modelo/verificacion_base_datos.py`, pruebas.

**Pruebas**: 212 aprobadas. Probado con la base real: después de crear reservas a las 10:00 y a
las 3:00 p. m., esas horas salen en rojo con el nombre del cliente.

**Documentos por actualizar**
- [x] md F-02.
- [ ] Plantilla y Jira: RF-32 (se muestran también las horas ocupadas, en otro color) y RF-33
  (horario de 9 a 9 con almuerzo de 12 a 2).
- [ ] Backlog: pantalla para que cada barbero ajuste su horario (domingo, lunes).

---

## 26/11/2026 - Ajustes a Crear reserva (revisión de Juan)

**Qué se hizo**
1. **Listas sin opción "Elija..."**: Servicio y Barbero o peluquero muestran un texto de ayuda
   gris dentro del campo (como el teléfono del registro) mientras no se elige nada.
2. **El barbero o peluquero crea reservas para su propia agenda**: ya no elige responsable; en
   su lugar ve "Atiende: <su nombre> (usted)". Tampoco se encuentra a sí mismo al buscar a la persona.
   El **administrador** sí conserva la lista, porque no atiende turnos y, si no, no podría crear reservas.
3. **Duraciones**: corte de cabello 40 min (dato del equipo); corte y barba 70 min (40 + 30 de barba).
   Barba (30) y tinte (90) siguen siendo de ejemplo.
4. **Horario**: lunes a sábado de 8:00 a. m. a 9:00 p. m., con almuerzo de 1:00 a 2:00 p. m.
   (dos franjas: 8:00-13:00 y 14:00-21:00).
5. **Turnos cada 20 minutos** (antes 30) y, además, a la hora exacta en que termina otro turno.
   Con cortes de 40 min y turnos cada 30 quedaban huecos de 20 min sin poder usarse.
6. **Tabla `version_bd`**: cada script de actualización anota su número y el programa la revisa
   al abrir. Así se detectan actualizaciones que solo cambian datos, no la estructura.

**Por qué**
- El barbero que usa la app maneja su propia agenda; reservar en la agenda de otro le corresponde
  a ese otro o al administrador.
- Los tiempos y la jornada se ajustan a lo que dijo el compañero que conoce el oficio.

**Cambio de requisito**: RF-28 decía "el sistema debe permitir que el usuario seleccione el barbero
o peluquero responsable". Ahora solo el administrador lo selecciona; para barberos y peluqueros
es automático. Hay que actualizar RF-28 en la plantilla y en Jira.

**Archivos**: `controlador/crear_reserva_controlador.py`, `controlador/calculo_disponibilidad.py`,
`vista/crear_reserva_vista.py`, `crear_usuario.py`, `bd/barberia.sql`,
`bd/actualizacion_03_horarios_y_duraciones.sql` (nuevo), `modelo/verificacion_base_datos.py`, pruebas.

**Base de datos**: ejecutar `bd/actualizacion_03_horarios_y_duraciones.sql` (después de la 01 y la 02).
Solo cambia los horarios que tienen el valor por defecto exacto (8:00-18:00) y los servicios que
tienen la duración de ejemplo; lo que se haya cambiado a mano se respeta.

**Pruebas**: 204 aprobadas. Probado con la base real como barbero y como administrador.

**Documentos por actualizar**
- [x] md F-02 (criterios y decisiones).
- [ ] Plantilla y Jira: RF-28 (responsable automático para barbero o peluquero), RF-33 (horario con
  almuerzo hasta las 9 p. m.).
- [ ] Diagrama de secuencia de crear reserva: el responsable sale de la sesión si es barbero o peluquero.
- [ ] Sprint Review.

---

## 26/11/2026 - Error: los teléfonos se cortaban al modificar

**Qué pasó**
- Al modificar un cliente, el teléfono se guardaba cortado. Por ejemplo, `+573206761234`
  quedaba como `+573206761` y se mostraba `+57 3206761`.

**Causa**
- La base de datos no tenía aplicada `bd/actualizacion_01_telefono_internacional.sql`:
  la columna `persona.telefono` seguía siendo `VARCHAR(10)`.
- El formato internacional ocupa más (`+57` + 10 dígitos = 13 caracteres). MySQL de XAMPP
  viene **sin modo estricto**: en vez de dar error, guardaba los 10 primeros caracteres
  y solo dejaba una advertencia que nadie ve.
- Los clientes que no se modificaron seguían con 10 dígitos sin `+57` (por eso se veían distintos).

**Solución**
- Ejecutar `bd/actualizacion_01_telefono_internacional.sql` y luego `bd/actualizacion_02_reservas.sql`.
- Los teléfonos que ya se cortaron no se pueden recuperar: hay que escribirlos otra vez con Modificar.

**Segundo tropiezo al aplicar la solución**
- Al ejecutar el script 01 en Workbench salió el error 1175 en el `UPDATE`. Workbench trae
  activado el "modo de actualización segura", que bloquea UPDATE y DELETE sobre varias filas.
- Se agregó `SET SQL_SAFE_UPDATES = 0;` al inicio del script y `= 1` al final. Volver a
  ejecutarlo completo es seguro aunque el paso 1 ya se hubiera aplicado.

**Prevención (cambios en el código)**
- Todas las conexiones usan `sql_mode` estricto: si un dato no cabe, MySQL da error y no
  guarda nada, en lugar de cortarlo en silencio.
- Nueva clase `VerificacionBaseDatos`: al abrir el programa revisa si faltan scripts de
  actualización. Si falta alguno, avisa cuáles ejecutar y en qué orden, y no deja seguir.
  Esto también protege a los compañeros que descarguen el código nuevo con una base vieja.

**Archivos**: `modelo/verificacion_base_datos.py` (nuevo), `main.py`, `modelo/cliente_modelo.py`,
`modelo/reserva_modelo.py`, `modelo/verificacion_login.py`, `crear_usuario.py`,
`pruebas/test_verificacion_base_datos.py` (nuevo).

**Pruebas**: 196 aprobadas. Se reprodujo el error con una base vieja en modo no estricto;
con el cambio, el dato se rechaza y el programa avisa al abrir.

**Lección**: cuando cambia la estructura de la base de datos, el cambio debe ir con su
script de actualización, y el programa debe comprobar que se aplicó.

**Documentos por actualizar**
- [ ] Sprint Review / Retrospectiva: incidente y cómo se previno.

---

## 26/11/2026 - Gestión de clientes queda con dos opciones: Registrar y Consultar

**Qué se hizo**
- Se quitaron las tarjetas Modificar y Eliminar del menú de Gestión de clientes.
- "Buscar cliente" pasa a llamarse **"Consultar clientes"**. Desde ahí se modifica, desactiva,
  reactiva o elimina, después de elegir al cliente.
- Se renombraron las clases `ListaClientesVista` → `ConsultaClientesVista` y
  `ListaClientesControlador` → `ConsultaClientesControlador`, con sus archivos.
- El botón de volver de Modificar ahora dice "Volver a Consultar clientes".

**Por qué**
- Las tres tarjetas (Buscar, Modificar, Eliminar) abrían la misma pantalla: eran entradas
  repetidas. Para modificar o eliminar siempre hay que encontrar al cliente primero.
- Se evaluó separar cada acción en su propia pantalla, pero obligaba a repetir el buscador
  tres veces. Se eligió el patrón lista-detalle (una consulta con acciones).
- Modificar y eliminar siguen siendo funcionalidades propias: en casos de uso **extienden** a Consultar.

**Archivos**: `vista/gestion_clientes_vista.py`, `vista/consulta_clientes_vista.py`,
`controlador/gestion_clientes_controlador.py`, `controlador/consulta_clientes_controlador.py`,
`vista/modificar_cliente_vista.py`, `main.py`, pruebas.
Se borran: `vista/lista_clientes_vista.py`, `controlador/lista_clientes_controlador.py`,
`pruebas/test_lista_clientes_controlador.py`.

**Pruebas**: 191 aprobadas; recorrido de pantallas probado con la base de datos real.

**Documentos por actualizar**
- [x] md "Consultar, modificar y eliminar cliente" (sección 0 explica el cambio).
- [x] Diagrama de casos de uso de Gestión de clientes con `<<extend>>`.
- [ ] Jira: renombrar la historia "Buscar cliente" a "Consultar clientes".
- [ ] Diagramas de secuencia de modificar y eliminar: empiezan en Consultar clientes.
- [ ] Sprint Review: mencionar el cambio y el porqué.

---

## 22/11/2026 - F-02 Crear reserva

**Qué se hizo**
- Tablas nuevas: `servicio`, `horario_laboral` y `reserva`. Script de actualización
  `bd/actualizacion_02_reservas.sql`.
- Pantallas Gestión de reservas (Crear reserva activa; las demás "Próximamente") y Crear reserva,
  con un panel lateral que muestra la reserva creada y la agenda del barbero.
- Horas libres cada 30 minutos, dentro del horario laboral, sin cruces. Al guardar se vuelve
  a revisar con el barbero bloqueado (`SELECT ... FOR UPDATE`).
- Confirmar reserva desde el panel lateral (RF-41).
- "+ Cliente nuevo" abre el registro y vuelve con el cliente elegido (RF-22).
- La reserva se hace a nombre de una persona: un cliente activo o un usuario del sistema.
- `crear_usuario.py` da horario por defecto (lunes a sábado, 8:00 a 18:00) a barberos y peluqueros.
- `TarjetaOpcion` pasó a su propio archivo; las funciones de búsqueda pasaron a `modelo/texto_busqueda.py`.

**Decisiones por revisar**
- El administrador también puede crear reservas (RF-25 decía solo barbero/peluquero),
  pero no aparece como responsable (RF-28).
- Servicios de ejemplo, sin precio.
- Se rechaza si la persona ya tiene otro turno a esa hora, o si el barbero se elige a sí mismo.

**Pruebas**: 191 aprobadas; 6 reservas simultáneas al mismo horario → solo se guarda 1.

**Documentos por actualizar**
- [x] md F-02 Crear reserva.
- [x] Diagrama de clases (Reserva, Servicio y HorarioLaboral implementados).
- [ ] Diagramas de casos de uso y secuencia de F-02.
- [ ] Jira: marcar los RF-25 a RF-47 implementados.
- [ ] Sprint Review.

---

## 22/11/2026 - Clientes: teléfono internacional, sin duplicar usuarios, buscar/modificar/eliminar

**Qué se hizo**
- Teléfono con lista de países (Colombia por defecto) y número, validado con `phonenumbers`
  y guardado en formato internacional (+573001234567). Script `bd/actualizacion_01_telefono_internacional.sql`.
- Se quitó la vinculación usuario-cliente: un usuario del sistema ya no se registra como
  cliente (era duplicación de datos). En reservas se elige directamente.
- Buscar cliente con panel de detalle; Modificar cliente; Eliminar (desactivar o
  definitivamente, esto último solo el administrador).
- Colores propios para cada tarjeta.

**Documentos por actualizar**
- [x] md HU-01 (sin vinculación, teléfono internacional).
- [x] Diagrama de clases (Reserva asociada a Persona).
- [ ] Análisis HU-01 y CU-001 (.docx) y Excel: quitar la vinculación y el teléfono de 10 dígitos.

## 2026-11-27 — Backlog en Jira (proyecto GES)

- Se crearon los sprints **GES Sprint 2** (6–13 nov, «Terminar registrar cliente y consultar clientes») y **GES Sprint 3** (13–27 nov, «Modificar y eliminar cliente, teléfono internacional, crear reserva, agenda del día y estados automáticos»).
- Sprint 2: GES-11 a GES-21, GES-23 a GES-27 (registrar cliente) y GES-29 a GES-32 (consultar clientes).
- Sprint 3: GES-22, GES-33 a GES-44 (clientes: teléfono internacional, no duplicar usuarios, modificar, desactivar/reactivar, eliminar definitivo, integridad de la BD) y GES-45 a GES-74 (Crear reserva RF-25 a RF-47 ajustados, RNF-06, agenda del día, estados automáticos, «No asistió»).
- Todo quedó en «Por hacer»; no se cambió ningún estado ni se iniciaron o cerraron sprints.
- GES-8 y GES-9 (teléfono de 10 dígitos que empieza por 3) quedan reemplazados por GES-33; se dejan en revisión para que el equipo decida.
- Pendiente: RNF-04 y RNF-05 de la plantilla no se subieron porque no se tenía su texto exacto.

## 2026-11-27 (2) — Ajuste del backlog en Jira

- GES-8 y GES-9 cerrados con comentario «reemplazado por GES-33».
- Los requisitos de registrar cliente (GES-11 a 21, 23 a 27) volvieron al Sprint 1, donde estaban.
- Sprint 2 queda solo con Consultar clientes (GES-29 a 32), objetivo «Consultar clientes».
- Sprint 3 se compactó de 43 a 19 historias (GES-22 y GES-33 a 50), uniendo requisitos que estaban muy partidos; se quitaron los que eran obvios (p. ej. «guardar en MySQL»).
- GES-51 a GES-74 sobran: quedaron en el backlog para borrarlos desde Jira.

## 2026-11-27 (3) — Diagramas y exposición de avance

- Diagrama de clases general corregido (`docs/diagramas/diagrama_clases.puml`):
  - Se quitaron las subclases Administrador, Barbero y Peluquero: no tenían atributos ni acciones propias, solo cambiaban permisos. El rol queda como atributo del usuario (clase Rol con sus permisos), igual que en la base de datos.
  - Persona es cliente **o** usuario ({xor}): un usuario no se registra como cliente. La reserva va a nombre de la persona.
  - Se quitó `activo` de Usuario (no existe en la BD) y se actualizaron los estados de la reserva.
- Casos de uso y secuencia para Consultar clientes y Crear reserva (4 diagramas nuevos).
- Presentación de avance (12 diapositivas) para exponer los Sprints 2 y 3.

## 2026-12-01 — Verificación de «No asistió» y diagrama de clases ordenado

- Simulación contra MariaDB real con reloj fijo: Pendiente pasa a «No asistió» en el minuto exacto (espera 15 min con hueco de 15; 10 min con turno pegado; 30 min con la tarde libre), el horario queda libre de nuevo, al abrir al día siguiente se pone todo al día y una segunda llamada no cambia nada. Todo correcto.
- Diagrama de clases reorganizado: líneas sin cruces innecesarios, `{xor}` en las dos asociaciones «es» de Persona y explicado en la leyenda.
- Pruebas automáticas: 248 (se quitaron las 2 de la pantalla vieja de lista de clientes). Corregido en la exposición.

## 2026-12-01 (2) — Dos sprints y diagramas limpios

- Jira pasa a dos sprints (lo que pide el profesor):
  - Sprint 1 (30 oct – 6 nov): registrar cliente y la primera parte de consultar clientes (GES-29 a 32: búsqueda y detalle).
  - Sprint 2 (6 – 27 nov): terminar consultar clientes (modificar, desactivar, eliminar), teléfono internacional y crear reserva con agenda y estados (GES-22, GES-33 a 50).
  - GES Sprint 3 quedó vacío; se borra desde Jira.
- Diagramas sin textos ajenos al esquema: sin leyenda en el de clases, sin «(precondición…)» en los casos de uso y sin «(espera 300 ms)» en la secuencia.
- Exposición: se quitó «Cómo sabemos que funciona» (se dirá de palabra) y los textos bajo los diagramas; portada y recorrido hablan de Sprint 1 y Sprint 2.

## 2026-12-03 — Logo y ejecutable

- Logo de la barbería en `recursos/logo.png` y `recursos/logo.ico` (tamaños de 16 a 256 px).
- `vista/recursos.py`: encuentra los recursos tanto con `python main.py` como dentro del `.exe` (`sys._MEIPASS`).
- `main.py`: todas las ventanas usan el logo como icono; en Windows también la barra de tareas.
- `Barberia.spec`: copia `recursos/` y usa el logo como icono del `.exe`. Se deja de ignorar en git para que el equipo pueda generar el mismo ejecutable.
