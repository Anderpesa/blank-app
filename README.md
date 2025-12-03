# 🔄 Sistema de Migración de Medidores - Django

Sistema Django para migrar datos de medidores entre diferentes bases de datos con soporte para múltiples motores de BD.

## 📋 Características

- ✅ Soporte para múltiples bases de datos (PostgreSQL, MySQL, SQL Server)
- ✅ Migración por lotes con control de rendimiento
- ✅ Registro detallado de todas las operaciones
- ✅ Dashboard web para monitoreo
- ✅ API REST para integración
- ✅ Comandos de gestión desde terminal
- ✅ Panel de administración Django
- ✅ Manejo robusto de errores

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone <repository-url>
cd workspace
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configurar bases de datos

Copia el archivo de ejemplo y configura tus credenciales:

```bash
cp .env.example .env
```

Edita `.env` con tus configuraciones:

```env
# Base de datos de ORIGEN
SOURCE_DB_ENGINE=django.db.backends.postgresql
SOURCE_DB_NAME=mi_bd_origen
SOURCE_DB_USER=postgres
SOURCE_DB_PASSWORD=mi_password
SOURCE_DB_HOST=localhost
SOURCE_DB_PORT=5432

# Base de datos de DESTINO
TARGET_DB_ENGINE=django.db.backends.postgresql
TARGET_DB_NAME=mi_bd_destino
TARGET_DB_USER=postgres
TARGET_DB_PASSWORD=mi_password
TARGET_DB_HOST=localhost
TARGET_DB_PORT=5432
```

### 4. Ejecutar migraciones

```bash
python3 manage.py migrate
```

### 5. Crear superusuario (opcional)

```bash
python3 manage.py createsuperuser
```

## 📊 Uso

### Comando de Terminal

Migrar todos los medidores:

```bash
python3 manage.py migrar_medidores
```

Con opciones:

```bash
# Migrar en lotes de 50
python3 manage.py migrar_medidores --batch-size 50

# Migrar un medidor específico
python3 manage.py migrar_medidores --numero-medidor "MED-12345"

# Filtrar por tipo
python3 manage.py migrar_medidores --tipo "residencial"

# Modo simulación (no guarda cambios)
python3 manage.py migrar_medidores --dry-run

# Limitar cantidad (para pruebas)
python3 manage.py migrar_medidores --limite 10
```

### Dashboard Web

Ejecuta el servidor:

```bash
python3 manage.py runserver
```

Accede a:
- **Dashboard**: http://localhost:8000/migracion/
- **Admin**: http://localhost:8000/admin/
- **API Estadísticas**: http://localhost:8000/migracion/api/estadisticas/

### API REST

#### Obtener estadísticas

```bash
curl http://localhost:8000/migracion/api/estadisticas/
```

#### Iniciar migración

```bash
curl -X POST http://localhost:8000/migracion/api/iniciar-migracion/ \
  -d "batch_size=100" \
  -d "limite=50"
```

#### Obtener registros

```bash
curl http://localhost:8000/migracion/api/registros/?limite=20&estado=exito
```

## 📁 Estructura del Proyecto

```
workspace/
├── config/                      # Configuración del proyecto Django
│   ├── settings.py             # Configuración principal
│   ├── urls.py                 # URLs principales
│   └── wsgi.py
├── migracion_medidores/        # Aplicación principal
│   ├── management/
│   │   └── commands/
│   │       └── migrar_medidores.py  # Comando de migración
│   ├── templates/
│   │   └── migracion_medidores/
│   │       └── dashboard.html  # Template del dashboard
│   ├── admin.py                # Configuración del admin
│   ├── models.py               # Modelos de datos
│   ├── routers.py              # Router de bases de datos
│   ├── services.py             # Lógica de negocio
│   ├── urls.py                 # URLs de la app
│   └── views.py                # Vistas
├── manage.py                   # Gestor de Django
├── requirements.txt            # Dependencias
├── .env.example               # Ejemplo de configuración
└── README.md                  # Este archivo
```

## 🔧 Configuración Avanzada

### Adaptar los modelos a tu estructura

Edita `migracion_medidores/models.py` para que coincida con la estructura de tus tablas:

```python
class MedidorOrigen(models.Model):
    # Agrega/modifica campos según tu BD
    numero_serie = models.CharField(max_length=50)
    cliente_id = models.IntegerField()
    # ... más campos
    
    class Meta:
        db_table = 'tu_tabla_medidores'  # Nombre real de tu tabla
```

### Personalizar la lógica de migración

Edita `migracion_medidores/services.py` en el método `_crear_medidor_destino()`:

```python
def _crear_medidor_destino(self, medidor_origen):
    return MedidorDestino(
        # Mapea tus campos específicos
        campo_destino=medidor_origen.campo_origen,
        # Transforma datos si es necesario
        fecha_formateada=medidor_origen.fecha.strftime('%Y-%m-%d'),
    )
```

## 🗄️ Soporte de Bases de Datos

### PostgreSQL
```env
SOURCE_DB_ENGINE=django.db.backends.postgresql
```

### MySQL
```env
SOURCE_DB_ENGINE=django.db.backends.mysql
```

### SQL Server
```env
SOURCE_DB_ENGINE=mssql
# Requiere: pip install mssql-django
```

### SQLite (para pruebas)
```env
SOURCE_DB_ENGINE=django.db.backends.sqlite3
SOURCE_DB_NAME=/ruta/a/database.db
```

## 📝 Logging

Los logs se muestran en consola. Para guardarlos en archivo, agrega en `settings.py`:

```python
LOGGING = {
    'version': 1,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'migracion.log',
        },
    },
    'loggers': {
        'migracion_medidores': {
            'handlers': ['file'],
            'level': 'INFO',
        },
    },
}
```

## 🧪 Pruebas

Ejecutar con modo dry-run primero:

```bash
python3 manage.py migrar_medidores --dry-run --limite 10
```

Luego probar con un pequeño lote:

```bash
python3 manage.py migrar_medidores --limite 10
```

## 🆘 Solución de Problemas

### Error: "No module named 'psycopg2'"
```bash
pip install psycopg2-binary
```

### Error: "No se puede conectar a la base de datos"
- Verifica las credenciales en `.env`
- Asegúrate que el servidor de BD está corriendo
- Verifica los puertos y permisos de firewall

### Error: "Table doesn't exist"
- Verifica el nombre de la tabla en `Meta.db_table`
- Asegúrate que `managed = False` esté configurado

## 📄 Licencia

Ver archivo LICENSE

## 👥 Contribución

Este proyecto está basado en código de notebook de Jupyter y organizado en una estructura Django profesional.
