"""
Modelos para la aplicación de migración de medidores.
Estos modelos representan la estructura de los medidores en las bases de datos.
"""
from django.db import models


class MedidorOrigen(models.Model):
    """
    Modelo que representa un medidor en la base de datos de origen.
    Este es un modelo ejemplo - ajustar según la estructura real del notebook.
    """
    _database_origin = 'source'

    # Campos comunes de un medidor (ajustar según necesidad)
    numero_medidor = models.CharField(max_length=100, unique=True)
    nombre_cliente = models.CharField(max_length=255, blank=True, null=True)
    direccion = models.TextField(blank=True, null=True)
    tipo_medidor = models.CharField(max_length=50, blank=True, null=True)
    estado = models.CharField(max_length=50, blank=True, null=True)
    fecha_instalacion = models.DateField(blank=True, null=True)
    lectura_actual = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    # Metadatos
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'medidores'  # Nombre de la tabla en la BD de origen
        managed = False  # Django no manejará esta tabla
        verbose_name = 'Medidor de Origen'
        verbose_name_plural = 'Medidores de Origen'

    def __str__(self):
        return f"{self.numero_medidor} - {self.nombre_cliente}"


class MedidorDestino(models.Model):
    """
    Modelo que representa un medidor en la base de datos de destino.
    Este es un modelo ejemplo - ajustar según la estructura real del notebook.
    """
    _database_origin = 'target'

    # Campos comunes de un medidor (ajustar según necesidad)
    numero_medidor = models.CharField(max_length=100, unique=True)
    nombre_cliente = models.CharField(max_length=255, blank=True, null=True)
    direccion = models.TextField(blank=True, null=True)
    tipo_medidor = models.CharField(max_length=50, blank=True, null=True)
    estado = models.CharField(max_length=50, blank=True, null=True)
    fecha_instalacion = models.DateField(blank=True, null=True)
    lectura_actual = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    # Metadatos
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'medidores'  # Nombre de la tabla en la BD de destino
        managed = False  # Django no manejará esta tabla
        verbose_name = 'Medidor de Destino'
        verbose_name_plural = 'Medidores de Destino'

    def __str__(self):
        return f"{self.numero_medidor} - {self.nombre_cliente}"


class RegistroMigracion(models.Model):
    """
    Modelo para llevar registro de las migraciones realizadas.
    Este modelo se guardará en la base de datos default de Django.
    """
    numero_medidor = models.CharField(max_length=100)
    fecha_migracion = models.DateTimeField(auto_now_add=True)
    estado_migracion = models.CharField(
        max_length=20,
        choices=[
            ('exito', 'Éxito'),
            ('error', 'Error'),
            ('pendiente', 'Pendiente'),
        ],
        default='pendiente'
    )
    mensaje_error = models.TextField(blank=True, null=True)
    datos_migrados = models.JSONField(blank=True, null=True)
    
    # Información adicional
    usuario = models.CharField(max_length=100, blank=True, null=True)
    duracion_segundos = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    class Meta:
        db_table = 'registro_migracion'
        verbose_name = 'Registro de Migración'
        verbose_name_plural = 'Registros de Migración'
        ordering = ['-fecha_migracion']

    def __str__(self):
        return f"Migración {self.numero_medidor} - {self.estado_migracion}"
