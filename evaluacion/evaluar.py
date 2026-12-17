"""Evalúa a Matri con las 15 preguntas de evaluacion/preguntas_prueba.csv.

Mide cuatro cosas:
  1. En cuántas preguntas del tema encuentra el documento correcto (el primero citado).
  2. Cuántas respuestas son correctas, parciales o incorrectas.
  3. Cuántas preguntas de otros temas rechaza.
  4. Cuánto tarda en promedio.

Uso (desde la carpeta del proyecto, con Ollama abierto):
    python evaluacion/evaluar.py --etiqueta base
    python evaluacion/evaluar.py --etiqueta k2 --k 2                 # cambia el número de fragmentos
    python evaluacion/evaluar.py --etiqueta d070 --distancia 0.70    # cambia la distancia máxima
    python evaluacion/evaluar.py --etiqueta llama --modelo llama3.2:3b
Para cambiar el tamaño del fragmento: TAMANO_FRAGMENTO=400 en .env, python indexar.py,
y luego  python evaluacion/evaluar.py --etiqueta frag400

Guarda el detalle en evaluacion/detalle_<etiqueta>.csv. La columna "calificacion" se
llena sola comparando las cifras de la respuesta esperada; las filas que digan
"revisar" (y cualquiera que no les convenza) se corrigen a mano con correcta, parcial o
incorrecta. Después:  python evaluacion/resumen.py base k2
"""
import argparse
import csv
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # para importar config y rag

from config import DISTANCIA_MAXIMA, FRAGMENTOS_A_RECUPERAR, MODELO_LLM, TAMANO_FRAGMENTO  # noqa: E402
from rag.responder import responder_detalle  # noqa: E402

CARPETA = Path(__file__).resolve().parent


def cifras(texto):
    """Extrae las cifras de un texto: '53.638 y 95,7 %' -> {'53638', '95,7'}."""
    return {c.replace(".", "") for c in re.findall(r"\d[\d.]*(?:,\d+)?", texto)
            if len(c.replace(".", "").replace(",", "")) >= 2 or "," in c}


def calificar(esperada, respuesta, respondida):
    """correcta / parcial / incorrecta según cuántas cifras esperadas aparecen; 'revisar' si no hay cifras."""
    if not respondida:
        return "incorrecta"
    esperadas = cifras(esperada)
    if not esperadas:
        return "revisar"
    halladas = esperadas & cifras(respuesta)
    if halladas == esperadas:
        return "correcta"
    return "parcial" if halladas else "incorrecta"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--etiqueta", default="base")
    p.add_argument("--k", type=int, default=FRAGMENTOS_A_RECUPERAR)
    p.add_argument("--distancia", type=float, default=DISTANCIA_MAXIMA)
    p.add_argument("--modelo", default=MODELO_LLM)
    a = p.parse_args()

    with open(CARPETA / "preguntas_prueba.csv", encoding="utf-8") as f:
        preguntas = list(csv.DictReader(f))

    print(f"\nEvaluación '{a.etiqueta}': modelo={a.modelo} k={a.k} distancia={a.distancia} "
          f"fragmento={TAMANO_FRAGMENTO}\n")
    responder_detalle("calentar el modelo", modelo=a.modelo, k=a.k, distancia_maxima=a.distancia)
    filas = []
    for i, q in enumerate(preguntas, 1):
        inicio = time.time()
        r = responder_detalle(q["pregunta"], modelo=a.modelo, k=a.k, distancia_maxima=a.distancia)
        seg = time.time() - inicio
        fuera = q["respuesta_esperada"].strip() == "FUERA_DE_TEMA"
        doc = r["fuentes"][0].split(" (")[0] if r["fuentes"] else ""
        if fuera:
            doc_ok, calif = "", ("rechazada" if not r["respondida"] else "no_rechazada")
        else:
            doc_ok = "si" if doc in q["documento_esperado"].split("|") else "no"
            calif = calificar(q["respuesta_esperada"], r["respuesta"], r["respondida"])
        filas.append({"pregunta": q["pregunta"], "tipo": "otro_tema" if fuera else "tema",
                      "documento_esperado": q["documento_esperado"], "documento_citado": doc,
                      "documento_correcto": doc_ok,
                      "distancia": "" if r["distancia"] is None else f"{r['distancia']:.3f}",
                      "respondida": "si" if r["respondida"] else "no",
                      "segundos": f"{seg:.2f}", "calificacion": calif,
                      "respuesta_esperada": q["respuesta_esperada"],
                      "respuesta": r["respuesta"].replace("\n", " ")})
        print(f"{i:2d}. [{calif:12s}] {seg:5.1f} s  dist {filas[-1]['distancia']:>5s}  {q['pregunta']}")

    salida = CARPETA / f"detalle_{a.etiqueta}.csv"
    with open(salida, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    with open(CARPETA / f"config_{a.etiqueta}.txt", "w", encoding="utf-8") as f:
        f.write(f"modelo={a.modelo}; fragmentos={a.k}; distancia={a.distancia}; "
                f"tamano_fragmento={TAMANO_FRAGMENTO}")
    print(f"\nDetalle guardado en {salida}. Revise la columna 'calificacion' y luego corra:")
    print(f"  python evaluacion/resumen.py {a.etiqueta} <otra_etiqueta>")


if __name__ == "__main__":
    main()
