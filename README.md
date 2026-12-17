# Matri: asistente de consulta sobre la matrícula de educación superior en el Cauca (SNIES 2022-2025)

Trabajo final del Módulo 4, Bases de Datos Estructuradas y No Estructuradas
(docente: Esteban Ordoñez), Maestría en Ciencia de Datos y Gobernanza, Unicomfacauca.

**Integrantes:** Angélica María Guerrero Ortiz y Wilson Muñoz Salazar.

Este trabajo lo hicimos entre los dos, en todas sus etapas: el tema y los documentos salen
de nuestro proyecto conjunto de analítica sobre el SNIES; adaptamos y probamos el asistente,
hicimos la evaluación, los dos le hicimos preguntas a Matri por Telegram (ver sección 6),
preparamos el informe y el video, y los dos tenemos commits en este repositorio.

Matri es un bot de Telegram que responde preguntas sobre la matrícula de educación
superior en el departamento del Cauca entre 2022 y 2025, **solo con lo que dicen los
documentos**, cita el documento de donde sale la respuesta y rechaza las preguntas
de otros temas. Es una adaptación del asistente Fresi de SuperFresco visto en clase:
corre en el computador con Ollama (modelos `embeddinggemma` y `gemma3:4b`) y ChromaDB,
sin servicios pagos. Cada pregunta queda registrada en PostgreSQL de forma anónima.

## 1. Tema y documentos

El tema sale de nuestro proyecto de analítica *"Exploración de la matrícula de
educación superior en el Cauca entre 2022 y 2025 a partir de datos del SNIES para
orientar la planeación de la oferta académica de Unicomfacauca"*.

| Documento | Formato | Páginas | Fuente |
|---|---|---|---|
| Informe_Matricula_Cauca_2022.docx | Word | 10 | Elaborado por el grupo con la base pública de matriculados 2022 del SNIES (MEN) |
| Informe_Matricula_Cauca_2023.pdf | PDF (texto seleccionable) | 11 | Elaborado por el grupo con la base pública de matriculados 2023 del SNIES (MEN) |
| Informe_Matricula_Cauca_2024.docx | Word | 10 | Elaborado por el grupo con la base pública de matriculados 2024 del SNIES (MEN) |
| Informe_Matricula_Cauca_2025.pdf | PDF (texto seleccionable) | 11 | Elaborado por el grupo con la base pública de matriculados 2025 del SNIES (MEN) |
| Evolucion_Matricula_Cauca_2022_2025.pdf | PDF (texto seleccionable) | 11 | Elaborado por el grupo uniendo las cuatro bases del SNIES |
| Guia_SNIES_Conceptos_y_Metodologia.docx | Word | 4 | Elaborado por el grupo: conceptos del SNIES y metodología del estudio |

Total: 6 documentos, unas 57 páginas. Los datos de origen son públicos y agregados
(conteos por programa, municipio y sexo): no tienen datos personales. Bases del SNIES:
https://snies.mineducacion.gov.co/portal/ESTADISTICAS/Bases-consolidadas/

**Carpeta de documentos en Google Drive:** https://drive.google.com/drive/folders/12DfagkFoUPYSm8upD0ESdyqVbBPIJmgG?usp=sharing

## 2. Cómo funciona

```
 SE HACE UNA VEZ (python indexar.py)
 Google Drive ──► 0. traer ──► 1. extraer ──► 2. fragmentar ──► 3. vectorizar ──► 4. guardar
 6 Word y PDF     documentos/   texto plano    trozos de 600     embeddinggemma    ChromaDB
                                               caracteres        (768 números)     (base_vectorial/)

 EN CADA PREGUNTA (python bot_telegram.py)
 Telegram ──► vectorizar ──► buscar los 4 fragmentos ──► ¿distancia > máxima? ──sí──► "No encuentro..."
 pregunta     la pregunta    más parecidos (ChromaDB)            │ no                 (rechaza)
                                                                 ▼
                                    gemma3:4b redacta leyendo solo esos fragmentos
                                    (si no está en el contexto responde NO_ENCONTRADO)
                                                                 ▼
                                    respuesta + 📄 Fuente ──► Telegram
                                                                 ▼
                       PostgreSQL: tabla conversaciones (código anónimo, pregunta, respuesta,
                       documento, distancia, respondida, segundos)
```

## 3. Instalar y ejecutar

Requisitos: Git, Python 3.12 (chromadb aún no instala en 3.14), VS Code, Ollama, PostgreSQL con pgAdmin y Telegram.

