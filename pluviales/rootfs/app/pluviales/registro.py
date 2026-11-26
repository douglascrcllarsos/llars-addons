"""Registro de lo que pasa (pestaña Registro): jsonl en /data, acotado."""
import json
import time
from pathlib import Path

TIPOS = ("bomba", "aviso", "ajuste", "sim")


class Registro:
    def __init__(self, ruta, maximo: int = 500):
        self.ruta = Path(ruta)
        self.maximo = maximo
        self._lineas: list[dict] = []
        try:
            for linea in self.ruta.read_text(encoding="utf-8").splitlines():
                try:
                    e = json.loads(linea)
                except ValueError:
                    continue
                if isinstance(e, dict) and {"ts", "tipo", "texto"} <= e.keys():
                    self._lineas.append(e)
        except OSError:
            pass
        self._lineas = self._lineas[-maximo:]

    def anadir(self, tipo: str, texto: str, ts: float | None = None) -> dict:
        e = {"ts": time.time() if ts is None else ts, "tipo": tipo, "texto": texto}
        self._lineas.append(e)
        try:
            if len(self._lineas) > self.maximo:
                self._lineas = self._lineas[-self.maximo:]
                self.ruta.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in self._lineas), encoding="utf-8")
            else:
                with self.ruta.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(e, ensure_ascii=False) + "\n")
        except OSError:
            pass   # el registro no puede parar el control
        return e

    def lineas(self, n: int = 200, tipo: str | None = None, q: str | None = None) -> list[dict]:
        out = []
        for e in reversed(self._lineas):
            if tipo and e["tipo"] != tipo:
                continue
            if q and q.lower() not in e["texto"].lower():
                continue
            out.append(e)
            if len(out) >= n:
                break
        return out
