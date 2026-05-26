import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, clear_mappers
from src import orm

@pytest.fixture
def in_memory_db():
    """
    Fixture: Configura una base de datos SQLite efímera en la memoria RAM.
    Garantiza que cada prueba comience con tablas totalmente vacías y limpias.
    """
    engine = create_engine("sqlite:///:memory:")
    orm.metadata.create_all(engine)
    return engine

@pytest.fixture
def session(in_memory_db):
    """
    Fixture: Provee un canal transaccional (Session) para interactuar en las pruebas.
    Implementa el patrón Setup / Teardown usando yield.
    """
    # SETUP: Ejecuta el mapeo imperativo antes de que inicie la prueba de integración
    orm.start_mappers()
    Session = sessionmaker(bind=in_memory_db)
    session = Session()
    
    yield session  # Aquí se ejecuta la prueba unitaria que llame a esta fixture
    
    # TEARDOWN: Ocurre inmediatamente al finalizar la prueba, pase o falle
    session.close()
    clear_mappers()  # Deshace los mapeos imperativos para dejar la memoria limpia a la siguiente prueba