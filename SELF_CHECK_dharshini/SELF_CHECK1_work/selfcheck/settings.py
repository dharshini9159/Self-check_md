"""
Django settings for SELF CHECK – AI Mock Interview Platform
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Cloudflare Worker bindings/secrets are exposed through workers.env.
def _config(name, default=""):
    try:
        from workers import env as worker_env
        value = getattr(worker_env, name, None)
        if value is not None:
            return value
    except Exception:
        pass
    return os.getenv(name, default)

ON_CLOUDFLARE = str(_config("CLOUDFLARE_WORKER", "0")).lower() in ("1", "true", "yes")
SECRET_KEY = _config("DJANGO_SECRET_KEY", os.getenv("SECRET_KEY", "django-insecure-local-only-change-me"))
DEBUG = str(_config("DEBUG", "False" if ON_CLOUDFLARE else "True")).lower() in ("true", "1", "yes")
ALLOWED_HOSTS = [h.strip() for h in str(_config("ALLOWED_HOSTS", "*" if ON_CLOUDFLARE else "localhost,127.0.0.1")).split(",") if h.strip()]
CF_DEPLOY_TOKEN = _config("CF_DEPLOY_TOKEN", "")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "interviews",
    "evaluations",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "selfcheck.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "accounts.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "selfcheck.wsgi.application"
ASGI_APPLICATION = "selfcheck.asgi.application"

USE_SQLITE = os.getenv("USE_SQLITE", "True").lower() in ("true", "1", "yes")
if ON_CLOUDFLARE:
    # Cloudflare D1 binding name must match wrangler.jsonc (DB).
    DATABASES = {
        "default": {
            "ENGINE": "django_cf.db.backends.d1",
            "CLOUDFLARE_BINDING": "DB",
        }
    }
elif USE_SQLITE:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("DB_NAME", "selfcheck"),
            "USER": os.getenv("DB_USER", "postgres"),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "localhost"),
            "PORT": os.getenv("DB_PORT", "5432"),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
# Cloudflare Workers serves this directory through the Wrangler assets binding.
STATIC_ROOT = BASE_DIR / "public" / "static"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "accounts:dashboard"
LOGOUT_REDIRECT_URL = "home"

AI_PROVIDER = _config("AI_PROVIDER", "openai")
AI_API_KEY = _config("AI_API_KEY", "")
AI_BASE_URL = _config("AI_BASE_URL", "https://api.openai.com/v1")
AI_MODEL = _config("AI_MODEL", "gpt-4o-mini")
