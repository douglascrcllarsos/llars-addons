"""Driver del MA01 clásico (MA01-XACX0440 / MA01-AACX2240) por Modbus RTU.

Toda escritura de configuración se relee: el módulo acepta escrituras que no
aplica (comprobado en el banco el 23/11).
"""
from . import modbus as m

REG_MODELO = 0x07D0
COIL_AL_ENCENDER = 0x0064   # estado de cada DO al dar corriente al módulo
REG_MODO_DO = 0x0578        # 0 normal, 1 pulso, 2 seguir DI
REG_RANGO_AI = 0x04B2       # 0 = 0-20 mA (deja ver < 4 mA: cable cortado)
REG_AI_UA = 0x0064          # input registers: corriente en µA


class ErrorConfiguracion(Exception):
    pass


class MA01:
    def __init__(self, cliente, direccion: int):
        self.cliente = cliente
        self.dir = direccion

    async def _descartar(self) -> None:
        """Tras una trama rota se cierra el socket: los bytes sobrantes desplazarían
        todas las respuestas siguientes y el control quedaría ciego."""
        cerrar = getattr(self.cliente, "cerrar", None)
        if cerrar is not None:
            await cerrar()

    async def _leer(self, fc: int, inicio: int, cantidad: int):
        p = m.peticion_leer(self.dir, fc, inicio, cantidad)
        r = await self.cliente.consultar(p, m.longitud_respuesta(fc, cantidad))
        try:
            return m.parsear_bits(r, self.dir, cantidad) if fc == 1 else m.parsear_registros(r, self.dir, fc, cantidad)
        except m.RespuestaInvalida:
            await self._descartar()
            raise

    async def _escribir(self, peticion: bytes) -> None:
        r = await self.cliente.consultar(peticion, 8)
        try:
            m.comprobar_eco(r, peticion)
        except m.RespuestaInvalida:
            await self._descartar()
            raise

    async def modelo(self) -> str:
        regs = await self._leer(3, REG_MODELO, 8)
        texto = b"".join(r.to_bytes(2, "big") for r in regs)
        fin = next((i for i, b in enumerate(texto) if not 32 <= b < 127), len(texto))
        return texto[:fin].decode("ascii")

    async def leer_ai_ma(self, canales: int = 4) -> list[float]:
        return [ua / 1000 for ua in await self._leer(4, REG_AI_UA, canales)]

    async def leer_reles(self) -> list[bool]:
        return await self._leer(1, 0, 4)

    async def rele(self, n: int, on: bool) -> None:
        await self._escribir(m.peticion_coil(self.dir, n, on))

    async def configurar(self, rele: int) -> None:
        """Salida `rele` (0-3) en modo normal y apagada al encender; AI en 0-20 mA."""
        await self._escribir(m.peticion_registro(self.dir, REG_MODO_DO + rele, 0))
        await self._escribir(m.peticion_coil(self.dir, COIL_AL_ENCENDER + rele, False))
        await self._escribir(m.peticion_registro(self.dir, REG_RANGO_AI, 0))
        if not await self.configuracion_ok(rele):
            raise ErrorConfiguracion(f"el MA01 no ha guardado la configuración de DO{rele + 1}")

    async def configuracion_ok(self, rele: int) -> bool:
        modo = (await self._leer(3, REG_MODO_DO + rele, 1))[0]
        rango = (await self._leer(3, REG_RANGO_AI, 1))[0]
        al_encender = (await self._leer(1, COIL_AL_ENCENDER + rele, 1))[0]
        return modo == 0 and rango == 0 and not al_encender
