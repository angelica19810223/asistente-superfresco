"""Une dos evaluaciones en una tabla y la escribe en evaluacion/resultados.md.

    python evaluacion/resumen.py base k2
Lee evaluacion/detalle_base.csv y evaluacion/detalle_k2.csv (ya revisados a mano).
"""
import csv
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent


def medir(etiqueta):
    with open(CARPETA / f"detalle_{etiqueta}.csv", encoding="utf-8-sig") as f:
        filas = list(csv.DictReader(f))
    tema = [r for r in filas if r["tipo"] == "tema"]
    otro = [r for r in filas if r["tipo"] == "otro_tema"]
    cuenta = lambda v: sum(r["calificacion"] == v for r in tema)   # noqa: E731
    cfg = CARPETA / f"config_{etiqueta}.txt"
    return {
        "Configuración": cfg.read_text(encoding="utf-8") if cfg.exists() else etiqueta,
        "Documento correcto (de 12)": sum(r["documento_correcto"] == "si" for r in tema),
        "Respuestas correctas": cuenta("correcta"),
        "Respuestas parciales": cuenta("parcial"),
        "Respuestas incorrectas": cuenta("incorrecta"),
        "Sin revisar": cuenta("revisar"),
        "Otros temas rechazados (de 3)": sum(r["calificacion"] == "rechazada" for r in otro),
        "Tiempo promedio (s)": f"{sum(float(r['segundos']) for r in filas) / len(filas):.1f}",
    }


def main():
    etiquetas = sys.argv[1:] or ["base"]
    medidas = {e: medir(e) for e in etiquetas}
    lineas = ["# Resultados de la evaluación de Matri", "",
              "Quince preguntas de `preguntas_prueba.csv`: doce del tema y tres de otros temas.", "",
              "| Medida | " + " | ".join(etiquetas) + " |",
              "|---|" + "---|" * len(etiquetas)]
    for medida in medidas[etiquetas[0]]:
        lineas.append(f"| {medida} | " + " | ".join(str(medidas[e][medida]) for e in etiquetas) + " |")
    lineas += ["", "## Con cuál nos quedamos y por qué", "",
               "ESCRIBIR AQUÍ la conclusión: qué configuración se elige y qué cifra de la tabla lo justifica.", ""]
    (CARPETA / "resultados.md").write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
