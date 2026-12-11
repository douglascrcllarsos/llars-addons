# Changelog

## 0.1.0 — 2026-12-11

Primera versión. Publica en la red de la casa el conversor RS-485 de la
aerotermia, que solo es visible desde la red interna de la Raspberry. Cada
cliente se identifica con un token; del bus al cliente pasa todo, y del
cliente al bus solo tramas NASA bien formadas (las de escritura, solo si se
permite), de una en una y con una pausa entre ellas.
