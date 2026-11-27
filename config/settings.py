"""Pengaturan Django (aman untuk laptop dan Vercel)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Di Vercel, variabel VERCEL otomatis ada. Di laptop tidak ada.
DI_VERCEL = bool(os.environ.get("VERCEL"))

# Di Vercel kunci rahasia diisi lewat Environment Variables.
SECRET_KEY = os.environ.get("SECRET_KEY", "kunci-pengembangan-lokal")

# Mode debug hanya menyala di laptop.
DEBUG = not DI_VERCEL

ALLOWED_HOSTS = [".vercel.app", "localhost", "127.0.0.1"]
CSRF_TRUSTED_ORIGINS = ["https://*.vercel.app"]

# Aplikasi ini tidak menyimpan data pengunjung, jadi tidak memakai database.
INSTALLED_APPS = [
    "django.contrib.staticfiles",
    "prediksi",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": ["django.template.context_processors.request"]},
}]

DATABASES = {}

LANGUAGE_CODE = "id"
TIME_ZONE = "Asia/Jakarta"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
