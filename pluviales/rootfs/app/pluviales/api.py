"""Servidor del panel (Ingress): estáticos de ui/ y una API JSON pequeña.

Bajo Ingress todo usa rutas relativas (`api/...`). El servicio es el objeto
Aplicacion de main.py (o un doble en los tests).
"""
import json
from pathlib import Path

from aiohttp import web

VERSION = "0.1.0-beta"


@web.middleware
async def _sin_cache(request, handler):
    resp = await handler(request)
    if request.path.startswith("/api/") or request.path == "/":
        resp.headers["Cache-Control"] = "no-store"
    return resp


async def _cuerpo(request) -> dict:
    try:
        d = await request.json()
    except (ValueError, json.JSONDecodeError):
        raise web.HTTPBadRequest(text=json.dumps({"error": "Petición no válida."}), content_type="application/json")
    if not isinstance(d, dict):
        raise web.HTTPBadRequest(text=json.dumps({"error": "Petición no válida."}), content_type="application/json")
    return d


def _respuesta(error: str | None):
    if error:
        return web.json_response({"error": error}, status=400)
    return web.json_response({"ok": True})


def crear_app(servicio, ui_dir) -> web.Application:
    ui_dir = Path(ui_dir)
    app = web.Application(middlewares=[_sin_cache])

    async def index(_):
        html = (ui_dir / "index.html").read_text(encoding="utf-8").replace("{{VERSION}}", VERSION)
        return web.Response(text=html, content_type="text/html")

    async def estado(_):
        return web.json_response(servicio.vista())

    async def esquema(request):
        g = request.query.get("g", "ancho")
        if g not in ("ancho", "vertical"):
            return web.json_response({"error": "Geometría desconocida."}, status=400)
        return web.Response(text=servicio.esquema(g), content_type="image/svg+xml")

    async def registro(request):
        try:
            n = max(1, min(500, int(request.query.get("n", 200))))
        except ValueError:
            n = 200
        return web.json_response(servicio.registro(n, request.query.get("tipo") or None, request.query.get("q") or None))

    async def ajustes(request):
        return _respuesta(await servicio.cambiar_ajustes(await _cuerpo(request)))

    async def instalacion(request):
        return _respuesta(await servicio.cambiar_instalacion(await _cuerpo(request)))

    async def simulador(request):
        return _respuesta(servicio.orden_simulador(await _cuerpo(request)))

    async def probar(request):
        datos = await _cuerpo(request) if request.can_read_body else {}
        return web.json_response({"texto": await servicio.probar_conexion(datos)})

    app.router.add_get("/", index)
    app.router.add_get("/api/estado", estado)
    app.router.add_get("/api/esquema.svg", esquema)
    app.router.add_get("/api/registro", registro)
    app.router.add_post("/api/ajustes", ajustes)
    app.router.add_post("/api/instalacion", instalacion)
    app.router.add_post("/api/simulador", simulador)
    app.router.add_post("/api/probar", probar)
    app.router.add_static("/", ui_dir)
    return app
