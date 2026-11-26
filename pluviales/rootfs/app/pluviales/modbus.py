"""Framing Modbus RTU (lo justo para el MA01): lectura FC01/03/04, escritura FC05/06.

Funciones puras: construyen peticiones y validan respuestas. El transporte
(RTU sobre TCP por el DR134) está en cliente.py.
"""


class RespuestaInvalida(Exception):
    """La trama recibida no es la respuesta esperada a lo pedido."""


def crc16(data: bytes) -> int:
    """CRC-16/MODBUS (polinomio 0xA001, inicial 0xFFFF)."""
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def _con_crc(pdu: bytes) -> bytes:
    return pdu + crc16(pdu).to_bytes(2, "little")


def peticion_leer(direccion: int, fc: int, inicio: int, cantidad: int) -> bytes:
    if fc not in (1, 3, 4):
        raise ValueError(f"función de lectura no soportada: {fc}")
    return _con_crc(bytes([direccion, fc]) + inicio.to_bytes(2, "big") + cantidad.to_bytes(2, "big"))


def peticion_coil(direccion: int, coil: int, on: bool) -> bytes:
    valor = 0xFF00 if on else 0x0000
    return _con_crc(bytes([direccion, 5]) + coil.to_bytes(2, "big") + valor.to_bytes(2, "big"))


def peticion_registro(direccion: int, registro: int, valor: int) -> bytes:
    return _con_crc(bytes([direccion, 6]) + registro.to_bytes(2, "big") + valor.to_bytes(2, "big"))


def longitud_respuesta(fc: int, cantidad: int) -> int:
    if fc == 1:
        return 3 + (cantidad + 7) // 8 + 2
    if fc in (3, 4):
        return 3 + 2 * cantidad + 2
    if fc in (5, 6):
        return 8
    raise ValueError(f"función no soportada: {fc}")


def _validar(trama: bytes, direccion: int, fc: int) -> None:
    if len(trama) < 5:
        raise RespuestaInvalida(f"trama de {len(trama)} bytes")
    if int.from_bytes(trama[-2:], "little") != crc16(trama[:-2]):
        raise RespuestaInvalida("CRC")
    if trama[0] != direccion:
        raise RespuestaInvalida(f"dirección {trama[0]}, esperada {direccion}")
    if trama[1] == fc | 0x80:
        raise RespuestaInvalida(f"excepción modbus {trama[2]}")
    if trama[1] != fc:
        raise RespuestaInvalida(f"función {trama[1]:#x}, esperada {fc:#x}")


def parsear_bits(trama: bytes, direccion: int, cantidad: int) -> list[bool]:
    """Respuesta FC01 → lista de `cantidad` bits (coil 0 primero)."""
    _validar(trama, direccion, 1)
    n = (cantidad + 7) // 8
    if len(trama) != longitud_respuesta(1, cantidad) or trama[2] != n:
        raise RespuestaInvalida(f"longitud {len(trama)} / byte count {trama[2]}")
    datos = trama[3:3 + n]
    return [bool(datos[i // 8] >> (i % 8) & 1) for i in range(cantidad)]


def parsear_registros(trama: bytes, direccion: int, fc: int, cantidad: int) -> list[int]:
    """Respuesta FC03/04 → registros de 16 bits."""
    _validar(trama, direccion, fc)
    if len(trama) != longitud_respuesta(fc, cantidad) or trama[2] != 2 * cantidad:
        raise RespuestaInvalida(f"longitud {len(trama)} / byte count {trama[2]}")
    return [int.from_bytes(trama[3 + 2 * i:5 + 2 * i], "big") for i in range(cantidad)]


def comprobar_eco(trama: bytes, peticion: bytes) -> None:
    """FC05/06: la respuesta correcta es la propia petición."""
    _validar(trama, peticion[0], peticion[1])
    if trama != peticion:
        raise RespuestaInvalida("el eco no coincide con la petición")
