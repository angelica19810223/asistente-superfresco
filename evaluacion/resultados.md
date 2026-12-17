# Resultados de la evaluación de Matri

Quince preguntas de `preguntas_prueba.csv`: doce del tema y tres de otros temas.

| Medida | base | k2 |
|---|---|---|
| Configuración | modelo=gemma3:4b; fragmentos=4; distancia=0.5; tamano_fragmento=600 | modelo=gemma3:4b; fragmentos=2; distancia=0.5; tamano_fragmento=600 |
| Documento correcto (de 12) | 11 | 9 |
| Respuestas correctas | 12 | 10 |
| Respuestas parciales | 0 | 0 |
| Respuestas incorrectas | 0 | 2 |
| Sin revisar | 0 | 0 |
| Otros temas rechazados (de 3) | 3 | 3 |
| Tiempo promedio (s) | 48.6 | 22.6 |

## Con cuál nos quedamos y por qué

Nos quedamos con la configuración base (4 fragmentos, distancia máxima 0,50, gemma3:4b, fragmentos de 600 caracteres). Con ella Matri respondió bien las 12 preguntas del tema, sin respuestas incorrectas, y encontró el documento correcto en 11 de 12. Con 2 fragmentos (k2) respondía en menos de la mitad del tiempo (22,6 s frente a 48,6 s), pero bajó a 10 respuestas correctas y a 9 documentos correctos: en las preguntas 3 (institución con más matriculados en 2024) y 11 (cambio del nivel tecnológico) los 2 fragmentos no traían el dato y el asistente dijo que no lo encontraba. Las dos configuraciones rechazaron las 3 preguntas de otros temas. Para este trabajo pesa más que la respuesta sea correcta que la rapidez, por eso elegimos 4 fragmentos. Así Matri tarda unos 49 segundos en este computador, lo que anotamos como limitación.
