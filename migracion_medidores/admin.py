"""
Configuración del admin de Django para la aplicación de migración de medidores.
"""
from django.contrib import admin
from .models import RegistroMigracion


@admin.register(RegistroMigracion)
class RegistroMigracionAdmin(admin.ModelAdmin):
    """Admin para los registros de migración."""
    
    list_display = [
        'numero_medidor', 
        'fecha_migracion', 
        'estado_migracion', 
        'duracion_segundos',
        'usuario'
    ]
    
    list_filter = [
        'estado_migracion', 
        'fecha_migracion'
    ]
    
    search_fields = [
        'numero_medidor', 
        'mensaje_error',
        'usuario'
    ]
    
    readonly_fields = [
        'fecha_migracion', 
        'datos_migrados'
    ]
    
    date_hierarchy = 'fecha_migracion'
    
    list_per_page = 50
    
    fieldsets = (
        ('Información del Medidor', {
            'fields': ('numero_medidor', 'estado_migracion')
        }),
        ('Detalles de la Migración', {
            'fields': ('fecha_migracion', 'duracion_segundos', 'usuario', 'datos_migrados')
        }),
        ('Errores', {
            'fields': ('mensaje_error',),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        """No permitir agregar registros manualmente."""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Solo lectura."""
        return False
