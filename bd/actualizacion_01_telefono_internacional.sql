-- =====================================================================
-- Actualización 01 — teléfonos internacionales y usuarios como clientes
-- Úsela en una base barberia que YA tiene datos (no borra la base).
-- Ejecútela una sola vez, completa, en MySQL Workbench.
-- =====================================================================
USE barberia;

-- Se leen los textos en UTF-8 (tildes y ñ), sin importar el programa
-- con el que se ejecute este script.
SET NAMES utf8mb4;

-- MySQL Workbench trae activado el "modo de actualización segura", que bloquea
-- UPDATE y DELETE que cambian varias filas (error 1175). Aquí sí se quieren
-- cambiar varias filas a propósito, así que se desactiva solo mientras corre
-- este script y se vuelve a activar al final.
SET SQL_SAFE_UPDATES = 0;

-- 1. El teléfono pasa de 10 dígitos a formato internacional (+57...).
ALTER TABLE persona MODIFY telefono VARCHAR(16) NOT NULL;

-- 2. Los teléfonos guardados sin prefijo eran colombianos: se les agrega +57.
UPDATE persona SET telefono = CONCAT('+57', telefono) WHERE telefono NOT LIKE '+%';

-- 3. Desde ahora solo se aceptan teléfonos en formato internacional.
ALTER TABLE persona
  ADD CONSTRAINT chk_telefono_internacional CHECK (telefono REGEXP '^\\+[0-9]{7,15}$');

-- 4. Se quitan los registros de cliente que se crearon para usuarios del sistema
--    (barberos, peluqueros o administrador). Eran datos duplicados: el usuario
--    ya existe en el sistema y se podrá elegir directamente al crear una reserva.
--    Sus datos de persona y de usuario NO se borran.
DELETE c FROM cliente c
INNER JOIN usuario u ON u.id_persona = c.id_persona;

-- 5. Índice para listar rápido los clientes por estado y fecha de registro.
CREATE INDEX idx_cliente_estado_fecha ON cliente (estado, fecha_registro);

SET SQL_SAFE_UPDATES = 1;
