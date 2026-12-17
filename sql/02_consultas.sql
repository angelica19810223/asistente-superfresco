-- Consultas sobre las conversaciones guardadas por Matri.
-- Se excluyen las filas de prueba (canal = 'prueba').
-- Los resultados y su explicación están en el README, sección "Resultados de las consultas".

-- 0. Control: cuántas preguntas y cuántas personas distintas hay (mínimo 30 y 5)
SELECT COUNT(*)                       AS preguntas,
       COUNT(DISTINCT codigo_persona) AS personas
FROM conversaciones
WHERE canal = 'telegram';


-- 1. ¿Qué documentos se citan más?
SELECT documento_citado,
       COUNT(*) AS veces_citado,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS porcentaje
FROM conversaciones
WHERE canal = 'telegram'
  AND documento_citado IS NOT NULL
GROUP BY documento_citado
ORDER BY veces_citado DESC;


-- 2. ¿Qué porcentaje de preguntas quedó sin respuesta cada día?
SELECT fecha_hora::date                                        AS dia,
       COUNT(*)                                                AS preguntas,
       COUNT(*) FILTER (WHERE NOT respondida)                  AS sin_respuesta,
       ROUND(100.0 * COUNT(*) FILTER (WHERE NOT respondida)
             / COUNT(*), 1)                                    AS porcentaje_sin_respuesta
FROM conversaciones
WHERE canal = 'telegram'
GROUP BY fecha_hora::date
ORDER BY dia;


-- 3. ¿Cuáles preguntas quedaron sin respuesta?
SELECT fecha_hora,
       codigo_persona,
       pregunta,
       distancia
FROM conversaciones
WHERE canal = 'telegram'
  AND NOT respondida
ORDER BY fecha_hora;
