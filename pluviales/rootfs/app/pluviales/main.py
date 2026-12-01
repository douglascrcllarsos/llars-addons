"""Llars Pluviales: une el MA01 (real o simulado), el control, el panel y MQTT.

Tres tareas independientes: el bucle de control, el servidor del panel y MQTT.
El control no espera nunca ni al panel ni a MQTT: si MQTT se cae, la bomba
sigue controlada.
"""
import asyncio
import logging
import os
import time
from pathlib import Path

from . import escala, mqtt_pub
from .ajustes import Ajustes
from .cliente import ClienteDR134, ErrorConexion
from .control import Control, Lectura
from .esquema import svg
from .instalacion import Instalacion
from .ma01 import MA01, ErrorConfiguracion
from .modbus import RespuestaInvalida
from .registro import Registro
from .simulador import MA01Simulado

log = logging.getLogger("pluviales")

MODELOS_ACEPTADOS = ("XACX0440", "AACX2240")
SIN_CONEXION_S = 5
REINTENTO_ARRANQUE_S = 30
COMPROBACION_CONFIG_S = 600
RECUPERACION_SENSOR_S = 10   # un sensor averiado tiene que dar señal válida 10 s seguidos
TIMEOUT_SOLTAR_S = 3
VELOCIDADES = (1, 5, 20)
NOMBRES_AJUSTES = {
    "modo": ("Modo", ""), "presion_arranque": ("Presión de arranque", " bar"), "presion_paro": ("Presión de paro", " bar"),
    "nivel_minimo": ("Nivel mínimo", " cm"), "nivel_rearme": ("Nivel de rearme", " cm"),
    "marcha_min_s": ("Marcha mínima", " s"), "paro_min_s": ("Paro mínimo", " s"),
    "retardo_paro_s": ("Retardo en la parada", " s"),
}
TITULOS = {"apagado": "Apagado", "espera": "En espera", "marcha": "En marcha", "nivel_bajo": "Nivel bajo"}
FALLOS = (ErrorConexion, RespuestaInvalida, ErrorConfiguracion, OSError, asyncio.TimeoutError)


def _n(x, d=1) -> str:
    return "—" if x is None else f"{x:.{d}f}".replace(".", ",")


def _fmt_ajuste(k, v) -> str:
    if k == "modo":
        return mqtt_pub.MODOS.get(v, v)
    return _n(v, 1 if k.startswith("presion") else 0) + NOMBRES_AJUSTES[k][1]


def fabrica_real(inst: Instalacion):
    return MA01(ClienteDR134(inst.host, inst.puerto), inst.direccion)


