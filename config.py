import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
CHAT_ID = int(os.getenv("TELEGRAM_CHAT_ID", "0"))
SESSION_NAME = os.getenv("TELEGRAM_SESSION_NAME", "telethon_reader_session")
DB_NAME = os.getenv("TELEGRAM_DB_NAME", "telegram_messages.db")
WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0")
WEB_PORT = int(os.getenv("WEB_PORT", "8000"))
