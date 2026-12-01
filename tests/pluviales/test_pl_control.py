from pluviales.ajustes import Ajustes
from pluviales.control import Control, Lectura

AUTO = Ajustes(modo="automatico", retardo_paro_s=0)   # arranque 2,0 / paro 3,0 bar, mínimo 30 / rearme 50 cm, 15 s / 5 s
RET = Ajustes(modo="automatico")                      # igual, con el retardo en la parada de fábrica (10 s)


def L(presion=2.5, nivel=100, rele=False, an=False, ap=False):
    return Lectura(nivel=None if an else nivel, presion=None if ap else presion,
                   averia_nivel=an, averia_presion=ap, rele_on=rele)


def arrancada(t0=0):
    """Control en marcha desde t0 + 5 (pasado el paro mínimo inicial)."""
    c = Control(t0)
    d = c.paso(t0 + 5, AUTO, L(1.9))
    assert d.estado == "marcha"
    c.paso(t0 + 6, AUTO, L(1.9, rele=True))
    return c


def test_arranca_bajo_presion_de_arranque_tras_paro_minimo():
    c = Control(0)
    assert c.paso(4, AUTO, L(1.9)).bomba is False
    d = c.paso(5, AUTO, L(1.9))
    assert d.bomba and d.estado == "marcha" and "arranque" in d.motivo


def test_ventana_presion():
    c = Control(0)
    assert c.paso(10, AUTO, L(2.5)).estado == "espera"
    c = arrancada()
    assert c.paso(40, AUTO, L(2.5, rele=True)).estado == "marcha"


def test_no_para_antes_de_marcha_minima():
    c = arrancada()   # arranca en t=5
    assert c.paso(15, AUTO, L(3.1, rele=True)).bomba is True
    d = c.paso(20, AUTO, L(3.1, rele=True))
    assert d.estado == "espera" and not d.bomba


def test_paro_minimo():
    c = arrancada()
    c.paso(20, AUTO, L(3.1, rele=True))          # para en t=20
    assert c.paso(22, AUTO, L(1.5)).bomba is False
    assert c.paso(25, AUTO, L(1.5)).bomba is True


def test_nivel_bajo_para_al_instante_y_rearma():
    c = arrancada()
    d = c.paso(8, AUTO, L(1.5, nivel=29, rele=True))
    assert d.estado == "nivel_bajo" and not d.bomba
    assert c.paso(30, AUTO, L(1.5, nivel=45)).estado == "nivel_bajo"
    d = c.paso(31, AUTO, L(1.5, nivel=50))
    assert d.estado in ("espera", "marcha")
    assert c.paso(40, AUTO, L(1.5, nivel=50)).bomba is True


def test_apagado_para_al_instante():
    c = arrancada()
    d = c.paso(8, Ajustes(), L(1.5, rele=True))
    assert d.estado == "apagado" and not d.bomba
    assert c.paso(100, Ajustes(), L(0.5)).bomba is False


def test_sensor_averiado_para_y_se_recupera():
    c = arrancada()
    d = c.paso(8, AUTO, L(ap=True, rele=True))
    assert not d.bomba and d.estado == "espera" and "presión" in d.motivo
    assert c.paso(9, AUTO, L(1.5, an=True)).bomba is False
    assert c.paso(20, AUTO, L(1.5)).bomba is True


def test_sin_lectura_mantiene():
    c = arrancada()
    for t in range(7, 70):
        assert c.paso(t, AUTO, None).bomba is True
    assert c.paso(70, AUTO, L(3.2, rele=True)).estado == "espera"   # ya pasó la marcha mínima
    c = Control(0)
    assert c.paso(30, AUTO, None).bomba is False


def test_paro_inesperado():
    c = arrancada()          # rele leído ON en t=6
    d = c.paso(7, AUTO, L(1.5, rele=False))
    assert not d.bomba and d.estado == "espera" and "inesperado" in d.motivo
    assert c.paso(11, AUTO, L(1.5)).bomba is False
    assert c.paso(12, AUTO, L(1.5)).bomba is True


def test_on_recien_mandado_no_es_paro():
    c = Control(0)
    c.paso(5, AUTO, L(1.9))                       # decide arrancar, el relé aún no
    assert c.paso(6, AUTO, L(1.9, rele=False)).estado == "marcha"


def test_cambio_de_umbral_en_marcha():
    c = arrancada()
    bajo = Ajustes(modo="automatico", presion_arranque=1.0, presion_paro=2.2)
    assert c.paso(10, bajo, L(2.5, rele=True)).bomba is True
    assert c.paso(20, bajo, L(2.5, rele=True)).bomba is False


def test_motivo_solo_al_cambiar():
    c = Control(0)
    assert c.paso(1, AUTO, L(2.5)).motivo is None


def test_retardo_paro_presion_mantenida():
    c = arrancada()                                    # arranca en t=5; marcha mínima cumplida en t=20
    assert c.paso(20, RET, L(3.1, rele=True)).bomba is True   # empieza la cuenta
    assert c.paso(29, RET, L(3.2, rele=True)).bomba is True
    d = c.paso(30, RET, L(3.2, rele=True))
    assert not d.bomba and d.estado == "espera"
    assert "durante 10 s" in d.motivo and "tras 25 s de marcha" in d.motivo


def test_retardo_paro_vuelve_a_cero_si_baja_la_presion():
    c = arrancada()
    c.paso(20, RET, L(3.1, rele=True))
    c.paso(25, RET, L(2.9, rele=True))                 # se abre un grifo: cuenta a cero
    c.paso(26, RET, L(3.0, rele=True))                 # vuelve a empezar
    assert c.paso(35, RET, L(3.1, rele=True)).bomba is True
    assert c.paso(36, RET, L(3.1, rele=True)).bomba is False


def test_retardo_paro_cuenta_durante_la_marcha_minima():
    c = arrancada()                                    # arranca en t=5
    c.paso(6, RET, L(3.1, rele=True))                  # la cuenta empieza ya
    assert c.paso(19, RET, L(3.1, rele=True)).bomba is True   # retardo cumplido, marcha mínima no
    assert c.paso(20, RET, L(3.1, rele=True)).bomba is False


def test_retardo_no_afecta_al_nivel_bajo():
    c = arrancada()
    c.paso(20, RET, L(3.1, rele=True))
    assert c.paso(21, RET, L(3.1, nivel=29, rele=True)).bomba is False


def test_retardo_falta_para_el_panel():
    c = arrancada()
    assert c.retardo_falta(20, RET) is None
    c.paso(20, RET, L(3.1, rele=True))
    assert c.retardo_falta(23, RET) == 7
    c.paso(24, RET, L(2.9, rele=True))
    assert c.retardo_falta(24, RET) is None
