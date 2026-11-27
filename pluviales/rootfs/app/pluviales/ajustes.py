"""Ajustes del día a día (Panel y HA): modo, umbrales y tiempos mínimos."""
from dataclasses import asdict, dataclass

from .instalacion import _cambiar
from .persistencia import escribir_json, leer_json

MODOS = ("apagado", "automatico")


@dataclass(frozen=True)
class Ajustes:
    modo: str = "apagado"
    presion_arranque: float = 2.0
    presion_paro: float = 3.0
    nivel_minimo: float = 30
    nivel_rearme: float = 50
    marcha_min_s: int = 15
    paro_min_s: int = 5
    retardo_paro_s: int = 10

    def validar(self) -> str | None:
        if self.modo not in MODOS:
            return "El modo tiene que ser Apagado o Automático."
        if min(self.presion_arranque, self.presion_paro, self.nivel_minimo, self.nivel_rearme) < 0:
            return "Los umbrales no pueden ser negativos."
        if self.presion_arranque >= self.presion_paro:
            return "La presión de arranque tiene que ser menor que la de paro."
        if self.nivel_minimo >= self.nivel_rearme:
            return "El nivel mínimo tiene que ser menor que el de rearme."
        for nombre, v in (("marcha mínima", self.marcha_min_s), ("paro mínimo", self.paro_min_s),
                          ("retardo en la parada", self.retardo_paro_s)):
            if not 0 <= v <= 600:
                return f"El {nombre} tiene que estar entre 0 y 600 s."
        return None

    def cambiar(self, datos: dict) -> tuple["Ajustes", str | None]:
        return _cambiar(self, datos)

    def guardar(self, ruta) -> None:
        escribir_json(ruta, asdict(self))

    @classmethod
    def cargar(cls, ruta) -> "Ajustes":
        datos = leer_json(ruta)
        if datos is None:
            return cls()
        nuevo, error = cls().cambiar(datos)
        return cls() if error else nuevo
