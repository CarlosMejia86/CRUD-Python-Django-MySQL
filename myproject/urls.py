"""
URL configuration for myproject project.
Incluye las URLs de la aplicación gestion y el admin.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    # Redirigir la raíz al listado de pedidos
    path('', RedirectView.as_view(url='/pedidos/', permanent=False)),
    # Incluir las URLs de autenticación de Django (login, logout, etc)
    path('cuentas/', include('django.contrib.auth.urls')),
    # Incluir todas las URLs de la app gestion
    path('', include('gestion.urls')),
]
