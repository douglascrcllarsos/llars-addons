import json

from pluviales import mqtt_pub as mp
from pluviales.registro import Registro


def test_registro_guarda_y_filtra(tmp_path):
    r = Registro(tmp_path / "registro.jsonl", maximo=5)
    r.anadir("bomba", "Arranque", ts=1)
    r.anadir("aviso", "Sensor de nivel averiado", ts=2)
    r.anadir("ajuste", "Presión de paro: 3,0 → 3,5 bar", ts=3)
    assert [e["texto"] for e in r.lineas()] == ["Presión de paro: 3,0 → 3,5 bar", "Sensor de nivel averiado", "Arranque"]
    assert [e["tipo"] for e in r.lineas(tipo="bomba")] == ["bomba"]
    assert len(r.lineas(q="nivel")) == 1
    assert len(Registro(tmp_path / "registro.jsonl").lineas()) == 3     # persiste


def test_registro_acotado(tmp_path):
    r = Registro(tmp_path / "registro.jsonl", maximo=5)
    for i in range(20):
        r.anadir("bomba", f"n{i}", ts=i)
    assert len(r.lineas(n=100)) == 5 and r.lineas()[0]["texto"] == "n19"
    assert len((tmp_path / "registro.jsonl").read_text().splitlines()) <= 6


def test_registro_tolera_lineas_rotas(tmp_path):
    ruta = tmp_path / "registro.jsonl"
    ruta.write_text('{"ts": 1, "tipo": "bomba", "texto": "ok"}\nbasura\n')
    assert [e["texto"] for e in Registro(ruta).lineas()] == ["ok"]


def test_descubrimiento():
    msgs = mp.mensajes_descubrimiento()
    cfgs = [json.loads(p) for _, p in msgs]
    uids = [c["unique_id"] for c in cfgs]
    assert len(uids) == len(set(uids)) == 17
    for (topic, _), c in zip(msgs, cfgs):
        assert topic == f"homeassistant/{topic.split('/')[1]}/{c['unique_id']}/config"
        assert c["device"]["name"] == "Llars Pluviales"
        dominio = topic.split("/")[1]
        assert "object_id" not in c, "object_id deja de funcionar en HA 2026.4"
        assert c["default_entity_id"] == f"{dominio}.pluviales_{c['unique_id'].removeprefix('llars_pluviales_')}"
        assert ("availability_topic" in c) == (c["unique_id"] != "llars_pluviales_conexion")
    porid = {c["unique_id"].removeprefix("llars_pluviales_"): c for c in cfgs}
    assert porid["modo"]["options"] == ["Apagado", "Automático"]
    assert porid["esquema"]["content_type"] == "image/svg+xml"
    assert porid["averia_nivel"]["name"] == "Sensor de nivel averiado"
    assert porid["averia_nivel"]["options"] == ["Sí", "No"]
    assert porid["nivel"]["unit_of_measurement"] == "cm"
    assert porid["nivel_minimo"]["command_topic"] == "llars_pluviales/nivel_minimo/set"


def test_mando_a_cambio():
    assert mp.mando_a_cambio("llars_pluviales/modo/set", "Automático") == {"modo": "automatico"}
    assert mp.mando_a_cambio("llars_pluviales/modo/set", "Manual") is None
    assert mp.mando_a_cambio("llars_pluviales/presion_paro/set", "3.5") == {"presion_paro": "3.5"}
    assert mp.mando_a_cambio("llars_pluviales/estado/set", "x") is None


def test_estados():
    v = dict(nivel=182.4, presion=None, rele=True, estado="marcha", modo="automatico", conectado=True,
             averia_nivel=False, averia_presion=True, ma_nivel=15.68, ma_presion=0.0, simulador=True,
             arranque=2.0, paro=3.0, minimo=30, rearme=50)
    e = mp.estados(v)
    assert e["nivel"] == "182" and e["presion"] == "unknown" and e["bomba"] == "ON"
    assert e["estado"] == "En marcha" and e["modo"] == "Automático" and e["conexion"] == "ON"
    assert e["averia_nivel"] == "No" and e["averia_presion"] == "Sí" and e["ma_nivel"] == "15.68"
    assert e["simulador"] == "Sí" and e["presion_paro"] == "3.0" and e["nivel_minimo"] == "30"
