# plant_swap/settings/prod.py
from .base import *  # noqa

DEBUG = False

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")
# e.g. DJANGO_ALLOWED_HOSTS=plantswap.mrplusmr.com in your prod .env
# No default here on purpose — if this isn't set explicitly in prod,
# Django should refuse to serve rather than silently allow everything.

# --- Trust Traefik's forwarded headers ---
# Your other stacks run behind Traefik on arnold-t4; Django needs to know
# requests arriving as plain HTTP from Traefik were actually HTTPS from
# the browser's perspective, or it'll never think a request was "secure."
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True

# --- Force HTTPS ---
SECURE_SSL_REDIRECT = True
# Any plain HTTP request gets redirected to HTTPS before Django does
# anything else with it.

# --- HSTS (tells browsers to refuse HTTP entirely, even if someone types it) ---
SECURE_HSTS_SECONDS = 31536000  # 1 year, once you're confident HTTPS is solid
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
# Worth starting this at something short like 3600 (1 hour) for the first
# deploy and raising it once you've confirmed HTTPS works reliably — HSTS
# is sticky in the browser and hard to walk back if something's misconfigured.

# --- Cookies only ever sent over HTTPS ---
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# --- CSRF needs to know your real domain(s) explicitly ---
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS")
# e.g. https://plantswap.mrplusmr.com — without this, POST/PUT requests
# from your React frontend will get rejected with a CSRF failure once
# DEBUG is off, even if everything else is right.

# --- Prevent clickjacking / MIME sniffing ---
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True

# --- CORS gets tightened, not left at the dev default ---
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS")
# In dev this defaulted to localhost:5173; in prod it must be your real
# frontend origin(s), not a default — same reasoning as ALLOWED_HOSTS.

#--- SMTP Settings ---
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.resend.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'resend'                    
EMAIL_HOST_PASSWORD = env('RESEND_API_KEY')      
DEFAULT_FROM_EMAIL = 'noreply@lcplantswap.com'     