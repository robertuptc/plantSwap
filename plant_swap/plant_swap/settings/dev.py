from .base import *  # noqa
from datetime import timedelta

DEBUG = True
INSTALLED_APPS += ["debug_toolbar"]  # was "django_debug_toolbar" — wrong
MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
INTERNAL_IPS = ["127.0.0.1"]
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
HEADLESS_JWT_ACCESS_TOKEN_EXPIRY = timedelta(hours=1)
#--- SMTP Settings ---
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.resend.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'resend'                    
EMAIL_HOST_PASSWORD = env('RESEND_API_KEY')      
DEFAULT_FROM_EMAIL = 'noreply@lcplantswap.com'   