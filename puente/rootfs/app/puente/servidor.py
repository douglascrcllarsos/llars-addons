"""Puente entre la red de la casa y el conversor RS-485 de la aerotermia.

- Cada cliente se identifica con «AUTH <token>» antes de recibir o enviar nada.
- Del bus al cliente pasa todo, byte a byte.
- Del cliente al bus solo pasan tramas NASA bien formadas: las de lectura
  siempre; las de escritura, solo si el puente lo permite. Salen de una en una,
  con una pausa entre ellas, para no pisar al control de la casa.
- Una sola conexión con el conversor, abierta mientras haya algún cliente.
"""
import asyncio
import hmac
import logging
from dataclasses import dataclass

from . import nasa

log = logging.getLogger("puente")

TOKEN_MIN = 16
SIN_IDENTIFICAR_MAX = 8         # conexiones a la vez que aún no han dado el token
PENDIENTE_MAX = 4096            # bytes de cliente sin formar trama antes de tirarlos
COLA_SALIDA_MAX = 256 * 1024    # bytes sin recoger antes de soltar a un cliente lento


@dataclass
class Config:
    token: str
    conversor_host: str = "192.168.50.10"
    conversor_puerto: int = 8899
    permitir_escritura: bool = False
    max_clientes: int = 4
    pausa_entre_tramas: float = 0.3     # segundos entre dos tramas hacia el bus
    espera_token: float = 5.0           # segundos para identificarse
    castigo: float = 2.0                # segundos antes de contestar a un token malo
    cola_max: int = 32                  # tramas de cliente en espera de salir

    def comprobar(self):
        if len(self.token) < TOKEN_MIN:
            raise ValueError(f"el token debe tener al menos {TOKEN_MIN} caracteres")
        if any(c.isspace() for c in self.token):
            raise ValueError("el token no puede llevar espacios")


