import asyncio

import pytest
from fakes import ClienteFake

from pluviales.ma01 import MA01, ErrorConfiguracion


def run(c):
    return asyncio.run(c)


def test_modelo_corta_en_nul():
    assert run(MA01(ClienteFake(), 32).modelo()) == "MA01-XACX0440"


def test_leer_ai_ma():
    f = ClienteFake()
    f.inputs.update({0x64: 12000, 0x65: 4000, 0x66: 0, 0x67: 20000})
    assert run(MA01(f, 32).leer_ai_ma()) == [12.0, 4.0, 0.0, 20.0]


def test_leer_reles():
    f = ClienteFake()
    f.coils[2] = True
    assert run(MA01(f, 32).leer_reles()) == [False, False, True, False]


def test_rele_no_toca_otros():
    f = ClienteFake()
    run(MA01(f, 32).rele(1, True))
    assert [f.coils[i] for i in range(4)] == [False, True, False, False]
    assert f.escrituras == [(5, 1, 0xFF00)]


def test_configurar_escribe_y_relee():
    f = ClienteFake()
    f.holdings[0x0578] = 1          # alguien dejó DO1 en modo pulso
    f.coils[0x64] = True            # y encendido al arrancar
    run(MA01(f, 32).configurar(0))
    assert f.holdings[0x0578] == 0 and f.coils[0x64] is False and f.holdings[0x04B2] == 0
    assert {d for _, d, _ in f.escrituras} <= {0x0578, 0x64, 0x04B2}
    assert run(MA01(f, 32).configuracion_ok(0))


def test_configurar_detecta_escritura_ignorada():
    f = ClienteFake()
    f.holdings[0x0579] = 1
    f.ignorar.add(0x0579)
    with pytest.raises(ErrorConfiguracion):
        run(MA01(f, 32).configurar(1))


def test_configuracion_ok_falso_si_pulso():
    f = ClienteFake()
    f.holdings[0x04B2] = 0
    f.holdings[0x057A] = 1
    assert run(MA01(f, 32).configuracion_ok(2)) is False
