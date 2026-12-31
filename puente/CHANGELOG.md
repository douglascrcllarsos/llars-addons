# Changelog

## 0.1.2 — 2026-12-31

Sin cambios de funcionamiento. El complemento pasa a distribuirse como imagen
privada: la tienda ya no lleva el código ni lo construye en la casa. Para
actualizar, la casa necesita el registro `ghcr.io` dado de alta, como Llars Control.

## 0.1.1 — 2026-12-11

Usa la red del host. Con el puerto publicado por Docker todos los clientes
aparecían en el registro con la IP de la pasarela (172.30.32.1); ahora se
apunta la IP real de quien se conecta y de quien escribe.

## 0.1.0 — 2026-12-11

Primera versión. Publica en la red de la casa el conversor RS-485 de la
aerotermia, que solo es visible desde la red interna de la Raspberry. Cada
cliente se identifica con un token; del bus al cliente pasa todo, y del
cliente al bus solo tramas NASA bien formadas (las de escritura, solo si se
permite), de una en una y con una pausa entre ellas.
