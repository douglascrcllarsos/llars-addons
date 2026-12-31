# Changelog

## 0.1.1-beta — 2026-12-31

Sin cambios de funcionamiento. El complemento pasa a distribuirse como imagen
privada: la tienda ya no lleva el código ni lo construye en la casa. Para
actualizar, la casa necesita el registro `ghcr.io` dado de alta, como Llars Control.

## 0.1.0-beta

- Primera versión de prueba: control de la bomba de pluviales por presión (arranque y paro) y
  nivel (mínimo y rearme), con marcha mínima, paro mínimo y retardo en la parada (la presión
  tiene que mantenerse 10 s en la de paro para parar).
- Panel propio (Panel, Registro, Avanzado) con esquema; el esquema se publica también en HA.
- Simulador para probar sin MA01 (viene activado). Se pasa al MA01 real en Avanzado.
