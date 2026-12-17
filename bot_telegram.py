"""El canal: Matri en Telegram, usando el núcleo RAG.

Antes de correrlo:
  1. En Telegram, abra un chat con @BotFather, envíe /newbot y siga las instrucciones.
  2. Copie el token que le entrega y péguelo en el archivo .env  (TELEGRAM_TOKEN=...).
  3. Cargue la base vectorial:  python indexar.py
  4. Cree la tabla en PostgreSQL con  sql/01_tabla_conversaciones.sql  y complete PG_... en .env
Luego:
    python bot_telegram.py
El bot responde mientras este programa esté abierto (Ctrl+C lo detiene).
Cada pregunta queda guardada en la tabla conversaciones, con un código anónimo.
"""
import asyncio
import re
import time
import unicodedata

from telegram import ReplyKeyboardMarkup, Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from config import TELEGRAM_TOKEN
from rag.conversaciones import codigo_anonimo, guardar_conversacion
from rag.responder import responder_detalle

BIENVENIDA = ("¡Hola! Soy Matri 🎓, el asistente que responde sobre la matrícula de educación "
              "superior en el Cauca entre 2022 y 2025, con datos públicos del SNIES.\n\n"
              "Pregúnteme por matriculados por año, institución, programa, municipio, sexo o "
              "modalidad. Escriba su pregunta o toque un botón.\n\n"
              "Aviso: sus preguntas quedan registradas de forma anónima (sin su nombre ni su "
              "usuario de Telegram) para mejorar el asistente.")

BOTONES = ReplyKeyboardMarkup([
    ["¿Cuántos matriculados tuvo el Cauca en 2025?", "¿Cuántos estudiantes tuvo Unicomfacauca en 2024?"],
    ["¿Qué municipio tiene más matriculados?", "¿Cuánto creció la matrícula virtual?"],
    ["¿Qué es un matriculado en el SNIES?"],
], resize_keyboard=True)

# Palabras de cortesía. Un mensaje que solo tiene estas no es una pregunta.
CORTESIA = set("hola holi hey saludos buenas buenos buen dia dias tarde tardes noche noches "
               "que tal como estas esta usted muy bien matri ok vale listo perfecto genial "
               "gracias muchas mil amable chao adios hasta luego pronto".split())


def contestar_cortesia(texto):
    """Contesta un saludo, un gracias o una despedida. Si es una pregunta, devuelve None."""
    texto = unicodedata.normalize("NFD", texto.lower())   # separa las tildes de las letras
    texto = texto.encode("ascii", "ignore").decode()      # y las quita: "días" queda "dias"
    palabras = set(re.findall(r"[a-z]+", texto))          # deja solo las palabras
    if palabras - CORTESIA:                               # sobra alguna palabra: es una pregunta
        return None
    if "gracias" in palabras:
        return "¡Con gusto! 😊 Si tiene otra pregunta sobre la matrícula del Cauca, aquí estoy."
    if palabras & {"chao", "adios", "luego"}:
        return "¡Hasta pronto! Gracias por consultar a Matri."
    return BIENVENIDA


async def inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde al comando /start con la bienvenida y los botones."""
    await update.message.reply_text(BIENVENIDA, reply_markup=BOTONES)


async def mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde cualquier mensaje: la cortesía directo y las preguntas con el RAG."""
    pregunta = update.message.text
    saludo = contestar_cortesia(pregunta)
    if saludo:                                                          # un saludo no se busca ni se guarda
        await update.message.reply_text(saludo, reply_markup=BOTONES)
        return
    await update.message.chat.send_action(ChatAction.TYPING)           # muestra "escribiendo..."
    inicio_t = time.time()
    r = await asyncio.to_thread(responder_detalle, pregunta)           # el RAG corre sin bloquear el bot
    segundos = time.time() - inicio_t
    respuesta = r["respuesta"]
    documento = r["fuentes"][0].split(" (")[0] if r["fuentes"] else None
    if documento:                                                       # cita el documento más relevante
        respuesta += f"\n\n📄 Fuente: {documento}"
    await update.message.reply_text(respuesta, reply_markup=BOTONES)
    persona = codigo_anonimo(update.effective_user.id)                 # código anónimo, nunca el nombre
    await asyncio.to_thread(guardar_conversacion, persona, pregunta, r["respuesta"], documento,
                            r["distancia"], r["respondida"], segundos)
    print(f"  {persona} · {segundos:.1f} s · {'respondida' if r['respondida'] else 'sin respuesta'}")


def main():
    if not TELEGRAM_TOKEN:
        raise SystemExit("Falta TELEGRAM_TOKEN en el archivo .env (ver README).")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", inicio))                          # /start
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensaje))  # todo lo demás
    print("Matri está en línea en Telegram. Ctrl+C para detenerlo.")
    app.run_polling()                                                          # pregunta a Telegram si hay mensajes nuevos


if __name__ == "__main__":
    main()
