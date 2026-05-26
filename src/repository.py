from abc import ABC, abstractmethod
from src import model

# =====================================================================
# INTERFAZ ABSTRACTA (El Contrato)
# =====================================================================
class AbstractRepository(ABC):
    """
    CONTRATO ARQUITECTÓNICO: Define el QUÉ, pero no el CÓMO.
    Pertenece conceptualmente al Dominio. Cualquier mecanismo de persistencia
    debe cumplir estrictamente con esta firma.
    """
    @abstractmethod
    def add(self, habitacion: model.Habitacion) -> None:
        """Introduce una entidad completa al repositorio."""
        raise NotImplementedError

    @abstractmethod
    def get(self, numero: str) -> model.Habitacion:
        """Recupera la entidad rica basándose en su identificador único."""
        raise NotImplementedError


# =====================================================================
# REPOSITORIO FALSO (Para Pruebas de Software de Alta Velocidad)
# =====================================================================
class FakeRepository(AbstractRepository):
    """
    FAKE REPOSITORY: Cumple el contrato usando estructuras nativas de Python.
    Crucial para pruebas de lógica de negocio del software que no necesitan SQL,
    reduciendo los tiempos de ejecución de las pruebas a milisegundos.
    """
    def __init__(self, habitaciones: list[model.Habitacion]):
        self._habitaciones = set(habitaciones)

    def add(self, habitacion: model.Habitacion) -> None:
        self._habitaciones.add(habitacion)

    def get(self, numero: str) -> model.Habitacion:
        try:
            return next(h for h in self._habitaciones if h.numero == numero)
        except StopIteration:
            raise KeyError(f"Habitación {numero} no encontrada en infraestructura simulada.")


# =====================================================================
# REPOSITORIO REAL (Infraestructura de Producción)
# =====================================================================
class SqlAlchemyRepository(AbstractRepository):
    """
    REPOSITORY IMPLEMENTATION: interactúa con SQLAlchemy real de producción.
    No contiene lógica de negocio, es un simple pasamanos de datos relacionales.
    """
    def __init__(self, session):
        # Recibe la sesión activa inyectada (Dependency Injection)
        self.session = session

    def add(self, habitacion: model.Habitacion) -> None:
        # Añade el agregado completo. Gracias al mapeo imperativo, 
        # SQLAlchemy guardará en cascada tanto la habitación como sus reservas internas.
        self.session.add(habitacion)

    def get(self, numero: str) -> model.Habitacion:
        # Realiza la consulta relacional e hidrata el objeto rico automáticamente
        return self.session.query(model.Habitacion).filter_by(numero=numero).first()