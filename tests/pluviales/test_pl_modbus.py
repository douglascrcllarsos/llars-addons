import pytest

from pluviales import modbus as m


def test_peticion_leer_modelo():
    p = m.peticion_leer(32, 3, 0x07D0, 8)
    assert p[:6] == bytes.fromhex("200307D00008")
    assert int.from_bytes(p[-2:], "little") == m.crc16(p[:-2])


def test_parsear_modelo_real_del_banco():
    regs = m.parsear_registros(bytes.fromhex("2003104d4130312d414143583232343000313227cf"), 32, 3, 8)
    texto = b"".join(r.to_bytes(2, "big") for r in regs)
    assert texto.startswith(b"MA01-AACX2240")


def test_parsear_bits_real():
    assert m.parsear_bits(bytes.fromhex("200101005bb4"), 32, 4) == [False] * 4


def test_parsear_bits_valores():
    pdu = bytes([32, 1, 1, 0b0101])
    trama = pdu + m.crc16(pdu).to_bytes(2, "little")
    assert m.parsear_bits(trama, 32, 4) == [True, False, True, False]


def test_eco_registro_real():
    m.comprobar_eco(bytes.fromhex("200605780001ce6e"), m.peticion_registro(32, 0x0578, 1))


def test_peticion_coil():
    assert m.peticion_coil(32, 1, True)[:6] == bytes.fromhex("20050001FF00")
    assert m.peticion_coil(32, 1, False)[:6] == bytes.fromhex("200500010000")


def test_longitudes():
    assert m.longitud_respuesta(1, 4) == 6
    assert m.longitud_respuesta(4, 2) == 9
    assert m.longitud_respuesta(5, 1) == 8


@pytest.mark.parametrize("trama", [
    bytes.fromhex("2003104d4130312d414143583232343000313227ce"),  # CRC mal
    bytes.fromhex("200101005bb4"),                                  # función distinta
])
def test_rechaza_registros(trama):
    with pytest.raises(m.RespuestaInvalida):
        m.parsear_registros(trama, 32, 3, 8)


def test_rechaza_direccion_y_excepcion():
    with pytest.raises(m.RespuestaInvalida):
        m.parsear_bits(bytes.fromhex("200101005bb4"), 31, 4)
    pdu = bytes([32, 0x81, 2])
    with pytest.raises(m.RespuestaInvalida, match="excepción"):
        m.parsear_bits(pdu + m.crc16(pdu).to_bytes(2, "little"), 32, 4)


def test_eco_distinto():
    with pytest.raises(m.RespuestaInvalida):
        m.comprobar_eco(m.peticion_registro(32, 0x0578, 0), m.peticion_registro(32, 0x0578, 1))
