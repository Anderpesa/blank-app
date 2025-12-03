"""
URLs para la aplicación de migración de medidores.
"""
from django.urls import path
from . import views

app_name = 'migracion_medidores'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('api/estadisticas/', views.EstadisticasAPIView.as_view(), name='api-estadisticas'),
    path('api/iniciar-migracion/', views.IniciarMigracionAPIView.as_view(), name='api-iniciar-migracion'),
    path('api/registros/', views.RegistrosMigracionAPIView.as_view(), name='api-registros'),
]
