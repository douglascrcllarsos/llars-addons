"""El puente contra un conversor de mentira, todo en 127.0.0.1."""
import asyncio
import binascii
import struct

import pytest

from puente.servidor import Config, Puente

TOKEN = "un-token-de-prueba-largo"
LECTURA = bytes.fromhex("32 00 16 80 ff 00 b2 00 20 c0 11 01 02 42 38 00 00 42 36 00 00 4b 83 34")
NOTIFICACION = bytes.fromhex("32 00 12 10 00 00 b0 00 ff c0 14 9c 01 82 37 00 10 cc 89 34")


def trama(tipo, registro=0x4248, valor=b"\x00\x0a"):
    cuerpo = bytes([0x80, 0, 0xFF, 0x20, 0, 0, 0xC0, (1 << 4) | tipo, 1, 1]) + struct.pack(">H", registro) + valor
    return (struct.pack(">BH", 0x32, len(cuerpo) + 4) + cuerpo
            + struct.pack(">HB", binascii.crc_hqx(cuerpo, 0), 0x34))


class Conversor:
    """Servidor TCP que apunta lo que recibe y deja emitir como si fuera el bus."""

    def __init__(self):
        self.recibido = b""
        self.conexiones = []
        self.total = 0

    async def arrancar(self):
        self.srv = await asyncio.start_server(self._atender, "127.0.0.1", 0)
        self.puerto = self.srv.sockets[0].getsockname()[1]

    async def _atender(self, r, w):
        self.conexiones.append(w)
        self.total += 1
        try:
            while (d := await r.read(4096)):
                self.recibido += d
        except ConnectionError:
            pass
        finally:
            self.conexiones.remove(w)
            w.close()

    def emitir(self, datos):
        for w in self.conexiones:
            w.write(datos)


async def montar(**cambios):
    conv = Conversor()
    await conv.arrancar()
    base = dict(token=TOKEN, conversor_host="127.0.0.1", conversor_puerto=conv.puerto,
                pausa_entre_tramas=0.01, espera_token=0.3, castigo=0.01)
    base.update(cambios)
    puente = Puente(Config(**base))
    srv = await asyncio.start_server(puente.atender, "127.0.0.1", 0, limit=1024)
    return conv, puente, srv.sockets[0].getsockname()[1]


async def entrar(puerto, token=TOKEN):
    r, w = await asyncio.open_connection("127.0.0.1", puerto)
    w.write(b"AUTH " + token.encode() + b"\n")
    return r, w, await asyncio.wait_for(r.readline(), 2)


async def hasta(cond, plazo=2.0):
    fin = asyncio.get_running_loop().time() + plazo
    while not cond():
        assert asyncio.get_running_loop().time() < fin, "no se cumplió a tiempo"
        await asyncio.sleep(0.01)


def run(c):
    return asyncio.run(c)


def test_token_corto_no_vale():
    with pytest.raises(ValueError):
        Puente(Config(token="corto"))
    with pytest.raises(ValueError):
        Puente(Config(token="con espacios dentro del token"))


def test_con_token_recibe_el_bus():
    async def caso():
        conv, _, puerto = await montar()
        r, w, linea = await entrar(puerto)
        assert linea == b"OK\n"
        await hasta(lambda: conv.conexiones)
        conv.emitir(NOTIFICACION)
        assert await asyncio.wait_for(r.readexactly(len(NOTIFICACION)), 2) == NOTIFICACION
    run(caso())


def test_token_malo_no_recibe_ni_envia_nada():
    async def caso():
        conv, puente, puerto = await montar()
        r, w, linea = await entrar(puerto, "otro-token-cualquiera")
        assert linea == b"ERR token\n"
        w.write(LECTURA)
        assert await asyncio.wait_for(r.read(), 2) == b""      # conexión cerrada
        assert conv.total == 0                                # ni siquiera se abre el conversor
        assert puente.stats["tokens_malos"] == 1
    run(caso())


def test_sin_token_no_recibe_nada_y_se_cierra():
    async def caso():
        conv, _, puerto = await montar()
        r, w = await asyncio.open_connection("127.0.0.1", puerto)
        w.write(LECTURA)                    # habla NASA sin identificarse
        datos = await asyncio.wait_for(r.read(), 2)
        assert datos == b"ERR token\n"
        assert conv.total == 0 and conv.recibido == b""
    run(caso())


def test_lectura_pasa_al_bus():
    async def caso():
        conv, puente, puerto = await montar()
        _, w, _ = await entrar(puerto)
        w.write(LECTURA)
        await hasta(lambda: conv.recibido == LECTURA)
        assert puente.stats["lecturas"] == 1
    run(caso())


