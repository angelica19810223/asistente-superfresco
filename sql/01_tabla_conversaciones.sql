-- Tabla donde Matri guarda cada pregunta que recibe por Telegram.
-- Se ejecuta una vez en pgAdmin (Query Tool) sobre la base de datos "matri".
--   1. En pgAdmin: clic derecho en Databases > Create > Database... > nombre: matri
--   2. Clic derecho en la base matri > Query Tool > pegar este archivo > F5
--
-- No se guardan datos personales: ni nombres ni usuarios de Telegram.
-- codigo_persona es un resumen SHA-256 del id de Telegram con un texto secreto,
-- así que no se puede saber quién es la persona.

CREATE TABLE IF NOT EXISTS conversaciones (
    id                SERIAL PRIMARY KEY,
    fecha_hora        TIMESTAMP NOT NULL DEFAULT NOW(),   -- cuándo se hizo la pregunta
    codigo_persona    VARCHAR(20) NOT NULL,               -- código anónimo, p. ej. P-3fa91c0b2e
    canal             VARCHAR(20) NOT NULL DEFAULT 'telegram',
    pregunta          TEXT NOT NULL,
    respuesta         TEXT NOT NULL,
    documento_citado  VARCHAR(200),                       -- NULL si no hubo respuesta
    distancia         NUMERIC(6,4),                       -- distancia del fragmento más cercano
    respondida        BOOLEAN NOT NULL,                   -- FALSE = el asistente no encontró la respuesta
    segundos          NUMERIC(8,2) NOT NULL               -- tiempo que tardó en responder
);

CREATE INDEX IF NOT EXISTS idx_conversaciones_fecha ON conversaciones (fecha_hora);
