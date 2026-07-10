"""ASGI config for lokneit project."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lokneit.settings')

application = get_asgi_application()
