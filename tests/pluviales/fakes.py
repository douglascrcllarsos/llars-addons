"""MA01 en memoria que contesta tramas Modbus bien formadas (para los tests)."""
from pluviales import modbus as m


class ClienteFake:
    def __init__(self, modelo="MA01-XACX0440", direccion=32):
        self.dir = direccion
        self.coils = {i: False for i in range(0, 4)} | {0x64 + i: False for i in range(4)}
        texto = modelo.encode() + b"\x00" + b"12" * 8
        self.holdings = {0x07D0 + i: int.from_bytes(texto[2 * i:2 * i + 2], "big") for i in range(8)}
        self.holdings |= {0x0578 + i: 0 for i in range(4)} | {0x05DC + i: 50 for i in range(4)}
        self.holdings[0x04B2] = 1
        self.inputs = {0x0064 + i: 0 for i in range(4)}
        self.ignorar = set()       # registros cuya escritura se acepta pero no se guarda
        self.escrituras = []        # (fc, dirección de registro/coil, valor)
        self.caido = False

    async def consultar(self, peticion: bytes, n: int) -> bytes:
        from pluviales.cliente import ErrorConexion
        if self.caido:
            raise ErrorConexion("caído")
        fc = peticion[1]
        ini = int.from_bytes(peticion[2:4], "big")
        val = int.from_bytes(peticion[4:6], "big")
        if fc == 1:
            bits = [self.coils.get(ini + i, False) for i in range(val)]
            datos = bytearray((val + 7) // 8)
            for i, b in enumerate(bits):
                if b:
                    datos[i // 8] |= 1 << (i % 8)
            pdu = bytes([self.dir, 1, len(datos)]) + bytes(datos)
        elif fc in (3, 4):
            mapa = self.holdings if fc == 3 else self.inputs
            regs = [mapa.get(ini + i, 0x3132) for i in range(val)]
            pdu = bytes([self.dir, fc, 2 * val]) + b"".join(r.to_bytes(2, "big") for r in regs)
        elif fc == 5:
            self.escrituras.append((5, ini, val))
            if ini not in self.ignorar:
                self.coils[ini] = val == 0xFF00
            return peticion
        elif fc == 6:
            self.escrituras.append((6, ini, val))
            if ini not in self.ignorar:
                self.holdings[ini] = val
            return peticion
        return pdu + m.crc16(pdu).to_bytes(2, "little")