class Aplicacion:
    def __init__(self, datos_dir, fabrica=fabrica_real, reloj=time.monotonic):
        self.datos = Path(datos_dir)
        self.datos.mkdir(parents=True, exist_ok=True)
        self.fabrica = fabrica
        self.reloj = reloj
        self.inst = Instalacion.cargar(self.datos / "instalacion.json")
        self.ajustes = Ajustes.cargar(self.datos / "ajustes.json")
        self.reg = Registro(self.datos / "registro.jsonl")
        self._t_sim = 0.0
        # El ciclo y los cambios de instalación no se pisan: un cambio a medias de un
        # ciclo mezclaría el MA01 viejo con el nuevo.
        self._lock = asyncio.Lock()
        self._montar()

    # ---------- montaje según el origen ----------
    def _montar(self) -> None:
        if self.inst.origen == "simulador":
            self.sim = MA01Simulado(self.inst)
            self.ma01 = self.sim
        else:
            self.sim = None
            self.ma01 = self.fabrica(self.inst)
        self.listo = False
        self.modelo = None
        self.error_config = None
        self._proximo_intento = float("-inf")
        self.ma = None
        self.reles = None
        self.t_ok = self.ahora()           # 5 s de gracia antes de dar la conexión por caída
        self.t_ok_real = None
        self.conectado = True
        self.averias = (False, False)
        self._t_en_rango = [None, None]
        self.control = Control(self.ahora(), "apagado" if self.ajustes.modo == "apagado" else "espera")
        self.decision_bomba = False
        self._t_config = self.ahora()

    def ahora(self) -> float:
        return self._t_sim if self.sim else self.reloj()

    @property
    def periodo(self) -> float:
        return 1 / self.sim.velocidad if self.sim else 1.0

    async def _cerrar_cliente(self) -> None:
        cliente = getattr(self.ma01, "cliente", None)
        if cliente is not None and hasattr(cliente, "cerrar"):
            try:
                await cliente.cerrar()
            except Exception:   # noqa: BLE001 - cerrar nunca debe tumbar el cambio
                pass

    # ---------- arranque del control ----------
    async def arrancar(self) -> bool:
        rele = self.inst.rele - 1
        try:
            modelo = await self.ma01.modelo()
            self.modelo = modelo
            if not any(m in modelo for m in MODELOS_ACEPTADOS):
                self._fallo_config(f"Modelo de módulo no soportado: {modelo or 'sin nombre'}. No se manda la bomba.")
                return False
            if "AACX2240" in modelo and max(self.inst.ai_nivel, self.inst.ai_presion) > 2:
                cual = "nivel" if self.inst.ai_nivel > 2 else "presión"
                n = self.inst.ai_nivel if self.inst.ai_nivel > 2 else self.inst.ai_presion
                self._fallo_config(f"El {modelo} solo tiene AI1 y AI2: el sensor de {cual} está en AI{n}. "
                                   "Cámbialo en Avanzado.")
                return False
            await self.ma01.rele(rele, False)
            await self.ma01.configurar(rele)
        except ErrorConfiguracion as e:
            self._fallo_config(f"El MA01 no acepta la configuración: {e}.")
            return False
        except FALLOS as e:
            log.warning("arranque: %r", e)
            if self.error_config is None:
                self.reg.anadir("aviso", f"No responde el MA01 al arrancar ({self.inst.host}:{self.inst.puerto}).")
            self.error_config = "No responde el MA01. Se reintenta cada 30 s."
            return False
        self.listo = True
        self.error_config = None
        t = self.ahora()
        self.control = Control(t, "apagado" if self.ajustes.modo == "apagado" else "espera")
        self._t_config = t
        self.reg.anadir("bomba", f"Arranca el control: DO{self.inst.rele} en OFF y en espera con el paro mínimo corriendo.")
        return True

    def _fallo_config(self, texto: str) -> None:
        if self.error_config != texto:
            self.reg.anadir("aviso", texto)
        self.error_config = texto
        self.listo = False

    # ---------- un ciclo ----------
    async def ciclo(self) -> None:
        async with self._lock:
            await self._ciclo()

    async def _ciclo(self) -> None:
        if self.sim:
            self._t_sim += 1
            self.sim.avanzar(1)
        t = self.ahora()
        if not self.listo:
            if t < self._proximo_intento:
                return
            self._proximo_intento = t + REINTENTO_ARRANQUE_S
            if not await self.arrancar():
                return
        rele = self.inst.rele - 1

        lectura = None
        try:
            # Solo los canales que se usan: el AACX2240 tiene 2 AI.
            n = max(self.inst.ai_nivel, self.inst.ai_presion)
            ma = list(await self.ma01.leer_ai_ma(n)) + [None] * (4 - n)
            reles = await self.ma01.leer_reles()
            self.ma, self.reles = ma, reles
            self.t_ok, self.t_ok_real = t, time.monotonic()
            lectura = self._lectura(ma, reles[rele], t)
        except FALLOS as e:
            log.debug("lectura: %r", e)

        conectado = t - self.t_ok < SIN_CONEXION_S
        if conectado != self.conectado:
            self.reg.anadir("aviso", "Vuelve la conexión con el MA01." if conectado else
                            "Sin respuesta del MA01 durante 5 s: conexión caída. La salida se queda como está.")
            self.conectado = conectado

        d = self.control.paso(t, self.ajustes, lectura)
        self.decision_bomba = d.bomba
        if d.motivo:
            self.reg.anadir("aviso" if d.estado == "nivel_bajo" or "averiado" in d.motivo else "bomba", d.motivo)

        if lectura is not None and d.bomba != lectura.rele_on:
            try:
                await self.ma01.rele(rele, d.bomba)
            except FALLOS as e:
                log.debug("orden: %r", e)

        if lectura is not None and t - self._t_config >= COMPROBACION_CONFIG_S:
            self._t_config = t
            try:
                if not await self.ma01.configuracion_ok(rele):
                    await self.ma01.configurar(rele)
                    self.reg.anadir("aviso", "La configuración del MA01 había cambiado y se ha vuelto a escribir.")
            except ErrorConfiguracion as e:
                self._fallo_config(f"El MA01 no acepta la configuración: {e}.")
            except FALLOS:
                pass

    def _averiado(self, k: int, ma: float, t: float) -> bool:
        """Avería al momento; recuperación solo tras RECUPERACION_SENSOR_S seguidos en rango,
        para que un cable flojo no haga arrancar y parar el contactor."""
        if escala.sensor_averiado(ma):
            self._t_en_rango[k] = None
            return True
        if not self.averias[k]:
            return False
        if self._t_en_rango[k] is None:
            self._t_en_rango[k] = t
        return t - self._t_en_rango[k] < RECUPERACION_SENSOR_S

    def _lectura(self, ma: list[float], rele_on: bool, t: float) -> Lectura:
        i = self.inst
        ma_n, ma_p = ma[i.ai_nivel - 1], ma[i.ai_presion - 1]
        an, ap = self._averiado(0, ma_n, t), self._averiado(1, ma_p, t)
        if (an, ap) != self.averias:
            for nombre, antes, ahora in (("nivel", self.averias[0], an), ("presión", self.averias[1], ap)):
                if ahora != antes:
                    self.reg.anadir("aviso", f"Sensor de {nombre} averiado: {_n(ma_n if nombre == 'nivel' else ma_p)} mA." if ahora
                                    else f"El sensor de {nombre} vuelve a dar señal.")
            self.averias = (an, ap)
        return Lectura(
            nivel=None if an else escala.ma_a_valor(ma_n, i.nivel_4ma, i.nivel_20ma),
            presion=None if ap else escala.ma_a_valor(ma_p, i.presion_4ma, i.presion_20ma),
            averia_nivel=an, averia_presion=ap, rele_on=rele_on)

    # ---------- vistas ----------
    def _vista_esquema(self) -> dict:
        i, a = self.inst, self.ajustes
        ma_n = ma_p = nivel = presion = None
        if self.ma is not None:
            ma_n, ma_p = self.ma[i.ai_nivel - 1], self.ma[i.ai_presion - 1]
            if not self.averias[0]:
                nivel = escala.ma_a_valor(ma_n, i.nivel_4ma, i.nivel_20ma)
            if not self.averias[1]:
                presion = escala.ma_a_valor(ma_p, i.presion_4ma, i.presion_20ma)
        rele = bool(self.reles[i.rele - 1]) if self.reles else False
        return dict(
            t=time.time(), nivel=nivel, ma_nivel=ma_n, presion=presion, ma_presion=ma_p, rele=rele,
            bombea=rele and (self.sim.bombea if self.sim else True),
            modo=a.modo, estado=self.control.estado, averia_nivel=self.averias[0], averia_presion=self.averias[1],
            conectado=self.conectado and self.t_ok_real is not None and self.listo, simulador=self.sim is not None,
            sin_control=not self.listo and self.error_config is not None,
            arranque=a.presion_arranque, paro=a.presion_paro, minimo=a.nivel_minimo, rearme=a.nivel_rearme,
            nivel_max=max(i.nivel_4ma, i.nivel_20ma), ai_nivel=i.ai_nivel, ai_presion=i.ai_presion,
            hace_s=None if self.t_ok_real is None else time.monotonic() - self.t_ok_real)

    def vista(self) -> dict:
        v = self._vista_esquema()
        v.pop("t")
        con = v["conectado"]
        v.update(
            ma=self.ma if con else None, reles=self.reles if con else None,
            modelo=self.modelo, error_config=self.error_config,
            frase=self._frase(v), ajustes=self.ajustes.__dict__ | {}, instalacion=self.inst.__dict__ | {},
            sim=None if not self.sim else dict(
                grifos=self.sim.grifos, lluvia=self.sim.lluvia, velocidad=self.sim.velocidad,
                averia_nivel=self.sim.averia_nivel, averia_presion=self.sim.averia_presion,
                sin_comunicacion=self.sim.sin_comunicacion, sin_corriente=self.sim.sin_corriente))
        return v

    def _frase(self, v: dict) -> dict:
        a, e = self.ajustes, self.control.estado
        falta_marcha, falta_paro = self.control.segundos_para(self.ahora(), a)
        if self.error_config and not self.listo:
            return {"titulo": "Sin control", "texto": self.error_config}
        if not v["conectado"]:
            texto = ("El MA01 no tiene corriente: su relé ha caído y la bomba está sin tensión."
                     if self.sim and self.sim.sin_corriente else
                     "La salida se queda como estaba. Cuando vuelva la conexión se aplican las reglas.")
            return {"titulo": "Sin conexión", "texto": texto}
        if e == "apagado":
            return {"titulo": "Apagado", "texto": "La bomba no arranca en modo Apagado."}
        if e == "nivel_bajo":
            return {"titulo": "Nivel bajo", "texto": f"El nivel bajó del mínimo ({_n(a.nivel_minimo, 0)} cm). "
                                                     f"Vuelve a permitir arrancar al llegar a {_n(a.nivel_rearme, 0)} cm."}
        if v["averia_nivel"] or v["averia_presion"]:
            cual = "nivel" if v["averia_nivel"] else "presión"
            return {"titulo": TITULOS[e], "texto": f"El sensor de {cual} no da una señal válida. Bomba parada hasta que vuelva."}
        if e == "marcha":
            falta_ret = self.control.retardo_falta(self.ahora(), a)
            if falta_ret is not None:
                falta = max(falta_ret, falta_marcha)
                return {"titulo": "En marcha", "texto": f"Presión en {_n(a.presion_paro)} bar o más: "
                                                        f"para en {int(falta + .999)} s si se mantiene."}
            extra = f" (marcha mínima: {int(falta_marcha + .999)} s más)" if falta_marcha > 0 else ""
            return {"titulo": "En marcha", "texto": f"Para cuando la presión lleve {a.retardo_paro_s} s en {_n(a.presion_paro)} bar o más{extra}."}
        p = v["presion"]
        if p is not None and p < a.presion_arranque and falta_paro > 0:
            return {"titulo": "En espera", "texto": f"Presión baja: arranca en {int(falta_paro + .999)} s (paro mínimo)."}
        return {"titulo": "En espera", "texto": f"Arranca al bajar de {_n(a.presion_arranque)} bar."}

    def vista_mqtt(self) -> dict:
        return self._vista_esquema()

    def esquema(self, geometria: str) -> str:
        return svg(self._vista_esquema(), geometria)

    def firma_esquema(self) -> tuple:
        """Lo que se ve en el esquema, a la resolución con que se ve (sin el ruido de los mA)."""
        v = self._vista_esquema()
        v["nivel"] = None if v["nivel"] is None else round(v["nivel"])
        v["presion"] = None if v["presion"] is None else round(v["presion"], 1)
        return tuple((k, x) for k, x in sorted(v.items()) if k not in ("t", "hace_s", "ma_nivel", "ma_presion"))

    def registro(self, n: int, tipo, q) -> list[dict]:
        return self.reg.lineas(n, tipo, q)

    # ---------- cambios ----------
    async def cambiar_ajustes(self, datos: dict, origen: str = "desde el panel") -> str | None:
        nuevo, error = self.ajustes.cambiar(datos)
        if error:
            return error
        for k in datos:
            antes, ahora = getattr(self.ajustes, k), getattr(nuevo, k)
            if antes != ahora:
                self.reg.anadir("ajuste", f"{NOMBRES_AJUSTES[k][0]}: {_fmt_ajuste(k, antes)} → {_fmt_ajuste(k, ahora)} ({origen}).")
        self.ajustes = nuevo
        nuevo.guardar(self.datos / "ajustes.json")
        return None

    async def mando_mqtt(self, topic: str, payload: str) -> None:
        cambio = mqtt_pub.mando_a_cambio(topic, payload)
        if cambio is None:
            return
        error = await self.cambiar_ajustes(cambio, "desde HA")
        if error:
            self.reg.anadir("aviso", f"Cambio desde HA rechazado: {error}")

    async def cambiar_instalacion(self, datos: dict) -> str | None:
        async with self._lock:
            return await self._cambiar_instalacion(datos)

    async def _soltar_salida(self) -> None:
        """Antes de cambiar de MA01, de salida o de origen: la salida que se deja de mandar, a OFF."""
        if self.sim is not None or not self.listo:
            return
        try:
            await asyncio.wait_for(self.ma01.rele(self.inst.rele - 1, False), TIMEOUT_SOLTAR_S)
            self.reg.anadir("bomba", f"DO{self.inst.rele} en OFF antes de cambiar la instalación.")
        except FALLOS:
            self.reg.anadir("aviso", f"No se ha podido apagar DO{self.inst.rele} antes del cambio: "
                                     "comprueba en el cuadro que la bomba no se queda en marcha.")

    async def _cambiar_instalacion(self, datos: dict) -> str | None:
        nuevo, error = self.inst.cambiar(datos)
        if error:
            return error
        if nuevo == self.inst:
            return None
        cambia_origen = nuevo.origen != self.inst.origen
        await self._soltar_salida()
        if cambia_origen and nuevo.origen == "real" and self.ajustes.modo != "apagado":
            self.ajustes = self.ajustes.cambiar({"modo": "apagado"})[0]
            self.ajustes.guardar(self.datos / "ajustes.json")
            self.reg.anadir("ajuste", "Modo: Apagado al pasar al MA01 real. Pásalo a Automático cuando la instalación esté comprobada.")
        self.reg.anadir("ajuste", "Origen de los datos: " + ("Simulador. El complemento deja de conectarse al MA01."
                                                             if nuevo.origen == "simulador" else "MA01 real. El simulador se apaga.")
                        if cambia_origen else "Configuración de la instalación guardada (Avanzado).")
        await self._cerrar_cliente()
        self.inst = nuevo
        nuevo.guardar(self.datos / "instalacion.json")
        self._montar()
        return None

    def orden_simulador(self, d: dict) -> str | None:
        if not self.sim:
            return "El simulador no está activo."
        s = self.sim
        for k, v in d.items():
            if k in ("grifos", "lluvia"):
                try:
                    v = max(0, min(100, int(v)))
                except (TypeError, ValueError):
                    return f"Valor no válido en {k}."
                setattr(s, k, v)
                self.reg.anadir("sim", f"Simulador: {'grifos abiertos' if k == 'grifos' else 'lluvia'} al {v} %.")
            elif k == "velocidad":
                if v not in VELOCIDADES:
                    return "Velocidad no válida."
                s.velocidad = v
            elif k in ("averia_nivel", "averia_presion", "sin_comunicacion", "sin_corriente"):
                if not isinstance(v, bool):
                    return f"Valor no válido en {k}."
                setattr(s, k, v)
                textos = {
                    "averia_nivel": ("se corta el cable del sensor de nivel (0 mA)", "el sensor de nivel vuelve a dar señal"),
                    "averia_presion": ("se corta el cable del sensor de presión (0 mA)", "el sensor de presión vuelve a dar señal"),
                    "sin_comunicacion": ("se corta la comunicación con el MA01", "vuelve la comunicación"),
                    "sin_corriente": ("el MA01 se queda sin corriente; su relé cae", "vuelve la corriente al MA01; arranca con el relé apagado"),
                }
                self.reg.anadir("sim", f"Simulador: {textos[k][0 if v else 1]}.")
            elif k == "accion" and v == "vaciar":
                s.vaciar()
                self.reg.anadir("sim", "Simulador: el depósito baja a 26 cm.")
            elif k == "accion" and v == "reiniciar":
                self.listo = False
                self._proximo_intento = float("-inf")
                self.reg.anadir("sim", "Simulador: se reinicia el control.")
            else:
                return "Orden del simulador desconocida."
        return None

    async def probar_conexion(self, datos: dict | None = None) -> str:
        """Prueba la conexión con los datos del formulario (sin guardar ni cambiar de origen)."""
        campos = {k: v for k, v in (datos or {}).items() if k in ("host", "puerto", "direccion")}
        if not campos and self.sim:
            return "Escribe la IP del DR134 y la dirección del MA01 para probar la conexión."
        inst, error = self.inst.cambiar({**campos, "origen": "real"})
        if error:
            return error
        ma = self.fabrica(inst)
        try:
            modelo = await asyncio.wait_for(ma.modelo(), 5)
        except FALLOS:
            return f"Sin respuesta de {inst.host}:{inst.puerto} (dirección {inst.direccion})."
        finally:
            cliente = getattr(ma, "cliente", None)
            if cliente is not None and hasattr(cliente, "cerrar") and ma is not self.ma01:
                try:
                    await cliente.cerrar()
                except Exception:   # noqa: BLE001
                    pass
        return f"Responde {modelo} en la dirección {inst.direccion}."


