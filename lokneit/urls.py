"""
Root URL configuration for LokNet.

Delegates to each app's own urls.py to keep things modular:
- accounts/  -> registration, login, logout, profiles, follow system
- posts/     -> feed, post CRUD, comments, likes
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('', include('posts.urls', namespace='posts')),
]

# Serve user-uploaded media (avatars, post images) during local development.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
