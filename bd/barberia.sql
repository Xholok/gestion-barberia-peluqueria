-- =====================================================================
-- Base de datos: barberia
-- ATENCIÓN: este script BORRA la base de datos barberia si ya existe
-- y la crea de nuevo desde cero. Para actualizar una base que ya tiene
-- datos, use los scripts bd/actualizacion_01_... a 05_...
-- en orden, una sola vez cada uno.
-- =====================================================================
-- Se leen los textos en UTF-8 (tildes y ñ), sin importar el programa
-- con el que se ejecute este script.
SET NAMES utf8mb4;

DROP DATABASE IF EXISTS barberia;

CREATE DATABASE barberia
  CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

USE barberia;

CREATE TABLE rol (
  id_rol INT AUTO_INCREMENT PRIMARY KEY,
  nombre_rol VARCHAR(30) NOT NULL UNIQUE
);

-- Datos comunes de cualquier persona (usuario del sistema o cliente).
-- El teléfono se guarda en formato internacional E.164, por ejemplo +573001234567,
-- y es único: una persona por teléfono.
CREATE TABLE persona (
  id_persona INT AUTO_INCREMENT PRIMARY KEY,
  nombres VARCHAR(80) NOT NULL,
  apellidos VARCHAR(80) NULL,
  telefono VARCHAR(16) NOT NULL UNIQUE,
  CONSTRAINT chk_telefono_internacional CHECK (telefono REGEXP '^\\+[0-9]{7,15}$')
);

CREATE TABLE usuario (
  id_usuario INT AUTO_INCREMENT PRIMARY KEY,
  id_persona INT NOT NULL UNIQUE,
  nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
  contrasena_hash VARCHAR(255) NOT NULL,
  id_rol INT NOT NULL,
  FOREIGN KEY (id_persona) REFERENCES persona(id_persona),
  FOREIGN KEY (id_rol) REFERENCES rol(id_rol)
);

-- Un usuario del sistema NO se registra como cliente: en las reservas se
-- elige directamente a su persona.
CREATE TABLE cliente (
  id_cliente INT AUTO_INCREMENT PRIMARY KEY,
  id_persona INT NOT NULL UNIQUE,
  usa_whatsapp BOOLEAN NOT NULL DEFAULT 1,
  observaciones VARCHAR(200) NULL,
  autoriza_datos BOOLEAN NOT NULL,
  estado ENUM('Activo', 'Inactivo') NOT NULL DEFAULT 'Activo',
  fecha_registro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  id_usuario_registro INT NOT NULL,
  FOREIGN KEY (id_persona) REFERENCES persona(id_persona),
  FOREIGN KEY (id_usuario_registro) REFERENCES usuario(id_usuario),
  CHECK (autoriza_datos = 1),
  INDEX idx_cliente_estado_fecha (estado, fecha_registro)
);

INSERT INTO rol (nombre_rol) VALUES
  ('administrador'), ('barbero'), ('peluquero');

-- =====================================================================
-- Módulo de reservas
-- =====================================================================

-- Servicios que ofrece el local. La duración define cuánto dura el turno.
CREATE TABLE servicio (
  id_servicio INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(60) NOT NULL UNIQUE,
  duracion_minutos SMALLINT NOT NULL,
  habilitado BOOLEAN NOT NULL DEFAULT 1,
  CONSTRAINT chk_servicio_duracion CHECK (duracion_minutos BETWEEN 10 AND 240)
);

-- Franjas de trabajo de cada barbero o peluquero por día de la semana
-- (1 = lunes ... 7 = domingo). Un día puede tener varias franjas:
-- por defecto, todos los días 09:00-12:00 y 14:00-21:00 (de 12 a 2 p. m. es
-- el almuerzo). Cada barbero organiza después los días que trabaja distinto.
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

-- La reserva se hace a nombre de una PERSONA (cliente o usuario del sistema),
-- así un barbero puede reservar sin registrarse como cliente.
-- hora_fin se guarda para que un cambio futuro en la duración del servicio
-- no altere los turnos ya creados.
-- Estados: toda reserva nace Pendiente. El mismo día se confirma. Desde ahí el
-- programa la mueve solo: Confirmada -> En proceso (a la hora de inicio) ->
-- Finalizada (a la hora de fin). Si a la hora de inicio sigue Pendiente, se
-- espera un margen; si el cliente no llega, pasa a "No asistió" y libera el
-- horario. Una cita Pendiente o Confirmada se puede cancelar (con su motivo)
-- o reprogramar (cambia fecha y hora y vuelve a quedar Pendiente).
CREATE TABLE reserva (
  id_reserva INT AUTO_INCREMENT PRIMARY KEY,
  id_persona INT NOT NULL,
  id_usuario_responsable INT NOT NULL,
  id_servicio INT NOT NULL,
  fecha DATE NOT NULL,
  hora_inicio TIME NOT NULL,
  hora_fin TIME NOT NULL,
  estado ENUM('Pendiente', 'Confirmada', 'En proceso', 'Finalizada', 'Cancelada', 'No asistió')
    NOT NULL DEFAULT 'Pendiente',
  fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  id_usuario_creador INT NOT NULL,
  motivo_cancelacion VARCHAR(200) NULL,
  fecha_cancelacion DATETIME NULL,
  id_usuario_cancela INT NULL,
  FOREIGN KEY (id_persona) REFERENCES persona(id_persona),
  FOREIGN KEY (id_usuario_responsable) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_servicio) REFERENCES servicio(id_servicio),
  FOREIGN KEY (id_usuario_creador) REFERENCES usuario(id_usuario),
  FOREIGN KEY (id_usuario_cancela) REFERENCES usuario(id_usuario),
  CONSTRAINT chk_reserva_horas CHECK (hora_inicio < hora_fin),
  INDEX idx_reserva_responsable_fecha (id_usuario_responsable, fecha, hora_inicio),
  INDEX idx_reserva_persona_fecha (id_persona, fecha),
  INDEX idx_reserva_estado_fecha (estado, fecha)
);

-- Servicios de EJEMPLO: cámbielos por los servicios y duraciones reales del local.
-- Un corte dura de 1 hora a 1 hora y media (dato del equipo); se usa 1 hora.
-- Corte y barba = corte + barba. Barba y tinte son aproximados.
INSERT INTO servicio (nombre, duracion_minutos) VALUES
  ('Corte de cabello', 60),
  ('Arreglo de barba', 30),
  ('Corte y barba', 90),
  ('Tinte', 90);

-- =====================================================================
-- Versión de la base de datos
-- Cada script de actualización anota aquí su número. El programa lo revisa
-- al abrir para avisar si falta ejecutar alguno. Una base creada con este
-- archivo ya incluye todas las actualizaciones hasta la 05.
-- =====================================================================
CREATE TABLE version_bd (
  numero INT PRIMARY KEY,
  fecha_aplicada DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO version_bd (numero) VALUES (6);
