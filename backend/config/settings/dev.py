"""Development settings: SQLite fallback when DATABASE_URL is not configured."""

from .base import *  # noqa: F403, F401
from .base import BASE_DIR, env

DEBUG = True
ALLOWED_HOSTS = ["*"]

if env("DATABASE_URL", default=""):
    DATABASES = {"default": env.db("DATABASE_URL")}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

CORS_ALLOW_ALL_ORIGINS = True
