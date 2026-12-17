import os

# Required by django-cf's D1 backend for synchronous Django ORM access.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "1")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "selfcheck.settings")

from django.core.wsgi import get_wsgi_application
from workers import wsgi

application = get_wsgi_application()
Default = wsgi.entrypoint(application)
