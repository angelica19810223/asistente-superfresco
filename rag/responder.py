"""Paso 5. Responder: buscar los fragmentos y pedirle al modelo que redacte.

Esto es el RAG (Retrieval-Augmented Generation, generación aumentada por
recuperación): el modelo no responde "de memoria", responde leyendo los
fragmentos que encontró la búsqueda.

Este archivo no sabe nada de Telegram ni de WhatsApp: recibe una pregunta y
devuelve una respuesta. Por eso el mismo núcleo sirve para cualquier canal.

Prueba:  python -m rag.responder "¿Cuántos estudiantes tuvo Unicomfacauca en 2024?"
"""
import sys

import ollama

from config import DISTANCIA_MAXIMA, FRAGMENTOS_A_RECUPERAR, MODELO_LLM
from rag.base_vectorial import buscar

INSTRUCCIONES = """Eres Matri, el asistente de consulta sobre la matrícula de educación superior en el departamento del Cauca (Colombia) entre 2022 y 2025, con datos del SNIES del Ministerio de Educación Nacional.
Atiendes a estudiantes, docentes y personal de planeación de Unicomfacauca: responde en español, con tono amable y claro, en un máximo de cinco frases.
Responde SOLO con la información del CONTEXTO. Copia las cifras tal como aparecen (por ejemplo 53.638) e indica siempre el año y el semestre al que corresponden.
No inventes cifras, porcentajes, instituciones, programas ni municipios. No hagas cálculos que el CONTEXTO no traiga.
Si la pregunta no trata sobre matrícula de educación superior en el Cauca o sobre el SNIES, o si el CONTEXTO no trae la respuesta, responde exactamente: NO_ENCONTRADO"""

SIN_INFORMACION = ("No encuentro esa información en los documentos sobre la matrícula de educación "
                   "superior en el Cauca (SNIES 2022-2025). Solo puedo responder sobre ese tema: "
                   "por ejemplo matriculados por año, institución, programa, municipio, sexo o modalidad.")


def armar_contexto(fragmentos):
    """Une los fragmentos encontrados en un solo texto para el modelo."""
    return "\n\n".join(f["texto"] for f in fragmentos)


def responder_detalle(pregunta, modelo=MODELO_LLM, k=FRAGMENTOS_A_RECUPERAR,
                      distancia_maxima=DISTANCIA_MAXIMA):
    """Devuelve un diccionario con la respuesta, las fuentes, la distancia y si quedó respondida."""
    fragmentos = buscar(pregunta, k=k)                                  # R: recuperar
    distancia = fragmentos[0]["distancia"] if fragmentos else None
    if not fragmentos or distancia > distancia_maxima:                  # nada se parece a la pregunta:
        return {"respuesta": SIN_INFORMACION, "fuentes": [],            # no se le pregunta al modelo
                "distancia": distancia, "respondida": False}
    mensajes = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": f"CONTEXTO:\n{armar_contexto(fragmentos)}\n\n"
                                    f"PREGUNTA: {pregunta}"},           # A: aumentar
    ]
    salida = ollama.chat(model=modelo, messages=mensajes,
                         options={"temperature": 0.2}, think=False)     # G: generar
    texto = salida.message.content.strip()
    if "NO_ENCONTRADO" in texto:                                        # el modelo leyó y no halló la respuesta
        return {"respuesta": SIN_INFORMACION, "fuentes": [],
                "distancia": distancia, "respondida": False}
    fuentes = []
    for f in fragmentos:                                                # documentos usados, sin repetir
        fuente = f"{f['documento']} ({f['ubicacion']})"
        if fuente not in fuentes:
            fuentes.append(fuente)
    return {"respuesta": texto, "fuentes": fuentes, "distancia": distancia, "respondida": True}


def responder(pregunta, modelo=MODELO_LLM):
    """Devuelve (respuesta, fuentes) para una pregunta. Lo usan preguntar.py y comparar_modelos.py."""
    r = responder_detalle(pregunta, modelo=modelo)
    return r["respuesta"], r["fuentes"]


if __name__ == "__main__":
    pregunta = sys.argv[1] if len(sys.argv) > 1 else "¿Cuántos matriculados tuvo el Cauca en el segundo semestre de 2025?"
    respuesta, fuentes = responder(pregunta)
    print(f"\nPregunta: {pregunta}\n\nMatri: {respuesta}\n")
    print("Fuentes consultadas:")
    for fuente in fuentes or ["ninguna: la pregunta no se parece a ningún documento"]:
        print(f"  - {fuente}")
