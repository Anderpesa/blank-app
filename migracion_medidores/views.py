"""
Vistas para la aplicación de migración de medidores.
"""
from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .services import MigracionService
from .models import RegistroMigracion, MedidorOrigen


class DashboardView(TemplateView):
    """Vista principal del dashboard de migración."""
    template_name = 'migracion_medidores/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        servicio = MigracionService()
        
        # Obtener estadísticas
        context['estadisticas'] = servicio.obtener_estadisticas()
        
        # Últimas migraciones
        context['ultimas_migraciones'] = RegistroMigracion.objects.all()[:10]
        
        # Contar medidores en origen
        try:
            context['total_medidores_origen'] = MedidorOrigen.objects.using('source_db').count()
        except Exception as e:
            context['total_medidores_origen'] = 0
            context['error_conexion'] = str(e)
        
        return context


class EstadisticasAPIView(View):
    """API endpoint para obtener estadísticas en JSON."""
    
    def get(self, request):
        servicio = MigracionService()
        estadisticas = servicio.obtener_estadisticas()
        
        # Agregar información adicional
        try:
            total_origen = MedidorOrigen.objects.using('source_db').count()
            estadisticas['total_medidores_origen'] = total_origen
        except Exception as e:
            estadisticas['error'] = str(e)
        
        return JsonResponse(estadisticas)


class IniciarMigracionAPIView(View):
    """API endpoint para iniciar una migración."""
    
    def post(self, request):
        try:
            servicio = MigracionService()
            
            # Obtener parámetros
            batch_size = int(request.POST.get('batch_size', 100))
            limite = request.POST.get('limite')
            if limite:
                limite = int(limite)
            
            # Obtener medidores
            medidores = servicio.obtener_medidores_origen()
            
            if limite:
                medidores = medidores[:limite]
            
            # Ejecutar migración
            resultado = servicio.migrar_lote(medidores, batch_size=batch_size)
            
            return JsonResponse({
                'status': 'success',
                'resultado': resultado
            })
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'mensaje': str(e)
            }, status=500)


class RegistrosMigracionAPIView(View):
    """API endpoint para obtener registros de migración."""
    
    def get(self, request):
        limite = int(request.GET.get('limite', 50))
        estado = request.GET.get('estado')
        
        registros = RegistroMigracion.objects.all()
        
        if estado:
            registros = registros.filter(estado_migracion=estado)
        
        registros = registros[:limite]
        
        data = [{
            'numero_medidor': r.numero_medidor,
            'fecha_migracion': r.fecha_migracion.isoformat(),
            'estado_migracion': r.estado_migracion,
            'duracion_segundos': float(r.duracion_segundos) if r.duracion_segundos else None,
            'mensaje_error': r.mensaje_error,
        } for r in registros]
        
        return JsonResponse({
            'total': len(data),
            'registros': data
        })
