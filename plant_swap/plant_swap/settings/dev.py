from .base import *  # noqa
from datetime import timedelta

DEBUG = True
INSTALLED_APPS += ["debug_toolbar"]  # was "django_debug_toolbar" — wrong
MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
INTERNAL_IPS = ["127.0.0.1"]
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
HEADLESS_JWT_ACCESS_TOKEN_EXPIRY = timedelta(hours=1)