def test_escritura_bloqueada_por_defecto():
    async def caso():
        conv, puente, puerto = await montar()
        _, w, _ = await entrar(puerto)
        w.write(trama(3) + trama(2) + LECTURA)
        await hasta(lambda: conv.recibido == LECTURA)
        assert puente.stats["rechazadas"] == 2 and puente.stats["escrituras"] == 0
    run(caso())


def test_escritura_pasa_si_se_permite():
    async def caso():
        conv, puente, puerto = await montar(permitir_escritura=True)
        _, w, _ = await entrar(puerto)
        w.write(trama(3))
        await hasta(lambda: conv.recibido == trama(3))
        assert puente.stats["escrituras"] == 1
    run(caso())


def test_un_cliente_no_puede_hacerse_pasar_por_la_maquina():
    async def caso():
        conv, puente, puerto = await montar(permitir_escritura=True)
        _, w, _ = await entrar(puerto)
        w.write(trama(4) + trama(5) + LECTURA)      # notificación y respuesta falsas
        await hasta(lambda: conv.recibido == LECTURA)
        assert puente.stats["rechazadas"] == 2
    run(caso())


def test_basura_y_crc_malo_no_llegan_al_bus():
    async def caso():
        conv, puente, puerto = await montar()
        _, w, _ = await entrar(puerto)
        mala = bytearray(LECTURA)
        mala[15] ^= 1
        w.write(b"GET / HTTP/1.1\r\n\r\n" + bytes(mala) + LECTURA)
        await hasta(lambda: conv.recibido == LECTURA)
        assert puente.stats["basura"] > 0
    run(caso())


def test_trama_partida_en_dos_envios():
    async def caso():
        conv, _, puerto = await montar()
        _, w, _ = await entrar(puerto)
        w.write(LECTURA[:9])
        await w.drain()
        await asyncio.sleep(0.05)
        w.write(LECTURA[9:])
        await hasta(lambda: conv.recibido == LECTURA)
    run(caso())


def test_las_tramas_salen_espaciadas():
    async def caso():
        conv, _, puerto = await montar(pausa_entre_tramas=0.15)
        _, w, _ = await entrar(puerto)
        w.write(LECTURA * 3)
        await hasta(lambda: conv.recibido == LECTURA)
        await asyncio.sleep(0.05)
        assert conv.recibido == LECTURA                 # la segunda aún espera
        await hasta(lambda: conv.recibido == LECTURA * 3)
    run(caso())


def test_cola_llena_descarta():
    async def caso():
        conv, puente, puerto = await montar(pausa_entre_tramas=5, cola_max=2)
        _, w, _ = await entrar(puerto)
        w.write(LECTURA * 10)
        await hasta(lambda: puente.stats["cola_llena"] > 0)
        assert conv.recibido == LECTURA
    run(caso())


def test_una_sola_conexion_al_conversor_para_varios_clientes():
    async def caso():
        conv, _, puerto = await montar()
        a = await entrar(puerto)
        b = await entrar(puerto)
        await hasta(lambda: conv.conexiones)
        conv.emitir(NOTIFICACION)
        for r, _, _ in (a, b):
            assert await asyncio.wait_for(r.readexactly(len(NOTIFICACION)), 2) == NOTIFICACION
        assert conv.total == 1
    run(caso())


def test_maximo_de_clientes():
    async def caso():
        _, _, puerto = await montar(max_clientes=1)
        a = await entrar(puerto)
        _, _, linea = await entrar(puerto)
        assert a[2] == b"OK\n" and linea == b"ERR ocupado\n"
    run(caso())


def test_suelta_el_conversor_cuando_no_quedan_clientes():
    async def caso():
        conv, _, puerto = await montar()
        _, w, _ = await entrar(puerto)
        await hasta(lambda: conv.conexiones)
        w.close()
        await hasta(lambda: not conv.conexiones)
        # y vuelve a abrirlo con el siguiente
        otro = await entrar(puerto)
        await hasta(lambda: conv.conexiones)
        assert conv.total == 2 and otro[2] == b"OK\n"
    run(caso())


def test_reconecta_si_el_conversor_corta():
    async def caso():
        conv, puente, puerto = await montar()
        r, w, _ = await entrar(puerto)       # w se guarda: si se pierde, la conexión se cierra
        await hasta(lambda: conv.conexiones)
        conv.conexiones[0].close()
        await hasta(lambda: conv.total == 2 and conv.conexiones, plazo=4)
        conv.emitir(NOTIFICACION)
        assert await asyncio.wait_for(r.readexactly(len(NOTIFICACION)), 2) == NOTIFICACION
        assert puente.stats["reconexiones"] == 1 and not w.is_closing()
    run(caso())
