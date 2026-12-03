"""WSGI-приложение (используется gunicorn в контейнере)."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "drivemaster.settings")
application = get_wsgi_application()
