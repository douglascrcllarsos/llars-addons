import json

import pytest

from pluviales import escala
from pluviales.ajustes import Ajustes
from pluviales.instalacion import Instalacion


def test_instalacion_por_defecto():
    i = Instalacion()
    assert (i.origen, i.puerto, i.direccion, i.rele) == ("simulador", 502, 32, 1)
    assert (i.ai_nivel, i.nivel_4ma, i.nivel_20ma) == (1, 0, 250)
    assert (i.ai_presion, i.presion_4ma, i.presion_20ma) == (2, 0, 10)
    assert i.validar() is None


@pytest.mark.parametrize("cambio", [
    {"ai_nivel": 2, "ai_presion": 2},
    {"nivel_4ma": 100, "nivel_20ma": 100},
    {"rele": 5}, {"ai_nivel": 0}, {"origen": "x"}, {"direccion": 0}, {"puerto": 70000},
    {"origen": "real", "host": ""},
])
def test_instalacion_rechaza(cambio):
    assert Instalacion(**cambio).validar()


def test_instalacion_guardar_cargar(tmp_path):
    ruta = tmp_path / "instalacion.json"
    Instalacion(origen="real", host="10.0.0.5", nivel_20ma=300).guardar(ruta)
    i = Instalacion.cargar(ruta)
    assert (i.origen, i.host, i.nivel_20ma) == ("real", "10.0.0.5", 300)


def test_instalacion_corrupta_da_defecto(tmp_path):
    ruta = tmp_path / "instalacion.json"
    ruta.write_text("{no es json")
    assert Instalacion.cargar(ruta) == Instalacion()
    ruta.write_text(json.dumps({"rele": 9}))      # inválida → por defecto
    assert Instalacion.cargar(ruta) == Instalacion()


def test_ajustes_por_defecto():
    a = Ajustes()
    assert a.modo == "apagado"
    assert (a.presion_arranque, a.presion_paro, a.nivel_minimo, a.nivel_rearme) == (2.0, 3.0, 30, 50)
    assert (a.marcha_min_s, a.paro_min_s, a.retardo_paro_s) == (15, 5, 10)
    assert a.validar() is None


@pytest.mark.parametrize("cambio", [
    {"presion_arranque": 3.0, "presion_paro": 3.0},
    {"nivel_minimo": 50, "nivel_rearme": 40},
    {"modo": "manual"}, {"marcha_min_s": 601}, {"paro_min_s": -1}, {"presion_arranque": -0.1},
    {"retardo_paro_s": 601}, {"retardo_paro_s": -1},
])
def test_ajustes_rechaza_invertidos(cambio):
    assert Ajustes(**cambio).validar()


def test_ajustes_cambiar_valida(tmp_path):
    a = Ajustes()
    nuevo, error = a.cambiar({"presion_paro": "3,5", "modo": "automatico"})
    assert error is None and nuevo.presion_paro == 3.5 and nuevo.modo == "automatico"
    _, error = a.cambiar({"presion_arranque": 4})
    assert "arranque" in error
    _, error = a.cambiar({"presion_paro": "abc"})
    assert error
    _, error = a.cambiar({"desconocido": 1})
    assert error


def test_ajustes_guardar_cargar(tmp_path):
    ruta = tmp_path / "ajustes.json"
    Ajustes(modo="automatico", nivel_minimo=40, nivel_rearme=60).guardar(ruta)
    assert Ajustes.cargar(ruta) == Ajustes(modo="automatico", nivel_minimo=40, nivel_rearme=60)
    assert Ajustes.cargar(tmp_path / "no_existe.json") == Ajustes()


def test_escala():
    assert escala.ma_a_valor(12, 0, 10) == 5.0
    assert escala.ma_a_valor(4, 0, 250) == 0
    assert escala.ma_a_valor(20, 0, 250) == 250
    assert escala.sensor_averiado(3.49) and escala.sensor_averiado(21.01)
    assert not escala.sensor_averiado(3.5) and not escala.sensor_averiado(21)