class Puente:
    def __init__(self, cfg: Config, abrir=asyncio.open_connection):
        cfg.comprobar()
        self.cfg = cfg
        self._abrir = abrir
        self._clientes: dict[asyncio.StreamWriter, str] = {}
        self._sin_identificar = 0
        self._cola: asyncio.Queue = asyncio.Queue(cfg.cola_max)
        self._bus: asyncio.StreamWriter | None = None
        self._tarea_bus: asyncio.Task | None = None
        self._tarea_envio: asyncio.Task | None = None
        self.stats = {"lecturas": 0, "escrituras": 0, "rechazadas": 0, "basura": 0,
                      "cola_llena": 0, "tokens_malos": 0, "reconexiones": 0}

    # ---------- clientes ----------

    async def atender(self, lector: asyncio.StreamReader, escritor: asyncio.StreamWriter):
        ip = (escritor.get_extra_info("peername") or ("?",))[0]
        try:
            if not await self._identificar(lector, escritor, ip):
                return
            self._clientes[escritor] = ip
            log.info("cliente %s conectado (%d en total)", ip, len(self._clientes))
            self._arrancar()
            await self._leer_cliente(lector, ip)
        except (ConnectionError, asyncio.IncompleteReadError):
            pass
        finally:
            if self._clientes.pop(escritor, None) is not None:
                log.info("cliente %s desconectado (%d en total) · %s", ip, len(self._clientes), self.stats)
            await self._cerrar(escritor)
            if not self._clientes:
                await self._parar()

    async def _identificar(self, lector, escritor, ip) -> bool:
        if self._sin_identificar >= SIN_IDENTIFICAR_MAX:
            return False
        self._sin_identificar += 1
        try:
            try:
                linea = await asyncio.wait_for(lector.readuntil(b"\n"), self.cfg.espera_token)
            except (asyncio.TimeoutError, asyncio.LimitOverrunError, asyncio.IncompleteReadError):
                linea = b""
            esperado = b"AUTH " + self.cfg.token.encode()
            if not hmac.compare_digest(linea.rstrip(b"\r\n"), esperado):
                self.stats["tokens_malos"] += 1
                log.warning("cliente %s rechazado: token incorrecto o ausente", ip)
                await asyncio.sleep(self.cfg.castigo)
                escritor.write(b"ERR token\n")
                await escritor.drain()
                return False
        finally:
            self._sin_identificar -= 1
        if len(self._clientes) >= self.cfg.max_clientes:
            log.warning("cliente %s rechazado: ya hay %d conectados", ip, len(self._clientes))
            escritor.write(b"ERR ocupado\n")
            await escritor.drain()
            return False
        escritor.write(b"OK\n")
        await escritor.drain()
        return True

    async def _leer_cliente(self, lector, ip):
        pendiente = b""
        while True:
            datos = await lector.read(4096)
            if not datos:
                return
            tramas, pendiente, basura = nasa.trocear(pendiente + datos)
            if len(pendiente) > PENDIENTE_MAX:
                basura += len(pendiente)
                pendiente = b""
            self.stats["basura"] += basura
            for trama in tramas:
                self._encolar(trama, ip)

    def _encolar(self, trama: bytes, ip: str):
        if not nasa.crc_correcto(trama):
            self.stats["basura"] += len(trama)
            return
        tipo = nasa.tipo_de_dato(trama)
        if tipo == nasa.LECTURA:
            clave = "lecturas"
        elif tipo in (nasa.ESCRITURA, nasa.PETICION) and self.cfg.permitir_escritura:
            clave = "escrituras"
        else:
            self.stats["rechazadas"] += 1
            log.warning("trama de %s rechazada (tipo %d): %s", ip, tipo, trama.hex(" "))
            return
        try:
            self._cola.put_nowait((trama, ip, clave))
        except asyncio.QueueFull:
            self.stats["cola_llena"] += 1

    # ---------- conversor ----------

    def _arrancar(self):
        if self._tarea_bus is None:
            self._tarea_bus = asyncio.create_task(self._bucle_bus())
            self._tarea_envio = asyncio.create_task(self._bucle_envio())

    async def _parar(self):
        tareas = [t for t in (self._tarea_bus, self._tarea_envio) if t is not None]
        self._tarea_bus = self._tarea_envio = None
        for t in tareas:
            t.cancel()
        await asyncio.gather(*tareas, return_exceptions=True)
        while not self._cola.empty():
            self._cola.get_nowait()

    async def _bucle_bus(self):
        espera = 1.0
        while True:
            escritor = None
            try:
                lector, escritor = await asyncio.wait_for(
                    self._abrir(self.cfg.conversor_host, self.cfg.conversor_puerto), 10)
                self._bus = escritor
                espera = 1.0
                log.info("conectado al conversor %s:%d", self.cfg.conversor_host, self.cfg.conversor_puerto)
                while True:
                    datos = await lector.read(4096)
                    if not datos:
                        raise ConnectionError("el conversor cerró la conexión")
                    self._repartir(datos)
            except asyncio.CancelledError:
                raise
            except (OSError, asyncio.TimeoutError) as e:
                self.stats["reconexiones"] += 1
                log.warning("conversor: %s; reintento en %.0f s", e or type(e).__name__, espera)
            finally:
                self._bus = None
                if escritor is not None:
                    await self._cerrar(escritor)
            await asyncio.sleep(espera)
            espera = min(espera * 2, 30)

    def _repartir(self, datos: bytes):
        for escritor, ip in list(self._clientes.items()):
            if escritor.transport.get_write_buffer_size() > COLA_SALIDA_MAX:
                log.warning("cliente %s no recoge los datos: desconectado", ip)
                escritor.transport.abort()
                continue
            escritor.write(datos)

    async def _bucle_envio(self):
        while True:
            trama, ip, clave = await self._cola.get()
            bus = self._bus
            if bus is None:
                continue                # sin conversor: la trama se pierde, como en el bus
            try:
                bus.write(trama)
                await bus.drain()
            except OSError:
                continue
            self.stats[clave] += 1
            if clave == "escrituras":
                log.info("ESCRITURA de %s: %s", ip, ", ".join(
                    f"0x{r:04X}={v.hex()}" for r, v in nasa.mensajes(trama)))
            await asyncio.sleep(self.cfg.pausa_entre_tramas)

    @staticmethod
    async def _cerrar(escritor):
        try:
            escritor.close()
            await escritor.wait_closed()
        except (OSError, asyncio.CancelledError):
            pass


async def servir(cfg: Config, host="0.0.0.0", puerto=8899):
    puente = Puente(cfg)
    servidor = await asyncio.start_server(puente.atender, host, puerto, limit=1024)
    log.info("puente NASA escuchando en el puerto %d → %s:%d (escritura %s)", puerto,
             cfg.conversor_host, cfg.conversor_puerto,
             "permitida" if cfg.permitir_escritura else "bloqueada")
    async with servidor:
        await servidor.serve_forever()
