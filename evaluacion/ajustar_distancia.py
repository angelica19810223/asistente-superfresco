"""Ayuda a elegir DISTANCIA_MAXIMA: muestra la distancia del fragmento más cercano
para preguntas del tema y de otros temas. El límite debe quedar entre los dos grupos.

    python evaluacion/ajustar_distancia.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag.base_vectorial import buscar  # noqa: E402

EXTRA_OTRO_TEMA = ["¿Venden licor?", "¿Cómo está el clima en Popayán hoy?",
                   "Recomiéndame una película", "¿Cuánto cuesta un iPhone?",
                   "¿Cómo hago una tutela?"]

with open(Path(__file__).resolve().parent / "preguntas_prueba.csv", encoding="utf-8") as f:
    filas = list(csv.DictReader(f))
tema = [r["pregunta"] for r in filas if r["respuesta_esperada"] != "FUERA_DE_TEMA"]
otro = [r["pregunta"] for r in filas if r["respuesta_esperada"] == "FUERA_DE_TEMA"] + EXTRA_OTRO_TEMA

d_tema = []
print("\nPREGUNTAS DEL TEMA")
for q in tema:
    d = buscar(q, k=1)[0]["distancia"]; d_tema.append(d)
    print(f"  {d:.3f}  {q}")
d_otro = []
print("\nPREGUNTAS DE OTROS TEMAS")
for q in otro:
    d = buscar(q, k=1)[0]["distancia"]; d_otro.append(d)
    print(f"  {d:.3f}  {q}")
print(f"\nMayor distancia de una pregunta del tema:    {max(d_tema):.3f}")
print(f"Menor distancia de una pregunta de otro tema: {min(d_otro):.3f}")
if max(d_tema) < min(d_otro):
    print(f"Sugerencia: DISTANCIA_MAXIMA = {(max(d_tema) + min(d_otro)) / 2:.2f} (punto medio)")
else:
    print("Los grupos se cruzan: elija un valor que deje pasar casi todas las del tema;"
          " el modelo rechaza las demás con NO_ENCONTRADO.")
