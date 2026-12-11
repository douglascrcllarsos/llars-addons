"""Lo mínimo del protocolo NASA que el puente necesita para filtrar lo que
manda un cliente: recortar tramas, comprobar el CRC y saber de qué tipo son.

Trama: 0x32 | longitud(2) | origen(3) | destino(3) | info | tipo | nº paquete
       | nº mensajes | mensajes | CRC16(2) | 0x34
"""
import binascii
import struct

INICIO, FIN = 0x32, 0x34
LECTURA, ESCRITURA, PETICION = 1, 2, 3
LONGITUD_MAX = 256          # una trama de cliente lleva como mucho 10 mensajes


def trocear(buf: bytes) -> tuple[list[bytes], bytes, int]:
    """Devuelve (tramas completas, resto sin terminar, bytes descartados)."""
    tramas, i, basura = [], 0, 0
    while i < len(buf):
        if buf[i] != INICIO:
            i += 1
            basura += 1
            continue
        if i + 3 > len(buf):
            break
        longitud = struct.unpack(">H", buf[i + 1:i + 3])[0]
        if longitud < 12 or longitud > LONGITUD_MAX:
            i += 1
            basura += 1
            continue
        fin = i + 2 + longitud
        if fin > len(buf):
            break                       # todavía incompleta
        if buf[fin - 1] == FIN:
            tramas.append(bytes(buf[i:fin]))
            i = fin
        else:
            i += 1
            basura += 1
    return tramas, bytes(buf[i:]), basura


def crc_correcto(trama: bytes) -> bool:
    return binascii.crc_hqx(trama[3:-3], 0) == struct.unpack(">H", trama[-3:-1])[0]


def tipo_de_dato(trama: bytes) -> int:
    return trama[10] & 0x0F


def mensajes(trama: bytes) -> list[tuple[int, bytes]]:
    """(registro, valor) de cada mensaje. Para el registro de escrituras."""
    salida, resto = [], trama[13:-3]
    for _ in range(trama[12]):
        if len(resto) < 3:
            break
        registro = struct.unpack(">H", resto[:2])[0]
        n = {0: 1, 1: 2, 2: 4}.get((registro & 0x0600) >> 9)
        if n is None:                   # estructura: ocupa el resto
            salida.append((registro, bytes(resto[2:])))
            break
        salida.append((registro, bytes(resto[2:2 + n])))
        resto = resto[2 + n:]
    return salida
