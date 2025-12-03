#!/usr/bin/env python3
"""
Script de ejemplo para usar el servicio de migración de medidores.

Este script muestra cómo usar la clase MigracionService de forma programática.
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from migracion_medidores.services import MigracionService
from migracion_medidores.models import MedidorOrigen


def ejemplo_migracion_completa():
    """Ejemplo: Migrar todos los medidores"""
    print("=== Ejemplo 1: Migración Completa ===\n")
    
    servicio = MigracionService()
    
    # Obtener todos los medidores
    medidores = servicio.obtener_medidores_origen()
    print(f"Total de medidores en origen: {len(medidores)}\n")
    
    # Migrar en lotes de 50
    if medidores:
        resultado = servicio.migrar_lote(medidores, batch_size=50)
        
        print("Resultados:")
        print(f"- Total procesados: {resultado['total']}")
        print(f"- Exitosos: {resultado['exitosos']}")
        print(f"- Fallidos: {resultado['fallidos']}")
        print(f"- Duración: {resultado['duracion_segundos']:.2f} segundos")
        print(f"- Promedio: {resultado['promedio_por_registro']:.3f} seg/registro")


def ejemplo_migracion_filtrada():
    """Ejemplo: Migrar medidores con filtros"""
    print("\n=== Ejemplo 2: Migración Filtrada ===\n")
    
    servicio = MigracionService()
    
    # Obtener medidores con filtros
    filtros = {
        'tipo_medidor': 'residencial',
        'estado': 'activo'
    }
    medidores = servicio.obtener_medidores_origen(filtros)
    print(f"Medidores que cumplen filtros: {len(medidores)}\n")
    
    # Migrar solo los primeros 10
    if medidores:
        medidores_limitados = medidores[:10]
        resultado = servicio.migrar_lote(medidores_limitados, batch_size=5)
        
        print("Resultados:")
        print(f"- Exitosos: {resultado['exitosos']}")
        print(f"- Fallidos: {resultado['fallidos']}")


def ejemplo_medidor_individual():
    """Ejemplo: Migrar un medidor específico"""
    print("\n=== Ejemplo 3: Migración Individual ===\n")
    
    servicio = MigracionService()
    
    try:
        # Obtener un medidor específico
        medidor = MedidorOrigen.objects.using('source_db').filter(
            numero_medidor='MED-12345'
        ).first()
        
        if medidor:
            print(f"Migrando medidor: {medidor.numero_medidor}")
            exito, error = servicio.migrar_medidor(medidor)
            
            if exito:
                print("✓ Medidor migrado exitosamente")
            else:
                print(f"✗ Error: {error}")
        else:
            print("Medidor no encontrado")
            
    except Exception as e:
        print(f"Error: {str(e)}")


def ejemplo_estadisticas():
    """Ejemplo: Obtener estadísticas"""
    print("\n=== Ejemplo 4: Estadísticas ===\n")
    
    servicio = MigracionService()
    stats = servicio.obtener_estadisticas()
    
    print("Estadísticas de migraciones:")
    print(f"- Total de migraciones: {stats['total_migraciones']}")
    print(f"- Exitosas: {stats['exitosas']}")
    print(f"- Fallidas: {stats['fallidas']}")
    print(f"- Tasa de éxito: {stats['tasa_exito']:.2f}%")


def ejemplo_consulta_directa():
    """Ejemplo: Consultar bases de datos directamente"""
    print("\n=== Ejemplo 5: Consultas Directas ===\n")
    
    # Contar medidores en origen
    try:
        total_origen = MedidorOrigen.objects.using('source_db').count()
        print(f"Total medidores en BD origen: {total_origen}")
        
        # Medidores activos
        activos = MedidorOrigen.objects.using('source_db').filter(
            estado='activo'
        ).count()
        print(f"Medidores activos: {activos}")
        
        # Medidores por tipo
        print("\nMedidores por tipo:")
        tipos = MedidorOrigen.objects.using('source_db').values(
            'tipo_medidor'
        ).distinct()
        for tipo in tipos:
            count = MedidorOrigen.objects.using('source_db').filter(
                tipo_medidor=tipo['tipo_medidor']
            ).count()
            print(f"  - {tipo['tipo_medidor']}: {count}")
            
    except Exception as e:
        print(f"Error al consultar BD: {str(e)}")


if __name__ == '__main__':
    print("╔═══════════════════════════════════════════════╗")
    print("║  Sistema de Migración de Medidores - Django  ║")
    print("║        Ejemplos de Uso Programático          ║")
    print("╚═══════════════════════════════════════════════╝\n")
    
    # Descomentar el ejemplo que quieras ejecutar:
    
    # ejemplo_estadisticas()
    # ejemplo_consulta_directa()
    # ejemplo_medidor_individual()
    # ejemplo_migracion_filtrada()
    # ejemplo_migracion_completa()
    
    print("\n⚠️  Para ejecutar los ejemplos, descomenta la función deseada.")
    print("💡 Asegúrate de tener configuradas las bases de datos en .env")
