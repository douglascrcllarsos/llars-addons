"""Hace importable el paquete `pluviales` (pluviales/rootfs/app) en los tests."""
import sys
from pathlib import Path

APP = Path(__file__).resolve().parents[2] / "pluviales" / "rootfs" / "app"
sys.path.insert(0, str(APP))
