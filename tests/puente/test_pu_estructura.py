from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[2] / "puente"


def test_config_yaml_valido():
    cfg = yaml.safe_load((RAIZ / "config.yaml").read_text(encoding="utf-8"))
    assert cfg["slug"] == "puente"
    assert "image" not in cfg, "build local: sin imagen prefabricada"
    # red del host: el registro de escrituras apunta la IP real del cliente
    assert cfg["host_network"] is True and "ports" not in cfg
    # el token es obligatorio y no tiene valor por defecto: sin él no arranca
    assert cfg["schema"]["token"] == "password"
    assert "token" not in cfg["options"]
    # por defecto no se escribe
    assert cfg["options"]["permitir_escritura"] is False
    assert set(cfg["options"]) | {"token"} == set(cfg["schema"])


def test_ficheros_arranque():
    assert (RAIZ / "Dockerfile").is_file()
    assert (RAIZ / "rootfs" / "app" / "puente" / "__main__.py").is_file()
