import xml.etree.ElementTree as ET

import pytest

from pluviales.esquema import svg

VISTA = dict(t=12.3, nivel=182.0, ma_nivel=15.6, presion=2.4, ma_presion=7.84, rele=True, bombea=True,
             modo="automatico", estado="marcha", averia_nivel=False, averia_presion=False, conectado=True,
             simulador=True, arranque=2.0, paro=3.0, minimo=30, rearme=50, nivel_max=250, hace_s=1,
             ai_nivel=1, ai_presion=2)


@pytest.mark.parametrize("g", ["ancho", "vertical"])
def test_xml_valido_y_ligero(g):
    s = svg(VISTA, g)
    ET.fromstring(s)
    assert len(s.encode()) < 60_000


def test_textos():
    s = svg(VISTA, "ancho")
    for t in ("182", "15,6", "2,4", "7,8", "PARO 3,0", "ARRANQUE 2,0", "MÍNIMO 30 cm", "REARME 50 cm",
              "EN MARCHA", "SIMULADOR", "MODO: AUTOMÁTICO", "SENSORES OK", "NIVEL · AI1", "PRESIÓN · AI2"):
        assert t in s, t
    assert "SIN CONEXIÓN" not in s


def test_fase_de_animacion_sigue_el_tiempo():
    assert "animation-delay:-0.3" in svg(VISTA | {"t": 12.3}, "ancho").replace(" ", "")


def test_apagado_un_solo_chip_y_sin_simulador():
    s = svg(VISTA | {"modo": "apagado", "estado": "apagado", "rele": False, "bombea": False, "simulador": False}, "ancho")
    assert "MODO: APAGADO" in s and ">APAGADO<" not in s and "SIMULADOR" not in s and "PARADA" in s


def test_averias_y_sin_conexion():
    s = svg(VISTA | {"averia_presion": True, "presion": None, "ma_presion": 0.0}, "vertical")
    assert "SENSOR DE PRESIÓN AVERIADO" in s and "—" in s
    s = svg(VISTA | {"conectado": False, "hace_s": 42}, "ancho")
    assert "SIN CONEXIÓN" in s and "42 s" in s


def test_sin_datos_todavia():
    s = svg(VISTA | {"conectado": False, "hace_s": None, "nivel": None, "presion": None, "ma_nivel": None, "ma_presion": None}, "ancho")
    assert "Todavía sin datos del MA01" in s and "hace 0 s" not in s
