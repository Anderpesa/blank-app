"""
Servicios para la migración de medidores entre bases de datos.
Contiene la lógica de negocio para transferir datos de una BD a otra.
"""
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from django.db import transaction
from .models import MedidorOrigen, MedidorDestino, RegistroMigracion

logger = logging.getLogger(__name__)


class MigracionService:
    """
    Servicio principal para manejar la migración de medidores.
    """

    def __init__(self):
        self.registros_procesados = 0
        self.registros_exitosos = 0
        self.registros_fallidos = 0

    def obtener_medidores_origen(self, filtros: Optional[Dict[str, Any]] = None) -> List[MedidorOrigen]:
        """
        Obtiene medidores de la base de datos de origen.
        
        Args:
            filtros: Diccionario con filtros para la consulta
            
        Returns:
            Lista de objetos MedidorOrigen
        """
        queryset = MedidorOrigen.objects.using('source_db').all()
        
        if filtros:
            queryset = queryset.filter(**filtros)
            
        return list(queryset)

    def migrar_medidor(self, medidor_origen: MedidorOrigen) -> tuple[bool, Optional[str]]:
        """
        Migra un medidor individual desde la BD de origen a la de destino.
        
        Args:
            medidor_origen: Instancia de MedidorOrigen a migrar
            
        Returns:
            Tupla (éxito: bool, mensaje_error: Optional[str])
        """
        try:
            inicio = datetime.now()
            
            # Verificar si el medidor ya existe en destino
            existe = MedidorDestino.objects.using('target_db').filter(
                numero_medidor=medidor_origen.numero_medidor
            ).exists()
            
            if existe:
                logger.warning(f"El medidor {medidor_origen.numero_medidor} ya existe en destino")
                # Opcional: actualizar en lugar de saltar
                medidor_destino = MedidorDestino.objects.using('target_db').get(
                    numero_medidor=medidor_origen.numero_medidor
                )
                actualizado = self._actualizar_medidor(medidor_destino, medidor_origen)
                accion = 'actualizado' if actualizado else 'sin cambios'
            else:
                # Crear nuevo medidor en destino
                medidor_destino = self._crear_medidor_destino(medidor_origen)
                medidor_destino.save(using='target_db')
                accion = 'creado'
            
            # Registrar la migración exitosa
            duracion = (datetime.now() - inicio).total_seconds()
            self._registrar_migracion(
                medidor_origen.numero_medidor,
                'exito',
                None,
                medidor_origen,
                duracion
            )
            
            self.registros_exitosos += 1
            logger.info(f"Medidor {medidor_origen.numero_medidor} {accion} exitosamente")
            return True, None
            
        except Exception as e:
            error_msg = f"Error al migrar medidor {medidor_origen.numero_medidor}: {str(e)}"
            logger.error(error_msg)
            
            # Registrar el error
            self._registrar_migracion(
                medidor_origen.numero_medidor,
                'error',
                error_msg,
                medidor_origen,
                0
            )
            
            self.registros_fallidos += 1
            return False, error_msg

    def _crear_medidor_destino(self, medidor_origen: MedidorOrigen) -> MedidorDestino:
        """
        Crea una instancia de MedidorDestino a partir de un MedidorOrigen.
        """
        return MedidorDestino(
            numero_medidor=medidor_origen.numero_medidor,
            nombre_cliente=medidor_origen.nombre_cliente,
            direccion=medidor_origen.direccion,
            tipo_medidor=medidor_origen.tipo_medidor,
            estado=medidor_origen.estado,
            fecha_instalacion=medidor_origen.fecha_instalacion,
            lectura_actual=medidor_origen.lectura_actual,
        )

    def _actualizar_medidor(self, medidor_destino: MedidorDestino, medidor_origen: MedidorOrigen) -> bool:
        """
        Actualiza un medidor existente en destino con datos de origen.
        
        Returns:
            True si hubo cambios, False si no
        """
        cambios = False
        
        campos = ['nombre_cliente', 'direccion', 'tipo_medidor', 'estado', 
                  'fecha_instalacion', 'lectura_actual']
        
        for campo in campos:
            valor_origen = getattr(medidor_origen, campo)
            valor_destino = getattr(medidor_destino, campo)
            
            if valor_origen != valor_destino:
                setattr(medidor_destino, campo, valor_origen)
                cambios = True
        
        if cambios:
            medidor_destino.save(using='target_db')
            
        return cambios

    def _registrar_migracion(self, numero_medidor: str, estado: str, 
                            mensaje_error: Optional[str], medidor_origen: MedidorOrigen,
                            duracion: float):
        """
        Registra el resultado de una migración en la BD default.
        """
        try:
            RegistroMigracion.objects.create(
                numero_medidor=numero_medidor,
                estado_migracion=estado,
                mensaje_error=mensaje_error,
                datos_migrados={
                    'nombre_cliente': medidor_origen.nombre_cliente,
                    'tipo_medidor': medidor_origen.tipo_medidor,
                    'estado': medidor_origen.estado,
                },
                duracion_segundos=duracion
            )
        except Exception as e:
            logger.error(f"Error al registrar migración: {str(e)}")

    def migrar_lote(self, medidores: List[MedidorOrigen], 
                    batch_size: int = 100) -> Dict[str, Any]:
        """
        Migra un lote de medidores en bloques.
        
        Args:
            medidores: Lista de medidores a migrar
            batch_size: Tamaño del lote para procesar
            
        Returns:
            Diccionario con estadísticas de la migración
        """
        total = len(medidores)
        self.registros_procesados = 0
        self.registros_exitosos = 0
        self.registros_fallidos = 0
        
        logger.info(f"Iniciando migración de {total} medidores")
        inicio_total = datetime.now()
        
        for i in range(0, total, batch_size):
            lote = medidores[i:i + batch_size]
            logger.info(f"Procesando lote {i//batch_size + 1} ({len(lote)} medidores)")
            
            for medidor in lote:
                self.migrar_medidor(medidor)
                self.registros_procesados += 1
                
                # Log de progreso cada 10 registros
                if self.registros_procesados % 10 == 0:
                    logger.info(f"Progreso: {self.registros_procesados}/{total}")
        
        duracion_total = (datetime.now() - inicio_total).total_seconds()
        
        resultado = {
            'total': total,
            'exitosos': self.registros_exitosos,
            'fallidos': self.registros_fallidos,
            'duracion_segundos': duracion_total,
            'promedio_por_registro': duracion_total / total if total > 0 else 0
        }
        
        logger.info(f"Migración completada: {resultado}")
        return resultado

    def obtener_estadisticas(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas de las migraciones realizadas.
        """
        total_migraciones = RegistroMigracion.objects.count()
        exitosas = RegistroMigracion.objects.filter(estado_migracion='exito').count()
        fallidas = RegistroMigracion.objects.filter(estado_migracion='error').count()
        
        return {
            'total_migraciones': total_migraciones,
            'exitosas': exitosas,
            'fallidas': fallidas,
            'tasa_exito': (exitosas / total_migraciones * 100) if total_migraciones > 0 else 0
        }
