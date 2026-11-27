-- =====================================================================
-- Actualización 04: horario de 9:00 a. m. a 9:00 p. m. todos los días,
-- almuerzo de 12:00 a 2:00 p. m., y duraciones nuevas de los servicios.
-- Ejecútela UNA SOLA VEZ, después de la 01, 02 y 03. No borra reservas.
-- =====================================================================
USE barberia;

-- Se leen los textos en UTF-8 (tildes y ñ), sin importar el programa
-- con el que se ejecute este script.
SET NAMES utf8mb4;

-- Workbench bloquea UPDATE y DELETE de varias filas ("modo de actualización
-- segura"); se desactiva solo mientras corre este script.
SET SQL_SAFE_UPDATES = 0;

-- 1. Horario: se reemplaza el de todos los barberos y peluqueros por el
--    nuevo horario por defecto. Todavía no hay pantalla para editar horarios,
--    así que nadie tiene uno personalizado. Cada barbero organiza después
--    los días que trabaja distinto (por ejemplo, el domingo o el lunes).
DELETE FROM horario_laboral;

INSERT INTO horario_laboral (id_usuario, dia_semana, hora_inicio, hora_fin)
SELECT u.id_usuario, d.dia, f.inicio, f.fin
FROM usuario u
INNER JOIN rol r ON r.id_rol = u.id_rol
CROSS JOIN (SELECT 1 AS dia UNION SELECT 2 UNION SELECT 3 UNION SELECT 4
            UNION SELECT 5 UNION SELECT 6 UNION SELECT 7) d
CROSS JOIN (SELECT '09:00:00' AS inicio, '12:00:00' AS fin
            UNION SELECT '14:00:00', '21:00:00') f
WHERE r.nombre_rol IN ('barbero', 'peluquero');

-- 2. Duraciones: un corte dura de 1 hora a 1 hora y media; se usa 1 hora.
--    Corte y barba = corte (60) + barba (30). Solo se cambian si todavía
--    tienen el valor anterior; lo que se haya cambiado a mano se respeta.
UPDATE servicio SET duracion_minutos = 60
WHERE nombre = 'Corte de cabello' AND duracion_minutos IN (30, 40);

UPDATE servicio SET duracion_minutos = 90
WHERE nombre = 'Corte y barba' AND duracion_minutos IN (60, 70);

-- 3. Se anota que la base ya está en la versión 4.
INSERT INTO version_bd (numero) VALUES (4);

SET SQL_SAFE_UPDATES = 1;
