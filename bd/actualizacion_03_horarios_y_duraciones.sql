-- =====================================================================
-- Actualización 03: horario con almuerzo, jornada hasta las 9 p. m.,
-- duraciones de servicios y tabla de versión.
-- Ejecútela UNA SOLA VEZ, después de la 01 y la 02. No borra datos.
-- =====================================================================
USE barberia;

-- Se leen los textos en UTF-8 (tildes y ñ), sin importar el programa
-- con el que se ejecute este script.
SET NAMES utf8mb4;

-- Workbench bloquea UPDATE de varias filas ("modo de actualización segura");
-- se desactiva solo mientras corre este script.
SET SQL_SAFE_UPDATES = 0;

-- 1. Tabla donde cada script anota su número. El programa la revisa al abrir.
CREATE TABLE version_bd (
  numero INT PRIMARY KEY,
  fecha_aplicada DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. El horario por defecto (8:00 a 18:00) pasa a dos franjas:
--    8:00 a. m. - 1:00 p. m. y 2:00 p. m. - 9:00 p. m. (almuerzo de 1 a 2 p. m.).
--    Solo se cambian los días que tienen el horario por defecto exacto;
--    si a alguien ya se le cambió el horario a mano, se respeta.
INSERT INTO horario_laboral (id_usuario, dia_semana, hora_inicio, hora_fin)
SELECT id_usuario, dia_semana, '14:00:00', '21:00:00'
FROM horario_laboral
WHERE hora_inicio = '08:00:00' AND hora_fin = '18:00:00';

UPDATE horario_laboral SET hora_fin = '13:00:00'
WHERE hora_inicio = '08:00:00' AND hora_fin = '18:00:00';

-- 3. Duraciones: el corte dura en promedio 40 minutos; corte y barba, 70.
--    Solo se cambian si todavía tienen el valor de ejemplo.
UPDATE servicio SET duracion_minutos = 40
WHERE nombre = 'Corte de cabello' AND duracion_minutos = 30;

UPDATE servicio SET duracion_minutos = 70
WHERE nombre = 'Corte y barba' AND duracion_minutos = 60;

-- 4. Se anota que la base ya está en la versión 3.
INSERT INTO version_bd (numero) VALUES (3);

SET SQL_SAFE_UPDATES = 1;
