"""UNIMAP конфигурациясы.

Мәндер ортаның айнымалыларынан (.env файлы немесе Render Environment) оқылады.
"""
import os
import secrets

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
EXAMPLE_PATH = os.path.join(BASE_DIR, ".env.example")


def ensure_env_file():
    """.env жоқ болса, .env.example негізінде кездейсоқ SECRET_KEY-мен жасайды."""
    if os.path.exists(ENV_PATH) or not os.path.exists(EXAMPLE_PATH):
        return
    try:
        with open(EXAMPLE_PATH, encoding="utf-8") as fh:
            text = fh.read().replace("change-me-to-a-long-random-string", secrets.token_hex(32))
        with open(ENV_PATH, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        pass  # тек оқуға арналған файлдық жүйе: әдепкі мәндер қолданылады


ensure_env_file()
load_dotenv(ENV_PATH)  # бар орта айнымалыларын (мысалы, Render) қайта жазбайды


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "unimap-local-dev-secret-change-me")
    DATABASE = os.environ.get("DATABASE_PATH") or os.path.join(BASE_DIR, "instance", "unimap.db")
    STUDIO_PASSWORD = os.environ.get("STUDIO_PASSWORD", "unimap2026")
    SCHOOL_NAME = os.environ.get("SCHOOL_NAME", "№19 мектеп-гимназиясы")
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    JSON_AS_ASCII = False
    TEMPLATES_AUTO_RELOAD = True
