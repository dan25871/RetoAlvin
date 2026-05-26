from datetime import date
import pytest
from src.model import Precio, TipoHabitacion, RangoFechas, LineaOcupacion, Habitacion, OverbookingException

def test_cannot_create_invalid_date_range():
    with pytest.raises(ValueError):
        RangoFechas(date(2026, 6, 5), date(2026, 6, 1))

def test_overlap_detection():
    r1 = RangoFechas(date(2026, 6, 1), date(2026, 6, 5))
    r2 = RangoFechas(date(2026, 6, 3), date(2026, 6, 7))
    r3 = RangoFechas(date(2026, 6, 5), date(2026, 6, 10))
    
    assert r1.se_traslapa_con(r2) is True
    assert r1.se_traslapa_con(r3) is False

def test_room_booking_adds_allocation():
    precio = Precio(120.0)
    tipo = TipoHabitacion("STD", "Estándar", precio)
    habitacion = Habitacion("202", tipo)
    linea = LineaOcupacion("RES-100", tipo, RangoFechas(date(2026, 6, 1), date(2026, 6, 5)), precio)
    
    habitacion.reservar(linea)
    assert len(habitacion.asignaciones_confirmadas) == 1

def test_room_booking_raises_overbooking_exception():
    precio = Precio(120.0)
    tipo = TipoHabitacion("STD", "Estándar", precio)
    habitacion = Habitacion("202", tipo)
    l1 = LineaOcupacion("RES-100", tipo, RangoFechas(date(2026, 6, 1), date(2026, 6, 5)), precio)
    l2 = LineaOcupacion("RES-200", tipo, RangoFechas(date(2026, 6, 3), date(2026, 6, 7)), precio)
    
    habitacion.reservar(l1)
    with pytest.raises(OverbookingException):
        habitacion.reservar(l2)