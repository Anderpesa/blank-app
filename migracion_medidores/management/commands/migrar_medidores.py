"""
Comando de Django para migrar medidores de una base de datos a otra.
Uso: python manage.py migrar_medidores [opciones]
"""
from django.core.management.base import BaseCommand, CommandError
from migracion_medidores.services import MigracionService
from migracion_medidores.models import MedidorOrigen
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Migra medidores de la base de datos de origen a la de destino'

    def add_arguments(self, parser):
        """Define los argumentos del comando."""
        parser.add_argument(
            '--batch-size',
            type=int,
            default=100,
            help='Tamaño del lote para procesar medidores (default: 100)'
        )
        
        parser.add_argument(
            '--numero-medidor',
            type=str,
            help='Migrar un medidor específico por su número'
        )
        
        parser.add_argument(
            '--tipo',
            type=str,
            help='Filtrar medidores por tipo'
        )
        
        parser.add_argument(
            '--estado',
            type=str,
            help='Filtrar medidores por estado'
        )
        
        parser.add_argument(
            '--limite',
            type=int,
            help='Límite de medidores a migrar (para pruebas)'
        )
        
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Simula la migración sin guardar cambios'
        )

    def handle(self, *args, **options):
        """Ejecuta el comando de migración."""
        self.stdout.write(self.style.SUCCESS('=== Iniciando migración de medidores ==='))
        
        # Crear instancia del servicio
        servicio = MigracionService()
        
        # Construir filtros
        filtros = {}
        if options['numero_medidor']:
            filtros['numero_medidor'] = options['numero_medidor']
        if options['tipo']:
            filtros['tipo_medidor'] = options['tipo']
        if options['estado']:
            filtros['estado'] = options['estado']
        
        try:
            # Obtener medidores de origen
            self.stdout.write('Obteniendo medidores de la base de datos de origen...')
            medidores = servicio.obtener_medidores_origen(filtros)
            
            if not medidores:
                self.stdout.write(self.style.WARNING('No se encontraron medidores con los filtros especificados'))
                return
            
            # Aplicar límite si se especificó
            if options['limite']:
                medidores = medidores[:options['limite']]
            
            total = len(medidores)
            self.stdout.write(self.style.SUCCESS(f'Se encontraron {total} medidores para migrar'))
            
            # Modo dry-run
            if options['dry_run']:
                self.stdout.write(self.style.WARNING('=== MODO DRY-RUN: No se realizarán cambios ==='))
                for i, medidor in enumerate(medidores[:10], 1):  # Mostrar solo los primeros 10
                    self.stdout.write(f"{i}. {medidor.numero_medidor} - {medidor.nombre_cliente}")
                if total > 10:
                    self.stdout.write(f"... y {total - 10} más")
                return
            
            # Confirmar migración
            if total > 100:
                confirmar = input(f'¿Está seguro de migrar {total} medidores? (s/n): ')
                if confirmar.lower() != 's':
                    self.stdout.write(self.style.WARNING('Migración cancelada'))
                    return
            
            # Ejecutar migración
            self.stdout.write(self.style.SUCCESS('Iniciando migración...'))
            resultado = servicio.migrar_lote(
                medidores, 
                batch_size=options['batch_size']
            )
            
            # Mostrar resultados
            self.stdout.write(self.style.SUCCESS('\n=== Migración completada ==='))
            self.stdout.write(f"Total procesados: {resultado['total']}")
            self.stdout.write(self.style.SUCCESS(f"Exitosos: {resultado['exitosos']}"))
            if resultado['fallidos'] > 0:
                self.stdout.write(self.style.ERROR(f"Fallidos: {resultado['fallidos']}"))
            self.stdout.write(f"Duración total: {resultado['duracion_segundos']:.2f} segundos")
            self.stdout.write(f"Promedio por registro: {resultado['promedio_por_registro']:.3f} segundos")
            
            # Mostrar estadísticas generales
            stats = servicio.obtener_estadisticas()
            self.stdout.write(f"\n=== Estadísticas generales ===")
            self.stdout.write(f"Total de migraciones históricas: {stats['total_migraciones']}")
            self.stdout.write(f"Tasa de éxito: {stats['tasa_exito']:.2f}%")
            
        except Exception as e:
            raise CommandError(f'Error durante la migración: {str(e)}')
