"""Corriente de un sensor 4-20 mA → magnitud, y detección de avería."""

MA_MIN, MA_MAX = 3.5, 21.0


def ma_a_valor(ma: float, v4: float, v20: float) -> float:
    return v4 + (ma - 4) * (v20 - v4) / 16


def sensor_averiado(ma: float) -> bool:
    """Menos de 3,5 mA: cable cortado o sin alimentación. Más de 21 mA: señal fuera de rango."""
    return ma < MA_MIN or ma > MA_MAX
