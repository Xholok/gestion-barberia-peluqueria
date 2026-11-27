-- =====================================================================
-- Actualización 02: módulo de reservas (crear reserva)
-- Ejecútela UNA SOLA VEZ en una base que ya tenga la actualización 01.
-- No borra datos. Agrega las tablas servicio, horario_laboral y reserva,
-- unos servicios de ejemplo y el horario de lunes a sábado de 8:00 a. m.
-- a 6:00 p. m. para los barberos y peluqueros que ya existen.
-- =====================================================================
USE barberia;

-- Se leen los textos en UTF-8 (tildes y ñ), sin importar el programa
-- con el que se ejecute este script.
SET NAMES utf8mb4;

CREATE TABLE servicio (
  id_servicio INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(60) NOT NULL UNIQUE,
  duracion_minutos SMALLINT NOT NULL,
  habilitado BOOLEAN NOT NULL DEFAULT 1,
  CONSTRAINT chk_servicio_duracion CHECK (duracion_minutos BETWEEN 10 AND 240)
);

CREATE TABLE horario_laboral (
  id_horario INT AUTO_INCREMENT PRIMARY KEY,
  id_usuario INT NOT NULL,
  dia_semana TINYINT NOT NULL,
  hora_inicio TIME NOT NULL,
  hora_fin TIME NOT NULL,
  FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE CASCADE,
  CONSTRAINT chk_horario_dia CHECK (dia_semana BETWEEN 1 AND 7),
  CONSTRAINT chk_horario_orden CHECK (hora_inicio < hora_fin),
  INDEX idx_horario_usuario_dia (id_usuario, dia_semana)
);

CREATE TABLE reserva (
  id_reserva INT AUTO_INCREMENT PRIMARY KEY,
  id_persona INT NOT NULL,
  id_usuario_responsable INT NOT NULL,
  id_servicio INT NOT NULL,
  fecha DATE NOT NULL,
  hora_inicio TIME NOT NULL,
  hora_fin TIME NOT NULL,
  estado ENUM('Pendiente', 'Confirmada', 'Realizada', 'Cancelada', 'No asistió')
    NOT NULL DEFAULT 'Pendiente',
  fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  id_usuario_creador INT NOT NULL,
  FOREIGN KEY (id_persona) REFERENCES persona(id_persona),
  FOREIGN KEY (id_usuario_responsable) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_servicio) REFERENCES servicio(id_servicio),
  FOREIGN KEY (id_usuario_creador) REFERENCES usuario(id_usuario),
  CONSTRAINT chk_reserva_horas CHECK (hora_inicio < hora_fin),
  INDEX idx_reserva_responsable_fecha (id_usuario_responsable, fecha, hora_inicio),
  INDEX idx_reserva_persona_fecha (id_persona, fecha)
);

-- Servicios de EJEMPLO: cámbielos por los servicios y duraciones reales del local.
INSERT INTO servicio (nombre, duracion_minutos) VALUES
  ('Corte de cabello', 30),
  ('Arreglo de barba', 30),
  ('Corte y barba', 60),
  ('Tinte', 90);

-- Horario por defecto (lunes=1 a sábado=6, 08:00 a 18:00) para los
-- barberos y peluqueros que ya existen.
INSERT INTO horario_laboral (id_usuario, dia_semana, hora_inicio, hora_fin)
SELECT u.id_usuario, d.dia, '08:00:00', '18:00:00'
FROM usuario u
INNER JOIN rol r ON r.id_rol = u.id_rol
CROSS JOIN (SELECT 1 AS dia UNION SELECT 2 UNION SELECT 3
            UNION SELECT 4 UNION SELECT 5 UNION SELECT 6) d
WHERE r.nombre_rol IN ('barbero', 'peluquero');