# ---------- tareas de larga duración ----------
async def bucle_control(app: Aplicacion) -> None:
    while True:
        inicio = time.monotonic()
        try:
            await app.ciclo()
        except Exception:   # noqa: BLE001 - el control no puede morir por un error inesperado
            log.exception("error en el ciclo de control")
        await asyncio.sleep(max(0.0, app.periodo - (time.monotonic() - inicio)))


async def bucle_mqtt(app: Aplicacion) -> None:
    import aiomqtt
    host = os.environ.get("MQTT_HOST", "core-mosquitto")
    puerto = int(os.environ.get("MQTT_PORT", "1883"))
    usuario = os.environ.get("MQTT_USER") or None
    clave = os.environ.get("MQTT_PASSWORD") or None
    while True:
        try:
            async with aiomqtt.Client(host, puerto, username=usuario, password=clave, identifier="llars_pluviales",
                                      will=aiomqtt.Will(mqtt_pub.TOPIC_DISPONIBLE, "offline", retain=True)) as c:
                pub = mqtt_pub.Publicador(c)
                await pub.descubrir()
                await pub.disponible("online")
                log.info("MQTT conectado a %s:%s", host, puerto)

                async def recibir():
                    async for m in c.messages:
                        await app.mando_mqtt(str(m.topic), m.payload.decode("utf-8", "replace"))

                tarea = asyncio.create_task(recibir())
                enviados, t_envio, firma_img, t_img = {}, {}, None, float("-inf")
                try:
                    while True:
                        ahora = time.monotonic()
                        for k, val in mqtt_pub.pendientes(mqtt_pub.estados(app.vista_mqtt()), enviados, t_envio, ahora).items():
                            await pub.publicar(k, val)
                            enviados[k], t_envio[k] = val, ahora
                        firma = app.firma_esquema()
                        if firma != firma_img and ahora - t_img >= 30:
                            await pub.publicar("esquema", app.esquema("ancho"))
                            await pub.publicar("esquema_vertical", app.esquema("vertical"))
                            firma_img, t_img = firma, time.monotonic()
                        if tarea.done():
                            tarea.result()
                        await asyncio.sleep(1)
                finally:
                    tarea.cancel()
        except aiomqtt.MqttError as e:
            log.warning("MQTT: %s; reintento en 5 s", e)
        except Exception:   # noqa: BLE001
            log.exception("MQTT: error inesperado; reintento en 5 s")
        await asyncio.sleep(5)


async def principal() -> None:
    from aiohttp import web

    from .api import crear_app
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    app = Aplicacion(os.environ.get("PLUVIALES_DATOS", "/data"))
    log.info("Llars Pluviales: origen %s, modo %s", app.inst.origen, app.ajustes.modo)
    web_app = crear_app(app, Path(__file__).resolve().parent.parent / "ui")
    runner = web.AppRunner(web_app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PLUVIALES_PUERTO", "8099"))).start()
    await asyncio.gather(bucle_control(app), bucle_mqtt(app))
