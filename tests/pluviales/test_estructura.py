from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parents[2] / "pluviales"


def test_config_yaml():
    cfg = yaml.safe_load((RAIZ / "config.yaml").read_text(encoding="utf-8"))
    assert cfg["slug"] == "pluviales"
    assert cfg["services"] == ["mqtt:need"]
    assert "image" not in cfg, "build local: sin imagen prefabricada"
    assert cfg["ingress"] is True and cfg["ingress_port"] == 8099
    assert cfg["panel_title"] == "Pluviales"
    assert cfg["options"] == {} and cfg["schema"] == {}
    assert str(cfg["version"]).endswith("-beta")


def test_ficheros_arranque():
    assert (RAIZ / "Dockerfile").is_file()
    assert (RAIZ / "rootfs" / "run.sh").is_file()


@pytest.mark.xfail(reason="se crean en las tareas 7 y 8", strict=True)
def test_app_y_panel():
    assert (RAIZ / "rootfs" / "app" / "pluviales" / "__main__.py").is_file()
    assert (RAIZ / "rootfs" / "app" / "ui" / "index.html").is_file()
