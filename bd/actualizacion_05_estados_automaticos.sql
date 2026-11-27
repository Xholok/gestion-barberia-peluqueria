-- =====================================================================
-- Actualización 05: estados automáticos de las reservas.
-- Pendiente -> Confirmada -> En proceso -> Finalizada (y No asistió).
-- Ejecútela UNA SOLA VEZ, después de la 01 a la 04. No borra reservas.
-- =====================================================================
USE barberia;

-- Se leen los textos en UTF-8 (tildes y ñ), sin importar el programa
-- con el que se ejecute este script.
SET NAMES utf8mb4;

SET SQL_SAFE_UPDATES = 0;

-- 1. Se agregan los estados "En proceso" y "Finalizada". Primero se deja
--    también "Realizada" (el nombre anterior) para poder pasar esas filas.
ALTER TABLE reserva MODIFY estado
  ENUM('Pendiente', 'Confirmada', 'Realizada', 'En proceso', 'Finalizada', 'Cancelada', 'No asistió')
  NOT NULL DEFAULT 'Pendiente';

UPDATE reserva SET estado = 'Finalizada' WHERE estado = 'Realizada';

ALTER TABLE reserva MODIFY estado
  ENUM('Pendiente', 'Confirmada', 'En proceso', 'Finalizada', 'Cancelada', 'No asistió')
  NOT NULL DEFAULT 'Pendiente';

-- 2. Índice para que el programa encuentre rápido las reservas cuyo estado
--    debe cambiar con la hora (se revisa cada minuto).
CREATE INDEX idx_reserva_estado_fecha ON reserva (estado, fecha);

-- 3. Se anota que la base ya está en la versión 5.
INSERT INTO version_bd (numero) VALUES (5);

SET SQL_SAFE_UPDATES = 1;
