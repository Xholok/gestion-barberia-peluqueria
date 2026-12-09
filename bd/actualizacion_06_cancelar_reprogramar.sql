-- =====================================================================
-- Actualización 06: cancelar y reprogramar citas.
-- Agrega a cada reserva el motivo de la cancelación, cuándo se canceló
-- y qué usuario la canceló.
-- Ejecútela UNA SOLA VEZ, después de la 05. No borra ni cambia reservas.
-- =====================================================================
USE barberia;

-- Se leen los textos en UTF-8 (tildes y ñ), sin importar el programa
-- con el que se ejecute este script.
SET NAMES utf8mb4;

ALTER TABLE reserva
  ADD COLUMN motivo_cancelacion VARCHAR(200) NULL,
  ADD COLUMN fecha_cancelacion DATETIME NULL,
  ADD COLUMN id_usuario_cancela INT NULL,
  ADD CONSTRAINT fk_reserva_usuario_cancela
    FOREIGN KEY (id_usuario_cancela) REFERENCES usuario(id_usuario);

-- Se anota que la base ya está en la versión 6.
INSERT INTO version_bd (numero) VALUES (6);
