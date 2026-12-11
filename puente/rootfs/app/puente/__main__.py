"""Arranque del complemento: lee /data/options.json y sirve el puente."""
import asyncio
import json
import logging
import sys
from pathlib import Path

from .servidor import Config, servir

OPCIONES = Path("/data/options.json")


def cargar(ruta: Path = OPCIONES) -> Config:
    o = json.loads(ruta.read_text(encoding="utf-8"))
    return Config(
        token=str(o.get("token", "")),
        conversor_host=o.get("conversor_host", "192.168.50.10"),
        conversor_puerto=int(o.get("conversor_puerto", 8899)),
        permitir_escritura=bool(o.get("permitir_escritura", False)),
        max_clientes=int(o.get("max_clientes", 4)),
        pausa_entre_tramas=int(o.get("pausa_entre_tramas_ms", 300)) / 1000,
    )


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        datefmt="%Y-%m-%d %H:%M:%S")
    try:
        cfg = cargar()
        cfg.comprobar()
    except (OSError, ValueError) as e:
        logging.error("configuración no válida: %s", e)
        sys.exit(1)
    asyncio.run(servir(cfg))


if __name__ == "__main__":
    main()
