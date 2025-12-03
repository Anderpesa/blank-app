"""
Router de bases de datos para la aplicación de migración de medidores.
Dirige las consultas a las bases de datos apropiadas según el modelo.
"""


class MedidoresRouter:
    """
    Router que controla todas las operaciones de base de datos para los modelos
    de la aplicación migracion_medidores.
    """

    def db_for_read(self, model, **hints):
        """
        Intenta leer desde la base de datos de origen si el modelo
        está marcado como tal.
        """
        if hasattr(model, '_database_origin'):
            if model._database_origin == 'source':
                return 'source_db'
            elif model._database_origin == 'target':
                return 'target_db'
        return None

    def db_for_write(self, model, **hints):
        """
        Intenta escribir en la base de datos de destino si el modelo
        está marcado como tal.
        """
        if hasattr(model, '_database_origin'):
            if model._database_origin == 'source':
                return 'source_db'
            elif model._database_origin == 'target':
                return 'target_db'
        return None

    def allow_relation(self, obj1, obj2, **hints):
        """
        Permite relaciones si ambos objetos están en la misma base de datos.
        """
        if hasattr(obj1._meta.model, '_database_origin') and \
           hasattr(obj2._meta.model, '_database_origin'):
            if obj1._meta.model._database_origin == obj2._meta.model._database_origin:
                return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Controla qué aplicaciones pueden migrar en qué base de datos.
        """
        # Solo permitir migraciones de la app migracion_medidores en la BD default
        if app_label == 'migracion_medidores':
            return db == 'default'
        return None
