from dataclasses import dataclass
from datetime import date
from typing import Optional

# =====================================================================
# EXCEPCIONES DE DOMINIO (Business Exceptions)
# =====================================================================
class OverbookingException(Exception):
    """
    Excepción semántica de negocio. 
    REGLA DE DISEÑO: No usamos excepciones genéricas (KeyError, ValueError) 
    para reglas críticas del negocio. Esto hace que el código hable el 
    idioma del hotel (Ubiquitous Language).
    """
    pass


# =====================================================================
# VALUE OBJECTS (Objetos de Valor - Inmutables)
# =====================================================================

@dataclass(frozen=True)
class Precio:
    """
    VALUE OBJECT: No tiene ID. Dos precios son iguales si sus montos son iguales.
    'frozen=True' garantiza inmutabilidad (no se puede hacer precio.monto_base = 5).
    """
    monto_base: float
    porcentaje_impuesto: float = 0.125

    def __post_init__(self):
        # Validación en el constructor: El objeto no puede nacer corrupto
        if self.monto_base < 0:
            raise ValueError("El monto base no puede ser negativo")

    @property
    def total_con_impuesto(self) -> float:
        # Lógica encapsulada: El cálculo matemático le pertenece al dato
        return self.monto_base * (1 + self.porcentaje_impuesto)


@dataclass(frozen=True)
class TipoHabitacion:
    """VALUE OBJECT: Define las características de una categoría de habitación."""
    codigo: str
    nombre: str
    tarifa_sugerida: Precio


@dataclass(frozen=True)
class RangoFechas:
    """VALUE OBJECT: Modela el comportamiento del tiempo en el hotel."""
    check_in: date
    check_out: date
    
    def __post_init__(self):
        # Garantiza la Invariante temporal básica de cualquier reserva
        if self.check_in >= self.check_out:
            raise ValueError("El check-out debe ser posterior al check-in.")

    def se_traslapa_con(self, otro: 'RangoFechas') -> bool:
        """
        Algoritmo de traslape encapsulado. 
        Evita que las funciones externas tengan que hacer ifs complejos con fechas.
        """
        return not (self.check_out <= otro.check_in or self.check_in >= otro.check_out)


@dataclass(frozen=True)
class LineaOcupacion:
    """
    VALUE OBJECT: Representa el espacio de tiempo reservado por un cliente.
    Contiene otros Value Objects dentro (Composición).
    """
    id_reserva: str
    tipo_habitacion: TipoHabitacion
    rango: RangoFechas
    precio_noche: Precio


# =====================================================================
# ENTITIES (Entidades - Poseen identidad única y son mutables)
# =====================================================================

class Habitacion:
    """
    ENTITY / AGGREGATE ROOT: Tiene una identidad única (numero).
    Su estado cambia con el tiempo (mutabilidad), pero sigue siendo la misma habitación.
    No se usa @dataclass para evitar que se autogeneren comparadores basados en atributos vacíos.
    """
    def __init__(self, numero: str, tipo: TipoHabitacion, eta_mantenimiento: Optional[date] = None):
        self.numero = numero  # IDENTIDAD ÚNICA de la entidad
        self.tipo = tipo
        self.eta_mantenimiento = eta_mantenimiento
        
        # ENCAPSULAMIENTO ESTRICTO: Usamos un conjunto (_) privado.
        # Nadie desde fuera puede hacer `habitacion._asignaciones.add()` saltándose las reglas.
        self._asignaciones: set[LineaOcupacion] = set()

    def __eq__(self, other):
        # Dos entidades son iguales ÚNICAMENTE si su identificador coincide
        if not isinstance(other, Habitacion):
            return False
        return self.numero == other.numero

    def __hash__(self):
        # Al redefinir __eq__, necesitamos definir __hash__ basado en la identidad
        # para que Python pueda indexarlo eficientemente en estructuras tipo set()
        return hash(self.numero)

    @property
    def asignaciones_confirmadas(self) -> tuple[LineaOcupacion, ...]:
        # MOLDEADO DEFENSIVO: Retornamos una tupla (inmutable).
        # Si el código externo intenta alterar la lista, Python lanzará un error.
        return tuple(self._asignaciones)
        
    def reservar(self, linea: LineaOcupacion):
        """
        REGLA DE NEGOCIO (INVARIANTE CONTROLADA):
        La habitación es la única responsable absoluta de validar que no existan
        dos reservas cruzadas en la misma fecha antes de alterar su estado interno.
        """
        if any(linea.rango.se_traslapa_con(existente.rango) for existente in self._asignaciones):
            raise OverbookingException(f"La habitación {self.numero} ya está ocupada en ese rango de fechas.")
        
        # Si pasa la validación de la invariante, muta el estado de forma segura
        self._asignaciones.add(linea)