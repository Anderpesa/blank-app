# 📘 Guía de Adaptación del Código del Notebook

Este documento explica cómo adaptar el código de tu Jupyter Notebook al proyecto Django.

## 🔍 Pasos para Adaptar el Código

### 1. Analizar el Notebook

Primero, identifica las siguientes secciones en tu notebook:

- **Conexiones a BD**: Credenciales y configuración de conexión
- **Modelos/Estructura**: Qué campos tienen tus medidores
- **Lógica de lectura**: Cómo se leen los datos de origen
- **Transformaciones**: Qué cambios se aplican a los datos
- **Lógica de escritura**: Cómo se insertan en destino
- **Manejo de errores**: Qué validaciones se hacen

### 2. Configurar las Conexiones (archivo .env)

Si en tu notebook tienes algo como:

```python
# Notebook
conn_origen = psycopg2.connect(
    host='192.168.1.100',
    database='medidores_antiguos',
    user='admin',
    password='secreto123'
)
```

Tradúcelo a `.env`:

```env
SOURCE_DB_ENGINE=django.db.backends.postgresql
SOURCE_DB_NAME=medidores_antiguos
SOURCE_DB_USER=admin
SOURCE_DB_PASSWORD=secreto123
SOURCE_DB_HOST=192.168.1.100
SOURCE_DB_PORT=5432
```

### 3. Adaptar los Modelos

#### Desde SQL/Pandas

Si en tu notebook tienes:

```python
# Notebook
df = pd.read_sql("""
    SELECT 
        numero_serie,
        cliente_nombre,
        direccion_completa,
        tipo,
        estado_actual,
        fecha_inst,
        lectura
    FROM tbl_medidores
""", conn_origen)
```

Crea el modelo en `migracion_medidores/models.py`:

```python
class MedidorOrigen(models.Model):
    _database_origin = 'source'
    
    numero_serie = models.CharField(max_length=100, db_column='numero_serie')
    cliente_nombre = models.CharField(max_length=255, db_column='cliente_nombre')
    direccion_completa = models.TextField(db_column='direccion_completa')
    tipo = models.CharField(max_length=50, db_column='tipo')
    estado_actual = models.CharField(max_length=50, db_column='estado_actual')
    fecha_inst = models.DateField(db_column='fecha_inst')
    lectura = models.DecimalField(max_digits=10, decimal_places=2, db_column='lectura')
    
    class Meta:
        db_table = 'tbl_medidores'  # Nombre EXACTO de la tabla
        managed = False
```

**Importante**: 
- Usa `db_column` si los nombres de columnas en la BD son diferentes a los nombres de los campos
- `managed = False` indica que Django no debe crear/modificar esta tabla
- El nombre en `db_table` debe coincidir exactamente con el nombre real de la tabla

### 4. Migrar la Lógica de Transformación

Si en tu notebook tienes transformaciones:

```python
# Notebook
def procesar_medidor(row):
    # Normalizar nombre
    nombre = row['cliente_nombre'].strip().upper()
    
    # Calcular categoría
    if row['lectura'] > 1000:
        categoria = 'ALTO'
    elif row['lectura'] > 500:
        categoria = 'MEDIO'
    else:
        categoria = 'BAJO'
    
    return {
        'numero': row['numero_serie'],
        'nombre': nombre,
        'categoria': categoria,
        ...
    }
```

Agrégala al servicio en `migracion_medidores/services.py`:

```python
def _crear_medidor_destino(self, medidor_origen: MedidorOrigen) -> MedidorDestino:
    # Normalizar nombre
    nombre = medidor_origen.cliente_nombre.strip().upper()
    
    # Calcular categoría
    if medidor_origen.lectura > 1000:
        categoria = 'ALTO'
    elif medidor_origen.lectura > 500:
        categoria = 'MEDIO'
    else:
        categoria = 'BAJO'
    
    return MedidorDestino(
        numero_medidor=medidor_origen.numero_serie,
        nombre_cliente=nombre,
        categoria=categoria,
        direccion=medidor_origen.direccion_completa,
        tipo_medidor=medidor_origen.tipo,
        estado=medidor_origen.estado_actual,
        fecha_instalacion=medidor_origen.fecha_inst,
        lectura_actual=medidor_origen.lectura,
    )
```

### 5. Adaptar Filtros y Validaciones

Si en tu notebook filtras datos:

```python
# Notebook
df = df[df['estado_actual'] == 'ACTIVO']
df = df[df['fecha_inst'] >= '2020-01-01']
df = df[df['lectura'].notna()]
```

Usa QuerySets de Django en `services.py`:

```python
def obtener_medidores_origen(self, filtros: Optional[Dict[str, Any]] = None) -> List[MedidorOrigen]:
    queryset = MedidorOrigen.objects.using('source_db').filter(
        estado_actual='ACTIVO',
        fecha_inst__gte='2020-01-01',
        lectura__isnull=False
    )
    
    if filtros:
        queryset = queryset.filter(**filtros)
    
    return list(queryset)
```

### 6. Manejo de Errores

Si en tu notebook tienes:

