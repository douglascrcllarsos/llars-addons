import asyncio

import pytest

from pluviales.cliente import ErrorConexion
from pluviales.instalacion import Instalacion
from pluviales.simulador import MA01Simulado


def run(c):
    return asyncio.run(c)


def test_misma_interfaz_que_el_ma01():
    s = MA01Simulado(Instalacion())
    assert run(s.modelo()).startswith("MA01-")
    run(s.configurar(0))
    assert run(s.configuracion_ok(0))
    assert len(run(s.leer_ai_ma())) == 4 and len(run(s.leer_reles())) == 4


def test_corriente_segun_rango_y_entrada():
    s = MA01Simulado(Instalacion(ai_nivel=3, ai_presion=1))
    s.nivel, s.presion = 125.0, 5.0            # mitad del rango 0-250 cm y 0-10 bar
    ma = run(s.leer_ai_ma())
    assert ma[2] == pytest.approx(12.0) and ma[0] == pytest.approx(12.0) and ma[1] == 0 and ma[3] == 0


def test_bomba_sube_presion_y_vacia_deposito():
    s = MA01Simulado(Instalacion())
    s.grifos = 0
    p0, n0 = s.presion, s.nivel
    run(s.rele(0, True))
    s.avanzar(10)
    assert s.presion > p0 and s.nivel < n0


def test_grifos_bajan_presion_y_lluvia_llena():
    s = MA01Simulado(Instalacion())
    s.grifos, s.lluvia = 100, 100
    p0, n0 = s.presion, s.nivel
    s.avanzar(10)
    assert s.presion < p0 and s.nivel > n0


def test_limites():
    s = MA01Simulado(Instalacion())
    s.grifos = 100
    s.avanzar(1000)
    assert s.presion == 0
    s.vaciar()
    run(s.rele(0, True)); s.grifos = 0
    s.avanzar(10000)
    assert s.nivel >= 0 and s.presion <= 6


def test_averias_dan_0_mA():
    s = MA01Simulado(Instalacion())
    s.averia_nivel = s.averia_presion = True
    assert run(s.leer_ai_ma())[:2] == [0.0, 0.0]


def test_sin_comunicacion_y_sin_corriente():
    s = MA01Simulado(Instalacion())
    run(s.rele(0, True))
    s.sin_comunicacion = True
    with pytest.raises(ErrorConexion):
        run(s.leer_reles())
    s.sin_comunicacion = False
    assert run(s.leer_reles())[0] is True
    s.sin_corriente = True
    with pytest.raises(ErrorConexion):
        run(s.rele(0, True))
    s.sin_corriente = False
    assert run(s.leer_reles())[0] is False       # al volver la corriente arranca apagado


def test_vaciar():
    s = MA01Simulado(Instalacion())
    s.vaciar()
    assert s.nivel < 30


def test_velocidad_por_defecto_x1():
    """A ×5 la marcha mínima de 20 s duraba 4 s de reloj y parecía no respetarse (Douglas, 26/11)."""
    assert MA01Simulado(Instalacion()).velocidad == 1
