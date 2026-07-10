"""WSGI config for lokneit project."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lokneit.settings')

application = get_wsgi_application()
