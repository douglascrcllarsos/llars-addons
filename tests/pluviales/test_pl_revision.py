"""Hallazgos de la revisión final (ver ledger): cada test reproduce uno."""
import asyncio
import json

import pytest
from fakes import ClienteFake

from pluviales import modbus as m
from pluviales import mqtt_pub as mp
from pluviales.ma01 import MA01
from pluviales.main import Aplicacion
from pluviales.modbus import RespuestaInvalida


def run(c):
    return asyncio.run(c)


class Reloj:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def poner_ai(fake, nivel_cm=150, presion_bar=1.5):
    fake.inputs[0x64] = int((4 + 16 * nivel_cm / 250) * 1000)
    fake.inputs[0x65] = int((4 + 16 * presion_bar / 10) * 1000)


def app_real(tmp_path, fake, ajustes=None, **inst):
    (tmp_path / "instalacion.json").write_text(json.dumps({"origen": "real", "host": "10.0.0.9", **inst}))
    (tmp_path / "ajustes.json").write_text(json.dumps({"modo": "automatico", **(ajustes or {})}))
    reloj = Reloj()
    return Aplicacion(tmp_path, fabrica=lambda i: MA01(fake, i.direccion), reloj=reloj), reloj


async def ciclos(app, n, reloj=None):
    for _ in range(n):
        if reloj:
            reloj.t += 1
        await app.ciclo()


# --- C1: un byte de más desincroniza el socket para siempre ---
class SocketConRuido:
    """Cliente con un búfer como un socket: si no se cierra, los bytes sobrantes se quedan."""

    def __init__(self):
        self.ma = ClienteFake()
        self.buf = b""
        self.cerrado = 0

    async def consultar(self, peticion, n):
        self.buf += await self.ma.consultar(peticion, n)
        r, self.buf = self.buf[:n], self.buf[n:]
        return r

    async def cerrar(self):
        self.buf = b""
        self.cerrado += 1


def test_c1_tras_trama_rota_se_recupera():
    s = SocketConRuido()
    s.buf = b"\x00"                                  # ruido del bus al volver la corriente
    ma = MA01(s, 32)
    with pytest.raises(RespuestaInvalida):
        run(ma.leer_reles())
    assert run(ma.leer_reles()) == [False] * 4      # la siguiente ya va bien
    assert s.cerrado == 1


# --- I1: cambiar de salida u origen suelta la bomba antigua ---
@pytest.mark.parametrize("cambio", [{"rele": 2}, {"origen": "simulador"}, {"direccion": 33}])
def test_i1_cambio_instalacion_apaga_salida_antigua(tmp_path, cambio):
    fake = ClienteFake()
    poner_ai(fake)
    app, reloj = app_real(tmp_path, fake)

    async def f():
        await ciclos(app, 10, reloj)
        assert fake.coils[0] is True
        assert await app.cambiar_instalacion(cambio) is None
        assert fake.coils[0] is False
    run(f())


# --- I2: cambiar la instalación con un ciclo a medias ---
class Lento(ClienteFake):
    async def consultar(self, p, n):
        await asyncio.sleep(0.01)
        return await super().consultar(p, n)


def test_i2_cambio_espera_al_ciclo(tmp_path):
    fake = Lento()
    poner_ai(fake, presion_bar=1.0)
    app, reloj = app_real(tmp_path, fake, {"paro_min_s": 0})

    async def f():
        await ciclos(app, 3, reloj)
        reloj.t += 1
        ciclo = asyncio.create_task(app.ciclo())
        await asyncio.sleep(0.015)                       # el ciclo espera E/S del MA01 real
        await app.cambiar_instalacion({"origen": "simulador"})
        await ciclo
        assert app.sim.reles == [False] * 4              # nada «en el aire» en el simulador
        assert app.t_ok <= app.ahora()
    run(f())


# --- I3: pasar a MA01 real arranca en Apagado; probar con los datos del formulario ---
def test_i3_pasar_a_real_fuerza_apagado(tmp_path):
    fake = ClienteFake()
    app = Aplicacion(tmp_path, fabrica=lambda i: MA01(fake, i.direccion), reloj=Reloj())

    async def f():
        await app.cambiar_ajustes({"modo": "automatico"})
        await app.cambiar_instalacion({"origen": "real", "host": "10.0.0.9"})
        assert app.ajustes.modo == "apagado"
        assert any("Apagado" in e["texto"] for e in app.registro(10, None, None))
    run(f())


