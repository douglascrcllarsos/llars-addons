# Llars Pluviales

Enciende y apaga el contactor que alimenta la bomba de un depósito de agua de lluvia según la
presión de la red de la casa y el nivel del depósito. Lee los sensores (4-20 mA) y manda la
salida a relé de un módulo Ebyte **MA01** (MA01-XACX0440 o MA01-AACX2240) a través de un
conversor Ethernet–RS485 **USR-DR134** en modo transparente (Modbus RTU sobre TCP).

## Reglas

- **Presión:** arranca al bajar de la presión de arranque y para cuando la presión lleva el
  **retardo en la parada** (10 s) seguido en la de paro o más; si baja antes, la cuenta vuelve
  a cero. Entre las dos, la bomba sigue como estaba (ventana).
- **Nivel:** por debajo del mínimo para al momento y no vuelve a arrancar hasta el rearme.
- **Marcha mínima** (15 s) y **paro mínimo** (5 s) para que el contactor no arranque y pare sin
  parar. El paro por nivel, por sensor averiado o por pasar a Apagado es inmediato (sin retardo).
- **Modos:** Apagado (con el que viene) y Automático.
- **Sensor averiado:** por debajo de 3,5 mA o por encima de 21 mA, paro y aviso.

## Requisitos de instalación

- El DR134 y su bus RS-485 son **solo para este MA01**, con el complemento como único cliente.
- Salida del contactor (por defecto DO1): COM a la fase, NO a A1 de la bobina, A2 al neutro.
- Si se caen HA, la red o el DR134, la salida **se queda como estaba**: la bomba debe tener su
  propia protección de presión y de nivel.
- Servicio MQTT (Mosquitto) en HA.

## Panel

Se abre desde la barra lateral («Pluviales»):

- **Panel:** esquema, estado, ajustes (bloqueados tras «Editar») y entradas y salidas.
- **Registro:** arranques, paros, avisos y cambios.
- **Avanzado:** origen de los datos, conexión al DR134, entrada y rango de cada sensor, salida
  del contactor.

## Simulador (beta)

La 0.1.0-beta viene con el **simulador** activado: un depósito y una bomba de mentira para
probar las reglas sin hardware. Con el simulador no se abre ninguna conexión al DR134. Para
usar el MA01, en Avanzado se cambia «Origen de los datos» a «MA01 real».

## En Home Assistant

Dispositivo «Llars Pluviales» con nivel (cm), presión (bar), bomba en marcha, estado, modo,
umbrales, conexión, sensores averiados, corrientes (mA), simulador activo y el esquema como
imagen (ancho y vertical).
