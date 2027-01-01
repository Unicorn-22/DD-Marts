import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Environment Variables
load_dotenv(BASE_DIR / ".env")

# Google Login
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")

# Media Files
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Security Settings
SECRET_KEY = os.environ["SECRET_KEY"]

DEBUG = os.getenv("DEBUG") == "True"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]


# Installed Applications
INSTALLED_APPS = [
    f"django.contrib.{app}"
    for app in (
        "admin",
        "auth",
        "contenttypes",
        "sessions",
        "messages",
        "staticfiles",
    )
] + [
    "rest_framework",
    "corsheaders",
    "shop",
]


# Middleware
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]


ROOT_URLCONF = "config.urls"


# Templates
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# Database Configuration
if os.getenv("DB_NAME"):
    db_port = os.getenv("DB_PORT", "3306").strip()
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.getenv("DB_NAME", "").strip(),
            "USER": os.getenv("DB_USER", "").strip(),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "").strip(),
            "PORT": db_port or "3306",
            "CONN_MAX_AGE": 60,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# Custom User Model
AUTH_USER_MODEL = "shop.User"


# Password Validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            + validator
        )
    }
    for validator in (
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]


# Django REST Framework
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
}


# CORS & CSRF Configuration
env_cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "https://dd-marts-frontend.onrender.com",
    *env_cors_origins,
]

CSRF_TRUSTED_ORIGINS = [
    "https://dd-marts.onrender.com",
    *CORS_ALLOWED_ORIGINS,
]


# Static Files
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"


# Time Zone
TIME_ZONE = "Asia/Kolkata"
USE_TZ = True


# Default Primary Key
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
