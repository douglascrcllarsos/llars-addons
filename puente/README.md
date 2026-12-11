# Llars Puente NASA

Da acceso al bus NASA de una aerotermia Samsung desde la red de la casa cuando el conversor
Ethernet–RS-485 (USR-DR134) cuelga de la red interna de la Raspberry y no es visible desde fuera.

    equipo del cliente → Raspberry:8899 → conversor (red interna) → aerotermia

No interpreta los datos: lo que llega al cliente son las tramas de la máquina, tal cual. El
cliente sigue teniendo que hablar NASA.

## Cómo se conecta un cliente

1. Abre una conexión TCP al puerto **8899** de la Raspberry.
2. Envía una línea: `AUTH <token>` terminada en salto de línea.
3. Recibe `OK` y, a partir de ahí, el tráfico del bus. Lo que envíe sale al bus.

Con un token incorrecto, o si no lo manda en 5 segundos, recibe `ERR token` y se cierra la
conexión. Con el puente lleno, `ERR ocupado`.

## Qué deja pasar hacia el bus

- Solo tramas NASA completas y con el CRC correcto. Lo demás se descarta.
- Tramas de lectura (tipo 1): siempre.
- Tramas de escritura (tipos 2 y 3): solo con `permitir_escritura`. Cada una queda en el registro
  del complemento con la IP y los registros escritos.
- De una en una, con `pausa_entre_tramas_ms` entre ellas, para no pisar al control de la casa.
  Si llegan más de 32 seguidas, las que sobran se pierden.

## Opciones

| Opción | Por defecto | |
|---|---|---|
| `token` | (obligatorio) | 16 caracteres o más, sin espacios. Sin él no arranca. |
| `conversor_host` / `conversor_puerto` | `192.168.50.10` / `8899` | El DR134 de la aerotermia. |
| `permitir_escritura` | `false` | Deja pasar tramas de escritura. |
| `max_clientes` | `4` | Clientes identificados a la vez. |
| `pausa_entre_tramas_ms` | `300` | Silencio tras cada trama enviada al bus. |

## A tener en cuenta

- Usa **una** de las cuatro conexiones del DR134, y solo mientras hay algún cliente conectado.
- El token viaja sin cifrar: sirve para la red de la casa, no para abrir el puerto a internet.
- El bus es compartido con Llars Control. Un cliente que pregunta mucho o que escribe puede
  hacerle perder lecturas o deshacer lo que el control ha ajustado.
