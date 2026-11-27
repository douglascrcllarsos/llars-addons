"""Máquina de estados de la bomba. Pura: el tiempo entra por parámetro.

Estados: apagado, espera, marcha, nivel_bajo (ver spec, «Máquina de estados»).
- Presión con ventana: arranca si presión < arranque; para si presión lleva el
  retardo en la parada seguido ≥ paro (si baja, la cuenta vuelve a cero) y ya ha
  cumplido la marcha mínima.
- Nivel con ventana: por debajo del mínimo para al momento; no deja arrancar
  hasta el rearme.
- Paro mínimo: parada, no vuelve a arrancar antes.
- Apagado, nivel bajo y sensor averiado paran al momento.
- Sin lectura (fallo de comunicación) no se decide nada: se repite la decisión.
- Relé leído apagado en marcha, después de haberlo leído encendido: paro
  inesperado (MA01 reiniciado), cuenta como paro.
"""
from dataclasses import dataclass

from .ajustes import Ajustes


@dataclass(frozen=True)
class Lectura:
    nivel: float | None        # cm; None si el sensor está averiado
    presion: float | None      # bar; None si el sensor está averiado
    averia_nivel: bool
    averia_presion: bool
    rele_on: bool              # salida del contactor leída en el MA01


@dataclass(frozen=True)
class Decision:
    bomba: bool
    estado: str
    motivo: str | None = None  # solo cuando cambia el estado


def _n(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


class Control:
    def __init__(self, ahora: float, estado: str = "espera"):
        self.estado = estado
        self.t_marcha = float("-inf")
        self.t_paro = ahora              # el paro mínimo cuenta desde el arranque
        self.nivel_bajo = False
        self.confirmado = False          # relé leído encendido en esta marcha
        self.t_presion_alta = None       # desde cuándo la presión está ≥ paro en marcha
        self._ultima = Decision(False, estado)

    def paso(self, ahora: float, a: Ajustes, lec: Lectura | None) -> Decision:
        if lec is None:
            self._ultima = Decision(self._ultima.bomba, self.estado)
            return self._ultima

        if not lec.averia_nivel:
            if lec.nivel < a.nivel_minimo:
                self.nivel_bajo = True
            elif self.nivel_bajo and lec.nivel >= a.nivel_rearme:
                self.nivel_bajo = False

        prev, nuevo, motivo = self.estado, self.estado, None
        if a.modo == "apagado":
            nuevo, motivo = "apagado", "Modo Apagado: la bomba no arranca."
        elif self.nivel_bajo:
            nuevo = "nivel_bajo"
            motivo = (f"Nivel {_n(lec.nivel, 0)} cm por debajo del mínimo ({_n(a.nivel_minimo, 0)} cm): paro."
                      if lec.nivel is not None and lec.nivel < a.nivel_minimo else "Nivel bajo.")
        elif lec.averia_nivel or lec.averia_presion:
            nuevo = "espera"
            motivo = f"Sensor de {'nivel' if lec.averia_nivel else 'presión'} averiado: paro."
        elif prev == "marcha":
            if self.confirmado and not lec.rele_on:
                nuevo, motivo = "espera", "Paro inesperado: la salida se ha leído apagada sin haberla mandado."
            else:
                if lec.presion < a.presion_paro:
                    self.t_presion_alta = None
                elif self.t_presion_alta is None:
                    self.t_presion_alta = ahora
                if (self.t_presion_alta is not None and ahora - self.t_presion_alta >= a.retardo_paro_s
                        and ahora - self.t_marcha >= a.marcha_min_s):
                    nuevo = "espera"
                    motivo = (f"Presión {_n(lec.presion)} bar ≥ paro ({_n(a.presion_paro)} bar) "
                              f"durante {a.retardo_paro_s} s, tras {int(ahora - self.t_marcha)} s de marcha: paro.")
        else:
            nuevo = "espera"
            if prev == "nivel_bajo":
                motivo = f"Nivel {_n(lec.nivel, 0)} cm ≥ rearme ({_n(a.nivel_rearme, 0)} cm): se permite arrancar."
            elif prev == "apagado":
                motivo = "Modo Automático: en espera."
            if lec.presion < a.presion_arranque and ahora - self.t_paro >= a.paro_min_s:
                nuevo = "marcha"
                motivo = f"Presión {_n(lec.presion)} bar < arranque ({_n(a.presion_arranque)} bar): arranque."

        if nuevo != "marcha":
            self.t_presion_alta = None
        if nuevo != prev:
            if prev == "marcha":
                self.t_paro = ahora
            if nuevo == "marcha":
                self.t_marcha = ahora
                self.confirmado = False
            self.estado = nuevo
        else:
            motivo = None
        if self.estado == "marcha" and lec.rele_on:
            self.confirmado = True

        self._ultima = Decision(self.estado == "marcha", self.estado, motivo)
        return self._ultima

    def segundos_para(self, ahora: float, a: Ajustes) -> tuple[float, float]:
        """(marcha mínima que falta, paro mínimo que falta), para la frase del panel."""
        return (max(0.0, a.marcha_min_s - (ahora - self.t_marcha)),
                max(0.0, a.paro_min_s - (ahora - self.t_paro)))

    def retardo_falta(self, ahora: float, a: Ajustes) -> float | None:
        """Segundos del retardo en la parada que faltan, o None si no se está contando."""
        if self.estado != "marcha" or self.t_presion_alta is None:
            return None
        return max(0.0, a.retardo_paro_s - (ahora - self.t_presion_alta))