```bash
# 1. Modelos de Ollama (una sola vez)
ollama pull embeddinggemma
ollama pull gemma3:4b

# 2. Clonar y preparar el entorno
git clone https://github.com/angelica19810223/asistente-superfresco.git
cd asistente-superfresco
py -3.12 -m venv .venv
source .venv/Scripts/activate        # Git Bash en Windows (PowerShell: .venv\Scripts\Activate.ps1)
pip install -r requirements.txt
cp .env.example .env                 # y completar TELEGRAM_TOKEN, PG_CLAVE y SAL_ANONIMA

# 3. Base de datos de conversaciones (pgAdmin)
#    Crear la base "matri" y ejecutar sql/01_tabla_conversaciones.sql en el Query Tool

# 4. Indexar los documentos (trae los 6 documentos de Drive)
python indexar.py

# 5. Probar en la consola y luego en Telegram
python preguntar.py
python bot_telegram.py
```

## 4. Distancia máxima elegida

`DISTANCIA_MAXIMA = 0.50`. Se eligió con `python evaluacion/ajustar_distancia.py`,
que mide la distancia del fragmento más cercano para las 12 preguntas del tema y
para 8 preguntas de otros temas:

- Mayor distancia de una pregunta del tema: 0.406
- Menor distancia de una pregunta de otro tema: 0.567

El programa sugirió 0.49 y usamos 0.50, que queda entre los dos grupos. El límite se puso entre los dos grupos para que conteste las del tema y
rechace las demás sin llamar al modelo. Si una pregunta de otro tema pasa el límite,
las instrucciones obligan al modelo a responder NO_ENCONTRADO y el bot la rechaza.

## 5. Resultados de la evaluación

Las 15 preguntas están en `evaluacion/preguntas_prueba.csv` (12 del tema y 3 de otros
temas). Se corren con `python evaluacion/evaluar.py` y la tabla se arma con
`python evaluacion/resumen.py`. Ver [evaluacion/resultados.md](evaluacion/resultados.md).

| Configuración | Correctas (de 12) | Incorrectas | Documento correcto | Fuera de tema rechazadas (de 3) | Tiempo promedio |
|---|---|---|---|---|---|
| base: 4 fragmentos, distancia 0.50, gemma3:4b, fragmentos de 600 caracteres | 12 | 0 | 11 de 12 | 3 | 48,6 s |
| k2: 2 fragmentos, resto igual | 10 | 2 (preguntas 3 y 11) | 9 de 12 | 3 | 22,6 s |

**Conclusión:** elegimos la configuración base. Responde bien las 12 preguntas del tema y cita el documento correcto en 11, mientras que con 2 fragmentos fallan 2 respuestas porque el dato queda por fuera del contexto. La configuración k2 es más del doble de rápida, pero preferimos exactitud. Las dos rechazan las 3 preguntas de otros temas.

## 6. Resultados de las consultas SQL

Tabla: `sql/01_tabla_conversaciones.sql`. Consultas: `sql/02_consultas.sql`.
Se recogieron **40 preguntas por Telegram de 2 personas** (códigos anónimos `P-e1e65d5eb1` y
`P-a4805a34ed`) los días 16 y 17 de diciembre de 2026, sin contar las 15 de la evaluación.
A las dos personas se les avisó que sus preguntas quedaban registradas (el saludo del bot lo dice).

| código anónimo | quién preguntó | día | preguntas |
|---|---|---|---|
| P-e1e65d5eb1 | Angélica María Guerrero Ortiz | 16/12/2026 | 31 |
| P-a4805a34ed | Wilson Muñoz Salazar | 17/12/2026 | 9 |

La tabla `conversaciones` sigue sin datos personales: solo guarda el código. La
correspondencia de arriba la publicamos nosotros, como integrantes del grupo, para dar
crédito a quien hizo cada prueba.
**Limitación:** el mínimo pedido era 5 personas; llegamos a 2 (los integrantes del grupo). Lo
decimos tal cual en vez de inventar usuarios.

0. **Control:** 40 preguntas, 2 personas distintas.

1. **¿Qué documentos se citan más?**

| documento_citado | veces | % |
|---|---|---|
| Informe_Matricula_Cauca_2024.docx | 10 | 34,5 |
| Evolucion_Matricula_Cauca_2022_2025.pdf | 5 | 17,2 |
| Guia_SNIES_Conceptos_y_Metodologia.docx | 4 | 13,8 |
| Informe_Matricula_Cauca_2023.pdf | 4 | 13,8 |
| Informe_Matricula_Cauca_2025.pdf | 4 | 13,8 |
| Informe_Matricula_Cauca_2022.docx | 2 | 6,9 |

   De las 29 respuestas que citaron fuente, un tercio salió del informe 2024, porque muchas
   preguntas eran sobre ese año (UNAD, SENA, Unicomfacauca, sexo, Popayán). Los 6 documentos
   se usaron al menos una vez.

