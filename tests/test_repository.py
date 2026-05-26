from datetime import date
from src import model, repository

def test_repository_can_save_and_retrieve_a_room_with_reservations(session):
    precio_estandar = model.Precio(monto_base=100.0, porcentaje_impuesto=0.12)
    tipo_suite = model.TipoHabitacion(codigo="STE", nombre="Suite Presidencial", tarifa_sugerida=precio_estandar)
    habitacion = model.Habitacion(numero="101", tipo=tipo_suite)
    
    rango_reserva = model.RangoFechas(check_in=date(2026, 6, 1), check_out=date(2026, 6, 5))
    linea_reserva = model.LineaOcupacion(
        id_reserva="RES-999", 
        tipo_habitacion=tipo_suite, 
        rango=rango_reserva, 
        precio_noche=precio_estandar
    )
    habitacion.reservar(linea_reserva)

    # Probamos el guardado
    repo = repository.SqlAlchemyRepository(session)
    repo.add(habitacion)
    session.commit()
    
    # Limpiamos la caché para obligar a leer de la BD real
    session.expunge_all()

    # Probamos la recuperación
    habitacion_recuperada = repo.get("101")

    assert habitacion_recuperada.numero == "101"
    assert habitacion_recuperada.tipo.nombre == "Suite Presidencial"
    assert len(habitacion_recuperada.asignaciones_confirmadas) == 1