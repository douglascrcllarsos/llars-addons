"""Entidades de HA por MQTT discovery (spec «Entidades en HA»).

Payloads en funciones puras (testadas); Publicador solo los empuja por aiomqtt.
"""
import json

PREFIJO = "llars_pluviales"
TOPIC_DISPONIBLE = f"{PREFIJO}/estado_complemento"
DISPOSITIVO = {
    "identifiers": [PREFIJO],
    "name": "Llars Pluviales",
    "manufacturer": "Llars Sostenible",
    "model": "MA01 vía USR-DR134",
}
MODOS = {"apagado": "Apagado", "automatico": "Automático"}
ESTADOS = {"apagado": "Apagado", "espera": "En espera", "marcha": "En marcha", "nivel_bajo": "Nivel bajo"}
NUMEROS = {  # clave: (nombre, unidad, mínimo, máximo, paso, icono)
    "presion_arranque": ("Presión de arranque", "bar", 0, 16, 0.1, "mdi:gauge-low"),
    "presion_paro": ("Presión de paro", "bar", 0, 16, 0.1, "mdi:gauge-full"),
    "nivel_minimo": ("Nivel mínimo", "cm", 0, 1000, 1, "mdi:car-coolant-level"),
    "nivel_rearme": ("Nivel de rearme", "cm", 0, 1000, 1, "mdi:car-coolant-level"),
}


def topic(clave: str) -> str:
    return f"{PREFIJO}/{clave}"


def topic_mando(clave: str) -> str:
    return f"{PREFIJO}/{clave}/set"


def mensajes_descubrimiento() -> list[tuple[str, str]]:
    mensajes = []

    def ent(dominio, clave, nombre, extra, disponible=True):
        uid = f"{PREFIJO}_{clave}"
        p = {"unique_id": uid, "default_entity_id": f"{dominio}.pluviales_{clave}", "name": nombre, "device": DISPOSITIVO, **extra}
        if dominio != "image":
            p["state_topic"] = topic(clave)
        if disponible:
            p["availability_topic"] = TOPIC_DISPONIBLE
        mensajes.append((f"homeassistant/{dominio}/{uid}/config", json.dumps(p, ensure_ascii=False)))

    diag = {"entity_category": "diagnostic"}
    ent("sensor", "nivel", "Nivel", {"unit_of_measurement": "cm", "state_class": "measurement", "icon": "mdi:waves-arrow-up"})
    ent("sensor", "presion", "Presión", {"unit_of_measurement": "bar", "device_class": "pressure", "state_class": "measurement"})
    ent("binary_sensor", "bomba", "Bomba en marcha", {"device_class": "running", "icon": "mdi:water-pump"})
    ent("select", "modo", "Modo", {"options": list(MODOS.values()), "command_topic": topic_mando("modo"), "icon": "mdi:power"})
    for clave, (nombre, u, mn, mx, paso, icono) in NUMEROS.items():
        ent("number", clave, nombre, {"command_topic": topic_mando(clave), "unit_of_measurement": u,
                                      "min": mn, "max": mx, "step": paso, "mode": "box", "icon": icono})
    ent("sensor", "estado", "Estado", {"icon": "mdi:information-outline"})
    ent("binary_sensor", "conexion", "Conexión con el MA01", {"device_class": "connectivity", **diag}, disponible=False)
    for clave, nombre in (("averia_nivel", "Sensor de nivel averiado"), ("averia_presion", "Sensor de presión averiado")):
        ent("sensor", clave, nombre, {"device_class": "enum", "options": ["Sí", "No"], "icon": "mdi:alert", **diag})
    for clave, nombre in (("ma_nivel", "Corriente del sensor de nivel"), ("ma_presion", "Corriente del sensor de presión")):
        ent("sensor", clave, nombre, {"unit_of_measurement": "mA", "device_class": "current",
                                      "state_class": "measurement", **diag})
    ent("sensor", "simulador", "Simulador activo", {"device_class": "enum", "options": ["Sí", "No"], "icon": "mdi:test-tube", **diag})
    for clave, nombre in (("esquema", "Esquema"), ("esquema_vertical", "Esquema vertical")):
        ent("image", clave, nombre, {"image_topic": topic(clave), "content_type": "image/svg+xml"})
    return mensajes


def mando_a_cambio(topic_recibido: str, payload: str) -> dict | None:
    """Mando de HA → cambio de ajustes sin validar (lo valida Ajustes.cambiar)."""
    if not topic_recibido.startswith(PREFIJO + "/") or not topic_recibido.endswith("/set"):
        return None
    clave = topic_recibido[len(PREFIJO) + 1:-4]
    if clave == "modo":
        inv = {v: k for k, v in MODOS.items()}
        return {"modo": inv[payload]} if payload in inv else None
    if clave in NUMEROS:
        return {clave: payload}
    return None


def _num(x, d) -> str:
    return "unknown" if x is None else f"{x:.{d}f}"


def estados(v: dict) -> dict[str, str]:
    """Vista del complemento → payload de cada entidad (formato de HA, punto decimal)."""
    si = lambda b: "Sí" if b else "No"  # noqa: E731
    return {
        "estado": "Sin control" if v.get("sin_control") else ESTADOS[v["estado"]],
        "nivel": _num(v["nivel"], 0), "presion": _num(v["presion"], 1),
        "bomba": "ON" if v["rele"] else "OFF",
        "modo": MODOS[v["modo"]],
        "conexion": "ON" if v["conectado"] else "OFF",
        "averia_nivel": si(v["averia_nivel"]), "averia_presion": si(v["averia_presion"]),
        "ma_nivel": _num(v["ma_nivel"], 1), "ma_presion": _num(v["ma_presion"], 1),
        "simulador": si(v["simulador"]),
        "presion_arranque": _num(v["arranque"], 1), "presion_paro": _num(v["paro"], 1),
        "nivel_minimo": _num(v["minimo"], 0), "nivel_rearme": _num(v["rearme"], 0),
    }


MEDIDAS = ("nivel", "presion", "ma_nivel", "ma_presion")
INTERVALO_MEDIDAS_S = 10


def pendientes(nuevos: dict, enviados: dict, t_envio: dict, ahora: float) -> dict:
    """Lo que hay que publicar: lo que ha cambiado, y las medidas como mucho cada 10 s
    (un 4-20 mA real tiene ruido; no hay que llenar el historial de HA)."""
    out = {}
    for k, v in nuevos.items():
        if enviados.get(k) == v:
            continue
        if k in MEDIDAS and k in t_envio and ahora - t_envio[k] < INTERVALO_MEDIDAS_S:
            continue
        out[k] = v
    return out


class Publicador:
    def __init__(self, cliente):
        self._c = cliente

    async def descubrir(self) -> None:
        for t, p in mensajes_descubrimiento():
            await self._c.publish(t, p, retain=True)
        await self._c.subscribe(f"{PREFIJO}/+/set")

    async def disponible(self, texto: str) -> None:
        await self._c.publish(TOPIC_DISPONIBLE, texto, retain=True)

    async def publicar(self, clave: str, valor: str) -> None:
        await self._c.publish(topic(clave), valor, retain=True)
