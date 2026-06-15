"""
URL configuration for core project (the MASTER switchboard).

Every incoming URL is checked against `urlpatterns` top-to-bottom until one matches.
We keep this file thin: it only delegates to each app's own urls.py via include().
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),          # Django's built-in admin panel
    path('', include('employees.urls')),      # Hand everything else to the employees app
]

# During development (DEBUG=True), let Django serve uploaded media files.
# In production a real web server (nginx, etc.) handles this instead.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