def test_i3_probar_con_datos_del_formulario_sin_cambiar_origen(tmp_path):
    fake = ClienteFake()
    usados = []

    def fabrica(i):
        usados.append((i.host, i.direccion))
        return MA01(fake, i.direccion)
    app = Aplicacion(tmp_path, fabrica=fabrica, reloj=Reloj())
    texto = run(app.probar_conexion({"host": "10.0.0.7", "puerto": 502, "direccion": 32}))
    assert "MA01-XACX0440" in texto and app.sim is not None and usados == [("10.0.0.7", 32)]


# --- I4: un sensor que va y viene no hace castañetear el contactor ---
def test_i4_sensor_intermitente_no_rearranca(tmp_path):
    fake = ClienteFake()
    poner_ai(fake, presion_bar=1.0)
    app, reloj = app_real(tmp_path, fake)

    async def f():
        await ciclos(app, 10, reloj)
        assert fake.coils[0] is True
        arranques = 0
        for i in range(60):                     # avería 2 s, bien 3 s, en bucle
            fake.inputs[0x65] = 0 if i % 5 < 2 else int((4 + 16 * 1.0 / 10) * 1000)
            antes = fake.coils[0]
            await ciclos(app, 1, reloj)
            arranques += (not antes) and fake.coils[0]
        assert arranques == 0
        fake.inputs[0x65] = int((4 + 16 * 1.0 / 10) * 1000)
        await ciclos(app, 20, reloj)            # estable: vuelve a arrancar
        assert fake.coils[0] is True
    run(f())


# --- I5: «Sin control» llega a HA ---
def test_i5_sin_control_llega_a_ha(tmp_path):
    fake = ClienteFake(modelo="MA01-AXCX4040-V2")
    app, reloj = app_real(tmp_path, fake)
    run(ciclos(app, 2, reloj))
    e = mp.estados(app.vista_mqtt())
    assert e["estado"] == "Sin control" and e["conexion"] == "OFF"


# --- I6: menos ruido por MQTT ---
def test_i6_estados_con_banda_muerta():
    v = dict(nivel=182.4, presion=2.437, rele=True, estado="marcha", modo="automatico", conectado=True,
             averia_nivel=False, averia_presion=False, ma_nivel=15.6789, ma_presion=7.123, simulador=False,
             arranque=2.0, paro=3.0, minimo=30, rearme=50)
    e = mp.estados(v)
    assert e["presion"] == "2.4" and e["ma_nivel"] == "15.7" and e["ma_presion"] == "7.1"


def test_i6_limite_de_frecuencia():
    enviados, t_env = {}, {}
    nuevos = {"presion": "2.4", "estado": "En marcha"}
    assert set(mp.pendientes(nuevos, enviados, t_env, 100.0)) == {"presion", "estado"}
    for k, v in nuevos.items():
        enviados[k], t_env[k] = v, 100.0
    nuevos = {"presion": "2.5", "estado": "En espera"}
    assert mp.pendientes(nuevos, enviados, t_env, 103.0) == {"estado": "En espera"}   # medidas: cada 10 s
    assert mp.pendientes(nuevos, enviados, t_env, 110.0) == {"presion": "2.5", "estado": "En espera"}


def test_i6_firma_esquema_ignora_ruido(tmp_path):
    fake = ClienteFake()
    poner_ai(fake)
    app, reloj = app_real(tmp_path, fake)
    run(ciclos(app, 2, reloj))
    f1 = app.firma_esquema()
    fake.inputs[0x64] += 7          # 7 µA de ruido
    run(ciclos(app, 1, reloj))
    assert app.firma_esquema() == f1


# --- I7: con 2 AI no se piden 4 canales; AI3/AI4 rechazadas con el AACX2240 ---
def test_i7_lee_solo_los_canales_necesarios(tmp_path):
    fake = ClienteFake(modelo="MA01-AACX2240")
    pedidos = []
    original = fake.consultar

    async def espia(p, n):
        if p[1] == 4:
            pedidos.append(int.from_bytes(p[4:6], "big"))
        return await original(p, n)
    fake.consultar = espia
    poner_ai(fake)
    app, reloj = app_real(tmp_path, fake)
    run(ciclos(app, 3, reloj))
    assert pedidos and max(pedidos) == 2


def test_i7_aacx2240_no_admite_ai3(tmp_path):
    fake = ClienteFake(modelo="MA01-AACX2240")
    app, reloj = app_real(tmp_path, fake, ai_presion=3)
    run(ciclos(app, 2, reloj))
    assert "AI3" in app.vista()["error_config"] and not [e for e in fake.escrituras if e[0] == 5]
