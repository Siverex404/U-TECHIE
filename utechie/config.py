import os

from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
DEV_GUILD_ID = int(os.getenv("DEV_GUILD_ID") or 0) or None
FACES_BASE_URL = os.getenv(
    "FACES_BASE_URL",
    "https://raw.githubusercontent.com/Siverex404/U-TECHIE/main/Faces/",
)
DB_PATH = os.getenv("DB_PATH", "data/utechie.db")

# 1 de cada N mensajes
REPLY_ODDS = 8  # BotReplyM: el bot responde sin que se lo pidan
REACT_ODDS = 12  # el bot reacciona al mensaje

MAX_WORDS = 25  # tope de palabras por defecto en los mensajes de la IA (ahorra tokens); /message-size lo puede cambiar
MAX_OUTPUT_TOKENS = 300  # holgura para el JSON y para quien pida mensajes mas largos con /message-size

CONTEXT_MESSAGES = 10  # mensajes previos del canal que se le pasan a la IA
RANDOM_REPLY_COOLDOWN = 3.0  # segundos minimos entre BotReplyM en un mismo canal
MAX_CONCURRENT_AI = 4

REACTION_EMOJIS = ["😂", "👀", "🔥", "💙", "😮", "🤔", "👍", "✨", "😭", "🫡"]
