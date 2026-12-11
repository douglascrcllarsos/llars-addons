from puente import nasa

# Tramas reales de la AE160 de Viladecavalls (11/12/2026)
LECTURA = bytes.fromhex("32 00 16 80 ff 00 b2 00 20 c0 11 01 02 42 38 00 00 42 36 00 00 4b 83 34")
RESPUESTA = bytes.fromhex("32 00 16 20 00 00 80 ff 00 c0 15 01 02 42 38 01 58 42 36 01 33 3f b0 34")
NOTIFICACION = bytes.fromhex("32 00 12 10 00 00 b0 00 ff c0 14 9c 01 82 37 00 10 cc 89 34")


def test_trocea_tramas_seguidas_y_deja_el_resto():
    tramas, resto, basura = nasa.trocear(LECTURA + RESPUESTA + NOTIFICACION[:7])
    assert tramas == [LECTURA, RESPUESTA]
    assert resto == NOTIFICACION[:7]
    assert basura == 0


def test_descarta_lo_que_no_es_trama():
    tramas, resto, basura = nasa.trocear(b"hola\r\n" + LECTURA + b"\x00\x01")
    assert tramas == [LECTURA]
    assert resto == b""
    assert basura == 8


def test_longitud_disparatada_no_bloquea():
    # 0x32 seguido de una longitud enorme: no hay que quedarse esperando 60 kB
    tramas, resto, _ = nasa.trocear(b"\x32\xff\xff" + LECTURA)
    assert tramas == [LECTURA]
    assert resto == b""


def test_crc():
    assert nasa.crc_correcto(LECTURA)
    mala = bytearray(LECTURA)
    mala[15] ^= 1
    assert not nasa.crc_correcto(bytes(mala))


def test_tipo_de_dato():
    assert nasa.tipo_de_dato(LECTURA) == nasa.LECTURA
    assert nasa.tipo_de_dato(RESPUESTA) == 5
    assert nasa.tipo_de_dato(NOTIFICACION) == 4


def test_mensajes():
    assert nasa.mensajes(RESPUESTA) == [(0x4238, b"\x01\x58"), (0x4236, b"\x01\x33")]
