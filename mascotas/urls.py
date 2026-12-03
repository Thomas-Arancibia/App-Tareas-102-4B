from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

from . import views
from .api import MascotaViewSet

# El router crea las rutas /api/mascotas/ y /api/mascotas/<id>/
router = DefaultRouter()
router.register('mascotas', MascotaViewSet, basename='api_mascota')

urlpatterns = [
    # Aplicación web
    path('', views.inicio, name='inicio'),
    path('login/', views.iniciar_sesion, name='login'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('mascotas/', views.listar_mascotas, name='listar_mascotas'),
    path('mascotas/crear/', views.crear_mascota, name='crear_mascota'),
    path('mascotas/<int:id>/', views.detalle_mascota, name='detalle_mascota'),
    path('mascotas/<int:id>/editar/', views.editar_mascota, name='editar_mascota'),
    path('mascotas/<int:id>/eliminar/', views.eliminar_mascota, name='eliminar_mascota'),

    # API REST con JWT
    path('api/login/', TokenObtainPairView.as_view(), name='api_login'),          # entrega access y refresh
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),  # renueva el access
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),     # valida un token
    path('api/', include(router.urls)),

    # Documentación Swagger / OpenAPI
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]