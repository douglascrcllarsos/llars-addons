"""MA01 de mentira para la beta: misma interfaz que ma01.MA01, sin red.

Física sencilla (por segundo de tiempo simulado):
- la bomba, si su salida está encendida y queda agua, sube la presión y vacía el depósito;
- los grifos abiertos bajan la presión; la lluvia llena el depósito.
Las averías y los cortes se provocan desde el panel.
"""
from .cliente import ErrorConexion
from .instalacion import Instalacion

SUBIDA_BOMBA = 0.16        # bar/s con la bomba en marcha
BAJADA_GRIFOS = 0.22       # bar/s con todos los grifos abiertos
FUGA = 0.01                # bar/s
VACIADO_BOMBA = 0.3        # cm/s
LLENADO_LLUVIA = 1.5       # cm/s con lluvia al 100 %
PRESION_MAX = 6.0
NIVEL_SIN_AGUA = 2.0       # cm: por debajo la bomba no saca agua


class MA01Simulado:
    def __init__(self, inst: Instalacion):
        self.inst = inst
        self.nivel = 182.0
        self.presion = 2.6
        self.grifos = 30           # %
        self.lluvia = 0            # %
        self.velocidad = 1          # tiempo real; ×5 y ×20 se eligen en el panel
        self.averia_nivel = False
        self.averia_presion = False
        self.sin_comunicacion = False
        self._sin_corriente = False
        self.reles = [False] * 4
        self.modo_do = [0] * 4

    @property
    def sin_corriente(self) -> bool:
        return self._sin_corriente

    @sin_corriente.setter
    def sin_corriente(self, v: bool) -> None:
        self._sin_corriente = v
        if v:
            self.reles = [False] * 4     # sin corriente caen los relés; al volver arrancan apagados

    def _comprobar(self) -> None:
        if self.sin_corriente:
            raise ErrorConexion("simulador: el MA01 no tiene corriente")
        if self.sin_comunicacion:
            raise ErrorConexion("simulador: sin comunicación")

    @property
    def bombea(self) -> bool:
        return self.reles[self.inst.rele - 1] and self.nivel > NIVEL_SIN_AGUA

    def avanzar(self, dt: float) -> None:
        b = 1 if self.bombea else 0
        self.presion += dt * (b * SUBIDA_BOMBA - self.grifos / 100 * BAJADA_GRIFOS - FUGA)
        self.presion = min(PRESION_MAX, max(0.0, self.presion))
        self.nivel += dt * (-b * VACIADO_BOMBA + self.lluvia / 100 * LLENADO_LLUVIA)
        self.nivel = min(max(self.inst.nivel_4ma, self.inst.nivel_20ma), max(0.0, self.nivel))

    def vaciar(self) -> None:
        self.nivel = 26.0
        self.lluvia = 0

    # --- interfaz de ma01.MA01 ---
    async def modelo(self) -> str:
        self._comprobar()
        return "MA01-XACX0440"

    async def leer_ai_ma(self, canales: int = 4) -> list[float]:
        self._comprobar()
        ma = [0.0] * 4
        i = self.inst

        def a_ma(v, v4, v20):
            return round(4 + 16 * (v - v4) / (v20 - v4), 3)

        ma[i.ai_nivel - 1] = 0.0 if self.averia_nivel else a_ma(self.nivel, i.nivel_4ma, i.nivel_20ma)
        ma[i.ai_presion - 1] = 0.0 if self.averia_presion else a_ma(self.presion, i.presion_4ma, i.presion_20ma)
        return ma[:canales]

    async def leer_reles(self) -> list[bool]:
        self._comprobar()
        return list(self.reles)

    async def rele(self, n: int, on: bool) -> None:
        self._comprobar()
        self.reles[n] = on

    async def configurar(self, rele: int) -> None:
        self._comprobar()
        self.modo_do[rele] = 0

    async def configuracion_ok(self, rele: int) -> bool:
        self._comprobar()
        return self.modo_do[rele] == 0
