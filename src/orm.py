from sqlalchemy import Table, MetaData, Column, String, Float, Date, ForeignKey, Integer
from sqlalchemy.orm import registry, relationship, composite
from src import model

# MetaData recolectará los esquemas de nuestras tablas físicas
metadata = MetaData()

# El Registry gestiona los mapeos imperativos (Data Mapper Pattern)
mapper_registry = registry()

# =====================================================================
# DEFINICIÓN DE TABLAS FÍSICAS (Esquema Relacional Puro de Base de Datos)
# =====================================================================

tipos_habitacion = Table(
    "tipos_habitacion", metadata,
    Column("codigo", String(50), primary_key=True),
    Column("nombre", String(100)),
    Column("monto_base", Float),
    Column("porcentaje_impuesto", Float)
)

habitaciones = Table(
    "habitaciones", metadata,
    Column("numero", String(50), primary_key=True),
    Column("tipo_codigo", String(50), ForeignKey("tipos_habitacion.codigo")),
    Column("eta_mantenimiento", Date, nullable=True)
)

lineas_ocupacion = Table(
    "lineas_ocupacion", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("id_reserva", String(50)),
    Column("habitacion_numero", String(50), ForeignKey("habitaciones.numero")),
    Column("tipo_codigo", String(50), ForeignKey("tipos_habitacion.codigo")),
    Column("check_in", Date),
    Column("check_out", Date),
    Column("precio_monto_base", Float),
    Column("precio_porcentaje_impuesto", Float)
)

# =====================================================================
# MAPEO IMPERATIVO (La magia de la Inversión de Dependencias)
# =====================================================================

def start_mappers():
    """
    Vincula las tablas SQL con las clases puras de Python.
    Al ejecutarse, SQLAlchemy aprende cómo inyectar datos en las propiedades
    del objeto de dominio sin que las clases de 'model.py' sepan qué es SQL.
    """
    # Verificación de seguridad para evitar re-mapeos accidentales en entorno de pruebas
    if model.TipoHabitacion in mapper_registry.mappers:
        return
        
    # 1. MAPEO DE TIPO HABITACIÓN
    mapper_registry.map_imperatively(
        model.TipoHabitacion,
        tipos_habitacion,
        properties={
            # COMPOSITE: Une dos columnas planas de la BD y construye el Value Object 'Precio'
            "tarifa_sugerida": composite(
                model.Precio, 
                tipos_habitacion.c.monto_base, 
                tipos_habitacion.c.porcentaje_impuesto
            )
        }
    )

    # 2. MAPEO DE LÍNEA OCUPACIÓN
    mapper_registry.map_imperatively(
        model.LineaOcupacion,
        lineas_ocupacion,
        properties={
            # Construye el Value Object 'RangoFechas' a partir de columnas planas de fechas
            "rango": composite(
                model.RangoFechas, 
                lineas_ocupacion.c.check_in, 
                lineas_ocupacion.c.check_out
            ),
            "precio_noche": composite(
                model.Precio, 
                lineas_ocupacion.c.precio_monto_base, 
                lineas_ocupacion.c.precio_porcentaje_impuesto
            ),
            "tipo_habitacion": relationship(model.TipoHabitacion)
        }
    )

    # 3. MAPEO DE LA ENTIDAD RAÍZ (Habitacion)
    mapper_registry.map_imperatively(
        model.Habitacion,
        habitaciones,
        properties={
            "tipo": relationship(model.TipoHabitacion),
            # CRÍTICO: Mapeamos la tabla relacional directo al atributo PRIVADO '_asignaciones'.
            # 'collection_class=set' le ordena a SQLAlchemy romper el estándar de usar listas 
            # y en su lugar inyectar un conjunto nativo set() para preservar el comportamiento del Cap 1.
            "_asignaciones": relationship(
                model.LineaOcupacion,
                collection_class=set,
                cascade="all, delete-orphan" # Si borramos una habitación, limpia sus líneas asociadas
            )
        }
    )