2. **¿Qué porcentaje de preguntas quedó sin respuesta cada día?**

| día | preguntas | sin respuesta | % sin respuesta |
|---|---|---|---|
| 2026-12-16 | 31 | 7 | 22,6 |
| 2026-12-17 | 9 | 4 | 44,4 |

   En total quedaron 11 de 40 sin respuesta (27,5 %). El 17 de diciembre el porcentaje fue más
   alto porque 3 de las 9 preguntas de Wilson eran, a propósito, de otros temas para probar el rechazo.

3. **¿Cuáles preguntas quedaron sin respuesta?** 11 preguntas:

| fecha | persona | pregunta | distancia |
|---|---|---|---|
| 16/12 22:08 | P-e1e65d5eb1 | ¿Qué municipio tiene más matriculados? | 0,5010 |
| 16/12 22:13 | P-e1e65d5eb1 | ¿Cuál es la capital de Francia? | 0,8700 |
| 16/12 22:24 | P-e1e65d5eb1 | ¿Cuántos matriculados tuvo el Cauca en 2024? | 0,2473 |
| 16/12 23:03 | P-e1e65d5eb1 | ¿Qué es un estudiante de primer curso? | 0,5374 |
| 16/12 23:12 | P-e1e65d5eb1 | ¿Quién ganó el mundial de fútbol 2022? | 0,7936 |
| 16/12 23:13 | P-e1e65d5eb1 | ¿Qué clima hace hoy en Popayán? | 0,5586 |
| 16/12 23:13 | P-e1e65d5eb1 | ¿Cómo me inscribo a una beca del ICETEX? | 0,6341 |
| 17/12 16:36 | P-a4805a34ed (Wilson) | ¿Qué municipio tiene más matriculados? | 0,5010 |
| 17/12 16:40 | P-a4805a34ed (Wilson) | El agua y el aceite se pueden mezclar en el planeta Júpiter | 0,8550 |
| 17/12 16:41 | P-a4805a34ed (Wilson) | El precio del dólar mañana | 0,8370 |
| 17/12 16:42 | P-a4805a34ed (Wilson) | El clima de mañana en Popayán | 0,5571 |

   7 son de otros temas y el bot hizo bien en rechazarlas. Las otras 4 sí son del tema: la
   pregunta por el municipio con más matriculados (la hicieron las dos personas) y la de primer
   curso quedaron apenas por encima del límite de 0,50, y la del Cauca 2024 sí encontró
   fragmentos cercanos (0,25), pero el modelo no halló el total y respondió NO_ENCONTRADO.

## 7. Lo que el asistente todavía no hace bien

- A veces suma cifras que no se deben sumar: para el Cauca en 2022 sumó los dos
  semestres (48.073 + 50.049 = 98.122) y lo presentó como el segundo semestre.
- Se equivoca al comparar años: dijo que la matrícula aumentó "en 50 (5,0 %)" entre
  2022 y 2025. Entre los primeros semestres pasó de 48.073 a 51.099: 3.026 más (6,3 %).
- Las preguntas muy generales ("¿cómo va la matrícula?") traen fragmentos de varios
  años y la respuesta puede mezclarlos.
- En los PDF la fuente se cita por página, no por sección, porque el PDF no guarda títulos.
- Los nombres de los programas vienen del SNIES en mayúsculas y sin tildes, y a veces
  el modelo no reconoce una pregunta escrita con otro nombre (por ejemplo "Sistemas"
  frente a "Ingeniería de Sistemas").
- Algunas preguntas del tema quedan justo por encima de la distancia máxima (0,5010 y 0,5374) y se rechazan. Subir un poco el límite las recuperaría, pero con el riesgo de dejar pasar preguntas de otros temas.
- A veces no encuentra un total que sí está en los documentos (Cauca 2024), y otras veces responde con el dato del departamento cuando se pregunta por una institución (Universidad del Cauca 2023 y 2025).
- Tarda entre 40 y 100 segundos por respuesta en un computador sin tarjeta gráfica.

## 8. Enlaces

- Carpeta de documentos: https://drive.google.com/drive/folders/12DfagkFoUPYSm8upD0ESdyqVbBPIJmgG?usp=sharing
- Video (4 min 46 s), en Google Drive: https://drive.google.com/file/d/1UMQz5YBID1EpSh7UZCNyM-EfsT91-lci/view?usp=sharing
- Copia del video en el repositorio: [entrega/Video_Matri.mp4](entrega/Video_Matri.mp4)
- Informe final (PDF, normas APA 7): [entrega/Informe_final_Matri.pdf](entrega/Informe_final_Matri.pdf)

El token del bot y la clave de PostgreSQL están solo en `.env`, que no se sube a GitHub.
