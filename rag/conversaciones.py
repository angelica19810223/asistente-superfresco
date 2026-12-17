"""Guardar cada pregunta del bot en PostgreSQL (tabla conversaciones).

Se guarda: fecha y hora, un código anónimo de la persona, la pregunta, la
respuesta, el documento citado, la distancia, si quedó respondida y los segundos
que tardó. NO se guardan nombres ni usuarios de Telegram: el id de Telegram se
convierte en un código con SHA-256 y un texto secreto (SAL_ANONIMA en .env), así
que desde el código no se puede volver a la persona.

La tabla se crea con  sql/01_tabla_conversaciones.sql
Prueba:  python -m rag.conversaciones
"""
import hashlib

import psycopg

from config import PG_BASE, PG_CLAVE, PG_HOST, PG_PORT, PG_USUARIO, SAL_ANONIMA


def codigo_anonimo(id_telegram):
    """Convierte el id de Telegram en un código corto que no identifica a la persona."""
    resumen = hashlib.sha256(f"{SAL_ANONIMA}-{id_telegram}".encode()).hexdigest()
    return "P-" + resumen[:10]


def conectar():
    return psycopg.connect(host=PG_HOST, port=PG_PORT, dbname=PG_BASE,
                           user=PG_USUARIO, password=PG_CLAVE, connect_timeout=5)


def guardar_conversacion(persona, pregunta, respuesta, documento, distancia,
                         respondida, segundos, canal="telegram"):
    """Inserta una fila. Si PostgreSQL no responde, avisa y el bot sigue funcionando."""
    try:
        with conectar() as conexion:
            conexion.execute(
                """INSERT INTO conversaciones
                   (codigo_persona, canal, pregunta, respuesta, documento_citado,
                    distancia, respondida, segundos)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (persona, canal, pregunta, respuesta, documento,
                 None if distancia is None else round(float(distancia), 4),
                 respondida, round(float(segundos), 2)))
        return True
    except Exception as error:
        print(f"  AVISO: no se pudo guardar en PostgreSQL ({str(error)[:120]})")
        return False


if __name__ == "__main__":
    ok = guardar_conversacion(codigo_anonimo("prueba"), "Pregunta de prueba", "Respuesta de prueba",
                              None, 0.5, False, 0.1, canal="prueba")
    print("Se guardó una fila de prueba (canal = 'prueba')." if ok else "No se pudo guardar.")