```python
# Notebook
try:
    cursor.execute("INSERT INTO ...")
    conn.commit()
except Exception as e:
    print(f"Error: {e}")
    conn.rollback()
    errores.append({'medidor': numero, 'error': str(e)})
```

En Django ya está manejado en `services.py`:

```python
def migrar_medidor(self, medidor_origen: MedidorOrigen) -> tuple[bool, Optional[str]]:
    try:
        # ... lógica de migración ...
        return True, None
    except Exception as e:
        error_msg = f"Error al migrar medidor {medidor_origen.numero_medidor}: {str(e)}"
        logger.error(error_msg)
        self._registrar_migracion(
            medidor_origen.numero_medidor,
            'error',
            error_msg,
            medidor_origen,
            0
        )
        return False, error_msg
```

## 🔄 Ejemplo Completo de Migración

### Código Original del Notebook

```python
import pandas as pd
import psycopg2
from datetime import datetime

# Conectar a BD origen
conn_src = psycopg2.connect(host='localhost', database='old_db', user='user', password='pass')

# Leer datos
df = pd.read_sql("""
    SELECT id_medidor, nombre, consumo, fecha
    FROM medidores
    WHERE estado = 'activo'
""", conn_src)

# Transformar
df['nombre_upper'] = df['nombre'].str.upper()
df['categoria'] = df['consumo'].apply(lambda x: 'ALTO' if x > 100 else 'BAJO')

# Conectar a BD destino
conn_dst = psycopg2.connect(host='localhost', database='new_db', user='user', password='pass')
cursor = conn_dst.cursor()

# Insertar
for idx, row in df.iterrows():
    cursor.execute("""
        INSERT INTO medidores_nuevos (codigo, cliente, categoria, fecha_reg)
        VALUES (%s, %s, %s, %s)
    """, (row['id_medidor'], row['nombre_upper'], row['categoria'], row['fecha']))

conn_dst.commit()
```

### Código Adaptado en Django

**1. Configurar .env:**
```env
SOURCE_DB_HOST=localhost
SOURCE_DB_NAME=old_db
TARGET_DB_NAME=new_db
```

**2. Crear modelos (models.py):**
```python
class MedidorOrigen(models.Model):
    _database_origin = 'source'
    id_medidor = models.CharField(max_length=50, primary_key=True)
    nombre = models.CharField(max_length=200)
    consumo = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateField()
    estado = models.CharField(max_length=20)
    
    class Meta:
        db_table = 'medidores'
        managed = False

class MedidorDestino(models.Model):
    _database_origin = 'target'
    codigo = models.CharField(max_length=50, primary_key=True)
    cliente = models.CharField(max_length=200)
    categoria = models.CharField(max_length=20)
    fecha_reg = models.DateField()
    
    class Meta:
        db_table = 'medidores_nuevos'
        managed = False
```

**3. Adaptar lógica (services.py):**
```python
def obtener_medidores_origen(self, filtros=None):
    return list(MedidorOrigen.objects.using('source_db').filter(estado='activo'))

def _crear_medidor_destino(self, medidor_origen):
    # Transformaciones
    nombre_upper = medidor_origen.nombre.upper()
    categoria = 'ALTO' if medidor_origen.consumo > 100 else 'BAJO'
    
    return MedidorDestino(
        codigo=medidor_origen.id_medidor,
        cliente=nombre_upper,
        categoria=categoria,
        fecha_reg=medidor_origen.fecha
    )
```

**4. Ejecutar:**
```bash
python3 manage.py migrar_medidores
```

## 📋 Checklist de Adaptación

- [ ] Extraer credenciales del notebook → archivo `.env`
- [ ] Identificar estructura de tablas → crear modelos
- [ ] Copiar transformaciones de datos → `_crear_medidor_destino()`
- [ ] Adaptar filtros → `obtener_medidores_origen()`
- [ ] Validar nombres de tablas y columnas
- [ ] Probar con `--dry-run`
- [ ] Ejecutar con `--limite 10` para probar
- [ ] Ejecutar migración completa

## 🆘 Problemas Comunes

### Error: "relation does not exist"
- Verifica el nombre exacto de la tabla en `Meta.db_table`
- Usa el mismo case (mayúsculas/minúsculas) que la BD

### Error: "column does not exist"
- Usa `db_column` para mapear nombres diferentes
- Verifica los nombres con: `\d nombre_tabla` en psql

### Los datos no se transforman correctamente
- Revisa `_crear_medidor_destino()` en services.py
- Agrega prints/logs para debug

### Conexión rechazada
- Verifica las credenciales en `.env`
- Asegura que la BD acepta conexiones remotas
- Revisa el firewall y pg_hba.conf (PostgreSQL)

## 💡 Tips

1. **Usa nombres consistentes**: Si la tabla se llama `tbl_Medidores`, usa exactamente eso
2. **Prueba primero**: Siempre usa `--dry-run` y `--limite` antes de la migración completa
3. **Logs son tu amigo**: Revisa los logs para identificar errores
4. **Backup primero**: Haz backup de la BD destino antes de migrar
5. **Migración incremental**: Si son muchos registros, migra en lotes pequeños

## 📞 Siguiente Paso

Una vez que proporciones tu notebook, adaptaré este código específicamente a tu caso.
