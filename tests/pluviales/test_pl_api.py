import asyncio
from pathlib import Path

from aiohttp.test_utils import TestClient, TestServer

from pluviales.api import crear_app

UI = Path(__file__).resolve().parents[2] / "pluviales" / "rootfs" / "app" / "ui"


class ServicioFake:
    def __init__(self):
        self.ajustes, self.instalacion, self.sim = [], [], []

    def vista(self):
        return {"estado": "espera", "nivel": 100}

    def esquema(self, g):
        return f"<svg id='{g}'/>"

    def registro(self, n, tipo, q):
        return [{"ts": 1, "tipo": tipo or "bomba", "texto": f"n={n} q={q}"}]

    async def cambiar_ajustes(self, d):
        self.ajustes.append(d)
        return "La presión de arranque tiene que ser menor que la de paro." if d.get("presion_arranque") == 9 else None

    async def cambiar_instalacion(self, d):
        self.instalacion.append(d)
        return None

    def orden_simulador(self, d):
        self.sim.append(d)
        return None if d.get("accion") != "nada" else "Acción desconocida."

    async def probar_conexion(self, datos=None):
        return "Responde MA01-XACX0440"


def con_cliente(fn):
    async def main():
        srv = ServicioFake()
        async with TestClient(TestServer(crear_app(srv, UI))) as c:
            await fn(c, srv)
    asyncio.run(main())


def test_index_y_estaticos():
    async def f(c, _):
        r = await c.get("/")
        assert r.status == 200 and "Llars Pluviales" in await r.text()
        assert (await c.get("/app.js")).status == 200
    con_cliente(f)


def test_estado_esquema_registro():
    async def f(c, _):
        assert (await (await c.get("/api/estado")).json())["nivel"] == 100
        r = await c.get("/api/esquema.svg?g=vertical")
        assert r.headers["Content-Type"].startswith("image/svg+xml") and "vertical" in await r.text()
        assert (await c.get("/api/esquema.svg?g=raro")).status == 400
        reg = await (await c.get("/api/registro?n=5&tipo=aviso&q=x")).json()
        assert reg[0]["texto"] == "n=5 q=x" and reg[0]["tipo"] == "aviso"
    con_cliente(f)


def test_ajustes_ok_y_error():
    async def f(c, srv):
        assert (await c.post("/api/ajustes", json={"presion_paro": 3.5})).status == 200
        r = await c.post("/api/ajustes", json={"presion_arranque": 9})
        assert r.status == 400 and "arranque" in (await r.json())["error"]
        assert (await c.post("/api/ajustes", data="no json")).status == 400
        assert srv.ajustes == [{"presion_paro": 3.5}, {"presion_arranque": 9}]
    con_cliente(f)


def test_instalacion_simulador_probar():
    async def f(c, srv):
        assert (await c.post("/api/instalacion", json={"origen": "real"})).status == 200
        assert (await c.post("/api/simulador", json={"accion": "vaciar"})).status == 200
        assert (await c.post("/api/simulador", json={"accion": "nada"})).status == 400
        assert "MA01" in (await (await c.post("/api/probar")).json())["texto"]
    con_cliente(f)
