import os

def env_int(name, default=0):
    value = os.getenv(name, str(default)).strip()
    try:
        return int(value)
    except ValueError:
        raise RuntimeError(f"{name} must be an integer.")

API_ID = env_int("API_ID")
API_HASH = os.getenv("API_HASH", "").strip()
SESSION_STRING = os.getenv("SESSION_STRING", "").strip()
OWNER_ID = env_int("OWNER_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
MONGO_URL = os.getenv("MONGO_URL", "").strip()
MONGO_DB = os.getenv("MONGO_DB", "roshni_userbot").strip()
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "Hindi/Hinglish")
CHAT_COOLDOWN = env_int("CHAT_COOLDOWN", 4)
TAG_COOLDOWN = env_int("TAG_COOLDOWN", 30)
MAX_MEMORY_MESSAGES = env_int("MAX_MEMORY_MESSAGES", 12)
