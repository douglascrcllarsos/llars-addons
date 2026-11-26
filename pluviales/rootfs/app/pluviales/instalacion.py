"""Datos de la instalación (pestaña Avanzado): origen, conexión, sensores y salida."""
from dataclasses import asdict, dataclass, fields

from .persistencia import escribir_json, leer_json


@dataclass(frozen=True)
class Instalacion:
    origen: str = "simulador"      # 'simulador' | 'real'
    host: str = ""
    puerto: int = 502
    direccion: int = 32
    ai_nivel: int = 1              # 1-4, como en la etiqueta del módulo
    nivel_4ma: float = 0
    nivel_20ma: float = 250        # cm
    ai_presion: int = 2
    presion_4ma: float = 0
    presion_20ma: float = 10       # bar
    rele: int = 1                  # DO1-DO4

    def validar(self) -> str | None:
        if self.origen not in ("simulador", "real"):
            return "El origen de los datos tiene que ser Simulador o MA01 real."
        if self.origen == "real" and not self.host.strip():
            return "Falta la IP del conversor DR134."
        if not 1 <= self.puerto <= 65535:
            return "El puerto tiene que estar entre 1 y 65535."
        if not 1 <= self.direccion <= 247:
            return "La dirección del MA01 tiene que estar entre 1 y 247."
        for nombre, v in (("del sensor de nivel", self.ai_nivel), ("del sensor de presión", self.ai_presion)):
            if not 1 <= v <= 4:
                return f"La entrada {nombre} tiene que ser AI1-AI4."
        if self.ai_nivel == self.ai_presion:
            return "El sensor de nivel y el de presión no pueden ir en la misma entrada."
        if self.nivel_4ma == self.nivel_20ma or self.presion_4ma == self.presion_20ma:
            return "En el rango de un sensor, el valor a 20 mA tiene que ser distinto del de 4 mA."
        if not 1 <= self.rele <= 4:
            return "La salida del contactor tiene que ser DO1-DO4."
        return None

    def cambiar(self, datos: dict) -> tuple["Instalacion", str | None]:
        return _cambiar(self, datos)

    def guardar(self, ruta) -> None:
        escribir_json(ruta, asdict(self))

    @classmethod
    def cargar(cls, ruta) -> "Instalacion":
        datos = leer_json(ruta)
        if datos is None:
            return cls()
        nuevo, error = cls().cambiar(datos)
        return cls() if error else nuevo


def _cambiar(obj, datos: dict):
    """Aplica `datos` (del panel, de HA o del disco) con tipos y validación."""
    tipos = {f.name: f.type for f in fields(obj)}
    valores = asdict(obj)
    for k, v in datos.items():
        if k not in tipos:
            return obj, f"Campo desconocido: {k}."
        try:
            t = tipos[k]
            if t in (float, "float"):
                valores[k] = float(str(v).replace(",", "."))
            elif t in (int, "int"):
                f = float(str(v).replace(",", "."))
                if f != int(f):
                    raise ValueError
                valores[k] = int(f)
            else:
                valores[k] = str(v)
        except (TypeError, ValueError):
            return obj, f"Valor no válido en {k}: {v!r}."
    nuevo = type(obj)(**valores)
    error = nuevo.validar()
    return (obj, error) if error else (nuevo, None)
