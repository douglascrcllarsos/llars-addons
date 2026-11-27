import asyncio
import json

from fakes import ClienteFake

from pluviales.ma01 import MA01
from pluviales.main import Aplicacion


def run(c):
    return asyncio.run(c)


class Reloj:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def app_real(tmp_path, fake=None, **inst):
    fake = fake or ClienteFake()
    (tmp_path / "instalacion.json").write_text(json.dumps({"origen": "real", "host": "10.0.0.9", **inst}))
    reloj = Reloj()
    app = Aplicacion(tmp_path, fabrica=lambda i: MA01(fake, i.direccion), reloj=reloj)
    return app, fake, reloj


async def ciclos(app, n, reloj=None):
    for _ in range(n):
        if reloj:
            reloj.t += 1
        await app.ciclo()


def poner_ai(fake, nivel_cm=150, presion_bar=1.5):
    fake.inputs[0x64] = int((4 + 16 * nivel_cm / 250) * 1000)
    fake.inputs[0x65] = int((4 + 16 * presion_bar / 10) * 1000)


def test_arranque_apaga_salida_y_respeta_paro_minimo(tmp_path):
    app, fake, reloj = app_real(tmp_path)
    fake.coils[0] = True
    poner_ai(fake)

    async def f():
        await app.cambiar_ajustes({"modo": "automatico"})
        await ciclos(app, 1, reloj)              # arranca: OFF + configurar
        assert fake.coils[0] is False
        await ciclos(app, 3, reloj)
        assert fake.coils[0] is False            # paro mínimo de 5 s
        await ciclos(app, 3, reloj)
        assert fake.coils[0] is True
    run(f())


def test_modelo_desconocido_no_controla(tmp_path):
    app, fake, reloj = app_real(tmp_path, ClienteFake(modelo="MA01-AXCX4040-V2"))

    async def f():
        await ciclos(app, 3, reloj)
        assert not [e for e in fake.escrituras if e[0] == 5]
        assert "modelo" in app.vista()["error_config"].lower()
    run(f())


def test_sin_comunicacion_no_manda_y_avisa(tmp_path):
    app, fake, reloj = app_real(tmp_path)
    poner_ai(fake)

    async def f():
        await app.cambiar_ajustes({"modo": "automatico"})
        await ciclos(app, 8, reloj)
        assert fake.coils[0] is True
        fake.caido = True
        n = len(fake.escrituras)
        await ciclos(app, 4, reloj)
        assert app.vista()["conectado"] is True
        await ciclos(app, 2, reloj)
        assert app.vista()["conectado"] is False and len(fake.escrituras) == n
        fake.caido = False
        await ciclos(app, 1, reloj)
        assert app.vista()["conectado"] is True and fake.coils[0] is True
    run(f())


def test_no_toca_otras_salidas(tmp_path):
    app, fake, reloj = app_real(tmp_path, rele=3)
    poner_ai(fake)

    async def f():
        await app.cambiar_ajustes({"modo": "automatico"})
        await ciclos(app, 10, reloj)
    run(f())
    assert fake.coils[2] is True
    assert {d for fc, d, _ in fake.escrituras if fc == 5} <= {2, 0x64 + 2}


def test_simulador_arranca_y_para(tmp_path):
    app = Aplicacion(tmp_path)          # por defecto: simulador y modo Apagado

    async def f():
        assert app.vista()["simulador"] and app.vista()["modo"] == "apagado"
        app.orden_simulador({"grifos": 60})
        await ciclos(app, 30)
        assert app.vista()["rele"] is False       # Apagado: nunca arranca
        await app.cambiar_ajustes({"modo": "automatico"})
        estados = set()
        for _ in range(200):
            await app.ciclo()
            estados.add(app.vista()["estado"])
        assert {"marcha", "espera"} <= estados
    run(f())


def test_paro_inesperado_simulado(tmp_path):
    app = Aplicacion(tmp_path)

    async def f():
        await app.cambiar_ajustes({"modo": "automatico"})
        app.orden_simulador({"grifos": 100})
        for _ in range(60):
            await app.ciclo()
            if app.vista()["rele"]:
                break
        await ciclos(app, 2)
        app.orden_simulador({"sin_corriente": True})
        await ciclos(app, 1)
        app.orden_simulador({"sin_corriente": False})
        await ciclos(app, 2)
        assert app.vista()["estado"] == "espera" and app.vista()["rele"] is False
        await ciclos(app, 6)
        assert app.vista()["rele"] is True
        assert any("inesperado" in e["texto"] for e in app.registro(50, None, None))
    run(f())


def test_cambio_origen(tmp_path):
    fake = ClienteFake()
    poner_ai(fake)
    fake.coils[0] = True
    reloj = Reloj()
    app = Aplicacion(tmp_path, fabrica=lambda i: MA01(fake, i.direccion), reloj=reloj)

    async def f():
        await ciclos(app, 2)
        assert fake.escrituras == []                       # con el simulador no se toca el MA01
        assert await app.cambiar_instalacion({"origen": "real", "host": "10.0.0.9"}) is None
        assert app.vista()["simulador"] is False
        await ciclos(app, 1, reloj)
        assert fake.coils[0] is False                      # al cambiar, primero apaga la salida
        assert json.loads((tmp_path / "instalacion.json").read_text())["origen"] == "real"
    run(f())


def test_ajustes_invalidos_y_mando_mqtt(tmp_path):
    app = Aplicacion(tmp_path)

    async def f():
        assert "arranque" in await app.cambiar_ajustes({"presion_arranque": 5})
        assert app.vista()["ajustes"]["presion_arranque"] == 2.0
        await app.mando_mqtt("llars_pluviales/presion_paro/set", "3.5")
        assert app.vista()["ajustes"]["presion_paro"] == 3.5
        await app.mando_mqtt("llars_pluviales/presion_paro/set", "1.0")    # por debajo del arranque
        assert app.vista()["ajustes"]["presion_paro"] == 3.5
    run(f())


def test_control_sigue_sin_mqtt(tmp_path):
    """El control no depende de MQTT: ciclo() no publica nada y sigue aunque la cola esté llena."""
    app = Aplicacion(tmp_path)

    async def f():
        await app.cambiar_ajustes({"modo": "automatico"})
        app.orden_simulador({"grifos": 100})
        await ciclos(app, 40)
        assert app.vista()["estado"] in ("marcha", "espera")
    run(f())
    assert not hasattr(app, "publicador")


def test_vista_y_esquema(tmp_path):
    app = Aplicacion(tmp_path)
    run(ciclos(app, 2))
    v = app.vista()
    for k in ("frase", "ajustes", "instalacion", "sim", "ma", "reles", "nivel", "presion", "hace_s"):
        assert k in v
    assert v["frase"]["titulo"] == "Apagado"
    assert app.esquema("vertical").startswith("<svg")


def test_frase_cuenta_el_retardo_en_la_parada(tmp_path):
    app, fake, reloj = app_real(tmp_path)
    poner_ai(fake, presion_bar=1.5)

    async def f():
        await app.cambiar_ajustes({"modo": "automatico", "marcha_min_s": 0})
        await ciclos(app, 7, reloj)
        assert app.vista()["estado"] == "marcha"
        poner_ai(fake, presion_bar=3.2)
        await ciclos(app, 4, reloj)
        texto = app.vista()["frase"]["texto"]
        assert "para en 7 s" in texto, texto
    run(f())
