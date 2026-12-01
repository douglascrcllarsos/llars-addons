# Llars Control — Documentación del complemento

Llars Control lleva la instalación de una casa desde Home Assistant: la aerotermia Samsung
(protocolo NASA), el motor de clima, la VMC y la fotovoltaica. Tiene un panel para el técnico
y publica entidades en Home Assistant por MQTT.

**Palabras que se usan en este documento**

- **El panel:** lo que se ve al abrir Llars Control desde el menú lateral de Home Assistant.
- **Inicio:** la primera pantalla del panel, con una tarjeta por módulo.
- **Módulo:** cada parte de la instalación: Clima, Aerotermia, VMC y Fotovoltaica.
- **El fichero de instalación:** `instalacion.yaml`, donde el complemento guarda qué módulos
  hay y cómo se conecta cada equipo.

## Montar la instalación: Inicio y «Editar instalación»

Desde la versión 0.17.0 todo se configura en el panel. La pestaña **Configuración** del
complemento (Ajustes → Complementos → Llars Control) está vacía y no hay que tocarla.

### La pantalla de Inicio

Al abrir el panel se ve **Inicio**:

- Una **tarjeta por módulo** que está en marcha, con el dibujo del equipo, tres datos y su
  estado («En marcha», «Conectada», «Sin conexión», «Parado», «Revisar configuración»).
- Al pulsar una tarjeta se entra en ese módulo.
- Dentro de un módulo, arriba a la izquierda, **«‹ Inicio»** vuelve a esta pantalla y el
  **botón con el nombre del módulo** despliega los demás módulos. Con dos o más aerotermias,
  ese desplegable lista cada máquina.
- Debajo de las tarjetas, el bloque **General**: «Solo lectura», «Reiniciar complemento» y
  la versión.

### Casa nueva

En una casa sin nada configurado, Inicio abre directamente en «Editar instalación», con las
cuatro tarjetas para añadir.

### Añadir un módulo

1. En Inicio, pulsar **Editar instalación**.
2. En la tarjeta del módulo, pulsar **Añadir**.
3. Rellenar los datos del equipo (ver la tabla de abajo).
4. Pulsar **Guardar**.
5. Arriba aparece el aviso «Cambios sin aplicar». Pulsar **Reiniciar**.
6. Esperar. El complemento tarda unos 16 segundos en volver y el panel regresa solo a Inicio.

Hasta reiniciar, lo que está en marcha no cambia: el módulo recién añadido sale con «Se
activará al reiniciar».

| Módulo | Qué se pide |
|---|---|
| **Clima** | Nada. Las zonas se montan después en Clima → Mapeador. En su tarjeta está el interruptor del **Watchdog**. |
| **Aerotermia** | Por cada máquina: **nombre**, **conexión** y si **tiene ACS**. Se pueden añadir varias máquinas con «Añadir máquina». |
| **VMC** | **Nombre**, **conexión** y **dirección Modbus** (1 a 247; de fábrica, 1). |
| **Fotovoltaica** | El inversor: **nombre**, **dirección IP**, **puerto** y **modelo**. «Buscar en la red» lo encuentra solo. |

**La conexión** de una aerotermia o de la VMC puede ser de dos tipos:

- **Por red:** un conversor RS485 en la red de la casa (por ejemplo, USR-DR164 o USR-DR134).
  Se pide su **dirección IP** y su **puerto**. Puerto habitual: 8899 para la aerotermia y
  502 para la VMC.
- **Por cable serie:** un adaptador USB-RS485 enchufado a la Raspberry Pi. Se pide el
  **dispositivo**, por ejemplo `/dev/ttyUSB0`. Hay que enchufarlo antes de arrancar el
  complemento.

**El nombre** de una máquina sale en el panel y en las entidades de Home Assistant
(dispositivo «Aerotermia `<nombre>`»). Conviene que sea corto y claro: «EHS planta»,
«EHS sótano». Dos máquinas no pueden tener el mismo nombre ni nombres casi iguales.

**«Tiene ACS»** dice si la máquina tiene depósito de agua caliente. Sin ACS, sus tarjetas
salen atenuadas en el panel y sus entidades (sonda, consigna y producción de ACS) no se
publican en Home Assistant.

Si un dato no vale, el panel lo dice junto al campo y no guarda.

### Cambiar o quitar

1. En Inicio, pulsar **Editar instalación**.
2. Para cambiar un equipo, pulsar **Editar** en su fila.
3. Para quitar una máquina de aerotermia, pulsar la papelera de su fila.
4. Para quitar un módulo entero, pulsar **Quitar** y confirmar.
5. Reiniciar el complemento con el aviso de arriba.

Quitar un módulo lo apaga y **conserva su configuración**: al volver a añadirlo aparece como
estaba.

### Solo lectura

En Inicio → Editar instalación → General. Con «Solo lectura» activado, el complemento lee
los equipos pero **no escribe en ninguno**: ni desde el panel, ni desde Home Assistant, ni
por MQTT. Sirve para diagnosticar o mientras la instalación está en pruebas. También se
aplica al reiniciar.

### Si un módulo no arranca

El complemento arranca siempre, aunque un módulo tenga un dato mal puesto. Ese módulo no
arranca, su tarjeta dice por qué («Falta la dirección IP de la máquina EHS planta») y ofrece
**Editar**. Los demás módulos funcionan con normalidad.

### Dónde se guarda

- La instalación se guarda en `instalacion.yaml`, en la carpeta de configuración del
  complemento (la misma donde está `termostatos.yaml`). Entra en las copias de seguridad de
  Home Assistant.
- Lo escribe el complemento. No hace falta editarlo a mano.
- Cada vez que se guarda, el fichero anterior queda al lado como `instalacion.yaml.anterior`.

### Al actualizar una casa que ya funcionaba

La primera vez que arranca la versión 0.17.0, el complemento copia solo lo que había en la
pestaña Configuración al fichero de instalación. La casa sigue funcionando igual, sin
teclear nada.

- Antes de copiar, guarda lo que había en `respaldo/opciones-home-assistant-<fecha>.json`,
  en la misma carpeta. El complemento no borra ese fichero nunca.
- Si no consigue recuperar la configuración anterior, **no da la casa por nueva**: Inicio lo
  avisa, no deja editar y lo reintenta en el siguiente arranque. Reiniciar el complemento.

## Ajustes dentro de cada módulo

Lo que se ajusta con la instalación ya en marcha está dentro del módulo. Estos tres ajustes
estaban antes en la pestaña Configuración. Se guardan al cambiarlos y, como el resto de la
instalación, **se aplican al reiniciar el complemento**.

### Aerotermia → Avanzado → Mandos de la aerotermia en Home Assistant

Qué mandos aparecen como entidades en Home Assistant. Lo que no aparece solo se puede
cambiar desde el panel. De fábrica no aparece ninguno. Con varias máquinas, vale para todas.

| Mando | Qué aparece en Home Assistant |
|---|---|
| **Encender y apagar** | Un interruptor para encender y apagar la máquina. |
| **Modo** | Un selector de calefacción o refrigeración. |
| **Consigna de agua** | Una caja numérica para subir o bajar la consigna del agua. |
| **Modo silencioso** | Nada por ahora (ver la nota). |

- **Consigna mínima y máxima** (°C; de fábrica, −5,0 y 5,0): cuánto se puede bajar y subir
  la consigna desde Home Assistant, respecto a la que tiene la máquina. La mínima tiene que
  ser menor que la máxima.
- Con «Solo lectura» activado, ningún mando escribe en la máquina aunque aparezca.

> **Modo silencioso: retirado desde la v0.2.** El interruptor no se publica en Home
> Assistant. El registro que conmuta el modo silencioso (`0x4046`) tiene dos valores y la
> tabla del protocolo se contradice sobre cuál es «encendido». Hasta comprobarlo en una
> máquina, no se le pone delante al cliente. En el panel sigue disponible, en Aerotermia →
> Panel → Control, con ese aviso en su ayuda.

### Aerotermia → Avanzado → Lectura

**Leer la máquina cada … s** (5 a 3600; de fábrica, 10). Cada cuánto pide el complemento a
la máquina los datos que esta no envía sola. Con varias máquinas, vale para todas.

- 10 a 30 s: lo normal, y lo adecuado para diagnosticar.
- 60 a 300 s: para descargar un bus o una WiFi que va justa.

No afecta a lo que tarda en obedecer un mando (encender, cambiar de modo…).

### VMC → Avanzado → Lectura

**Leer la VMC cada … s** (5 a 3600; de fábrica, 10). Es también cada cuánto decide la
velocidad y corrige la máquina.

---

## Módulo VMC

Se añade en Inicio → Editar instalación (ver arriba). Integra una VMC de doble flujo **ALDES InspirAIR Side 250** por su segundo puerto RS485
(Modbus RTU, conversor USR-DR134/DR164 en TCP o serie 8N1), con el add-on como **único
maestro del bus**: este módulo sustituye a las entidades Modbus nativas de Home Assistant,
no las complementa (dos maestros en el mismo bus se pisan). Sin el módulo, el
add-on no abre conexión con la VMC, sus entidades no se publican en Home Assistant (el
discovery retenido se limpia en el arranque) y la tarjeta de VMC no sale en Inicio.

### Dónde está cada dato de la VMC

| Dato | Dónde se cambia | Notas |
|---|---|---|
| Nombre | Inicio → Editar instalación → VMC → Editar | Nombre del dispositivo en Home Assistant («VMC `<nombre>`») y en el panel. |
| Conexión | Inicio → Editar instalación → VMC → Editar | Por red: IP y puerto del conversor (el USR-DR134 usa 502; el USR-DR164, 8899). Por cable serie: el dispositivo, por ejemplo `/dev/ttyUSB0`. |
| Dirección Modbus | Inicio → Editar instalación → VMC → Editar | De 1 a 247. De fábrica, 1. |
| Cada cuánto se lee | VMC → Avanzado → Lectura | De 5 a 3600 s. De fábrica, 10 s. |

Los umbrales de CO₂, la histéresis, el modo de velocidad, «encendida», «freecooling» y
sus ajustes (delta e histéresis) no forman parte de la instalación: son lo que piden el
cliente y el técnico, se guardan en `/data/vmc/estado.json`, se cambian desde Home Assistant
y desde el panel (ver más abajo) y valen al momento, sin reiniciar.

### Cómo manda: Manual forzado, decisión por CO₂ y freecooling

El módulo nunca deja la máquina en su modo Auto de fábrica. En cada ciclo:

- Si la máquina no está en modo **Manual**, el add-on la devuelve a Manual antes de tocar
  nada más (la velocidad solo se acepta en ese modo).
- La **velocidad** la decide el propio add-on por CO₂ (aire de retorno), con dos umbrales
  editables por el cliente — **900 ppm** para pasar a velocidad media y **1300 ppm** para
  alta, por defecto — y una **histéresis** editable solo desde el panel técnico (**50 ppm**
  por defecto, rango 0–200): la histéresis solo actúa para *bajar* de velocidad, no para
  subir. El modo Auto de fábrica de la ALDES y su consigna de CO₂ propia no se usan ni se
  exponen.
- **Freecooling** (0.10.1): el cliente no maneja la válvula de bypass directamente, sino el
  modo freecooling. Con el modo **activo**, el add-on abre el bypass cuando el aire fresco
  (exterior) está **delta** °C o más por debajo del retorno (**5 °C** por defecto) y lo
  cierra cuando vuelve a subir **más de histéresis** °C por encima de ese límite (**1 °C**
  por defecto: con retorno a 21 °C abre a 16 °C, aguanta en 17 °C y cierra a 18 °C); los
  dos ajustes son mandos técnicos del panel (delta 1–15 °C, histéresis 1–5 °C y menor que
  el delta). Con el modo **apagado** el bypass se mantiene cerrado. Sin lectura de las dos
  sondas, o con su NTC en fallo (bits 5 y 6 del registro de fallos), no se toca. Dentro de
  la banda muerta el add-on tampoco corrige una válvula movida desde la pantalla. Solo se recomienda activarlo en primavera y verano: en invierno abriría el
  bypass cada vez que fuera haga frío y se perdería la recuperación de calor.
- Todo lo que decide el cliente o el técnico (encendida, freecooling y sus ajustes,
  umbrales, histéresis, modo de velocidad) se guarda y **la máquina se corrige en cada ciclo** para que coincida.
  Consecuencia asumida: **la pantalla física de la VMC deja de mandar** — cualquier cambio
  hecho allí dura como mucho un ciclo de lectura antes de que el add-on lo revierta. Para
  que la pantalla vuelva a mandar, hay que quitar el módulo VMC (Inicio → Editar
  instalación → VMC → Quitar) y reiniciar el complemento.

### Con «Solo lectura» activado

Con «Solo lectura» activado (Inicio → Editar instalación → General), el módulo VMC **solo observa**:
lee la máquina, decide qué haría y publica esa decisión (registro, panel, MQTT), pero
**no escribe nunca** en la máquina — ni fuerza el modo Manual ni manda velocidad. Las
órdenes de encendido, freecooling y puesta a cero del filtro se **rechazan** con el motivo
«escritura deshabilitada en las opciones del add-on». El add-on lo anota una vez, al
arrancar.

### Switches y umbrales: lo que ve el cliente en HA es el estado real

El switch «Encendida» en Home Assistant refleja siempre lo que **lee** el add-on de la
máquina, no lo que se pidió: si una orden no se confirma (la máquina la rechaza o no
responde), el switch vuelve a su posición real en el siguiente sondeo, sin que el cliente
tenga que hacer nada. El switch «Freecooling» es un modo del add-on (no un registro de la
máquina): muestra si está activo; la válvula real se ve en el sensor «Bypass abierto». Un umbral de CO₂ incoherente (por ejemplo,
que deje menos de 100 ppm de separación con el otro, o fuera de 400–2000 ppm) se rechaza y
el add-on **republica el valor vigente** para que la caja numérica de HA vuelva a mostrar
el anterior en vez de quedarse con lo que el cliente tecleó.

### Corrección del CO₂ (dos puntos)

Si el sensor de CO₂ de la VMC no coincide con un medidor de referencia, el técnico puede
corregirlo en el panel: **Mandos técnicos → Corrección del CO₂** (bloque plegable). Se
introducen dos parejas medidas a la vez, *lectura de la VMC → lo que marca el medidor*:

- **Punto bajo:** normalmente el aire exterior. Con la casa vacía el sensor marca su suelo
  (450 ppm) y el aire de fuera ronda los 420 ppm.
- **Punto alto:** una lectura con la casa ocupada, con los dos sensores juntos y el valor
  estable (tras un pico el sensor de la ALDES tarda en limpiarse).

El add-on traza la recta entre los dos puntos
(`corregido = medidor_bajo + (VMC − vmc_bajo) × pendiente`) y nunca devuelve menos de
400 ppm. «Guardar puntos» guarda la calibración; el interruptor activa o desactiva la
corrección con los puntos guardados. Se rechaza una calibración incoherente: valores fuera
de 350–2000 ppm, menos de 200 ppm entre las dos lecturas de la VMC, un medidor que no sube
del punto bajo al alto o una pendiente fuera de 0,30–2,00. Los puntos por defecto son
neutros (450 → 450 y 1500 → 1500): activarla sin calibrar no cambia nada. Todo se guarda
en `/data/vmc/estado.json` y cada cambio queda en el registro como orden de técnico.

Con la corrección activa, el valor corregido es **el que manda**: lo usa el control de
velocidad frente a los umbrales del cliente, sale en el esquema y en la entidad «CO₂
retorno corregido». La entidad «CO₂ retorno» sigue publicando lo que mide el sensor, sin
corregir. Con la corrección desactivada las dos valen lo mismo.

### Puesta a cero del filtro

El botón «Poner a cero» (panel técnico) escribe el registro de reset y relee el contador de
días de filtro: **solo se confirma como éxito si la relectura da 0**. Si la máquina no lo
pone a cero, la orden se marca como rechazada aunque la escritura en sí se haya aceptado.

### Entidades publicadas en Home Assistant

Con el módulo VMC en marcha, el add-on publica **18 entidades** por MQTT discovery bajo el
dispositivo «VMC `<nombre>`»:

| Entidad | Tipo | Detalle |
|---|---|---|
| CO₂ retorno | sensor | ppm, `carbon_dioxide`; lo que mide el sensor, sin corregir. Entidad de diagnóstico (conserva el `entity_id` y el histórico) |
| CO₂ retorno corregido | sensor | ppm, `carbon_dioxide`; el valor que usa el control y el esquema. Igual al del sensor con la corrección desactivada |
| Humedad (retorno) | sensor | %, `humidity` |
| Temperatura impulsión / escape / aire fresco / retorno | sensor ×4 | °C, `temperature` |
| Velocidad | sensor | texto: parada / baja / media / alta |
| Modo de decisión | sensor | texto: por CO₂ / fija / en pausa / sin CO₂ (sin dato válido de CO₂ durante más de 2 min: velocidad media por seguridad) |
| Días de filtro | sensor | días |
| Fallos | sensor | texto: «ninguno» o lista de bits activos |
| Conexión con la VMC | binary_sensor | `connectivity` (sin `availability_topic`: así se ve roja en vez de «no disponible» cuando la máquina no responde) |
| Bypass abierto | binary_sensor | `opening`, estado real de la válvula (reg 021) |
| Encendida | switch | mando del cliente |
| Freecooling | switch | modo del cliente: el add-on abre y cierra el bypass por temperaturas (conserva el `entity_id` del antiguo «Bypass (freecooling)») |
| Umbral CO₂ → velocidad media | number | 400–2000 ppm, paso 50, mando del cliente |
| Umbral CO₂ → velocidad alta | number | 400–2000 ppm, paso 50, mando del cliente |
| Esquema | image | SVG animado por MQTT (`content_type: image/svg+xml`) |

CO₂ y humedad son del **aire de retorno** (los sensores físicos viven en la pantalla de la
VMC); la temperatura ambiente de la máquina no se publica.

Los `entity_id` que asigna Home Assistant salen del nombre del dispositivo («VMC
`<nombre>`») más el nombre de cada entidad. Si la VMC se llama «VMC», el dispositivo
se llama «VMC VMC» y los `entity_id` quedan así:

```yaml
type: vertical-stack
cards:
  - type: picture-entity
    entity: image.vmc_vmc_esquema
    show_name: false
    show_state: false
  - type: entities
    title: Ventilación
    entities:
      - entity: switch.vmc_vmc_encendida
      - entity: switch.vmc_vmc_bypass_freecooling
      - entity: number.vmc_vmc_umbral_co2_velocidad_media
      - entity: number.vmc_vmc_umbral_co2_velocidad_alta
```

Con otro nombre los `entity_id` cambian: compruébelos siempre en **Ajustes → Dispositivos y
servicios → VMC `<nombre>`** antes de pegar el YAML de arriba en el dashboard del cliente.

### Qué ver cuando algo va mal

- **Imagen apagada o atenuada, banda «SIN CONEXIÓN CON LA VMC»:** el add-on lleva sin
  lectura del bus tres veces seguidas (con la lectura cada 10 s, unos 30 s) o el transporte se ha caído; la
  imagen conserva la última publicada con esa banda superpuesta.
- **Entidades «no disponibles» en HA:** el mismo caso anterior — la `availability` del
  dispositivo pasa a `offline`. La entidad «Conexión con la VMC» es la excepción: se pone
  en rojo en vez de «no disponible», precisamente para poder diagnosticar sin depender de
  otra entidad; la imagen del esquema tampoco pasa a «no disponible», para que se vea la
  banda.
- **Aviso «la máquina no acepta el mando» en el panel:** tras tres escrituras seguidas
  rechazadas (p. ej. el bypass), ese mando solo se reintenta cada 30 sondeos (5 min a
  10 s), con una sola entrada «pospuesta» en el registro; una orden nueva del cliente se
  intenta en el acto, y el modo Manual y el encendido se fuerzan siempre en cada sondeo.
- **Un umbral que «vuelve solo»:** no es un fallo de la interfaz; el add-on lo rechazó por
  incoherente (ver arriba) y republicó el valor vigente.

**Licencia de la fuente:** el esquema usa la fuente **Rajdhani** (SIL Open Font License
1.1, Google Fonts), embebida como un subconjunto de ~8 KB en
`gestor/rootfs/app/vmc/data/rajdhani.woff2`.

---

## Módulo Fotovoltaica — beta

Lee y ajusta un inversor híbrido **GoodWe GW12K-ES-C10** por Modbus TCP (puerto 502),
desde el panel de Llars Control. Sin el módulo, el add-on no abre conexión con
el inversor y la tarjeta de Fotovoltaica no sale en Inicio.

> **Módulo en beta.** Está probado en un solo inversor. En el panel sale con la etiqueta
> «beta» junto al nombre. Mientras dure la beta:
>
> - **No crea entidades en Home Assistant** ni publica nada por MQTT: todo se ve y se
>   cambia solo desde el panel de Llars Control. Qué podrá ver y tocar el cliente desde
>   Home Assistant está por decidir.
> - Todos los ajustes, el modo y las franjas se pueden cambiar desde el panel, pero las
>   escrituras aún no se han probado una a una en el inversor real. **No activar el módulo
>   en una instalación sin hablarlo antes con Llar Sostenible.**
> - Solo admite un inversor y solo este modelo.

### Dar de alta el inversor

El inversor se da de alta en Inicio, como los demás equipos.

1. En Inicio, pulsar **Editar instalación**.
2. En la tarjeta de Fotovoltaica, pulsar **Añadir**.
3. Pulsar **Buscar en la red**. Si encuentra el inversor, rellena la dirección y el modelo.
   Si no, escribir la dirección IP a mano.
4. Comprobar el **modelo** y poner el **nombre** con el que saldrá en el panel.
5. Pulsar **Guardar**.
6. Pulsar **Reiniciar** en el aviso «Cambios sin aplicar».

Si el módulo todavía no estaba en marcha, al guardar no se conecta con el inversor: la
primera lectura, tras reiniciar, apunta su número de serie.

Si el módulo está en marcha pero no tiene inversor, la pantalla de Fotovoltaica lo dice y
lleva a «Editar instalación».

Para cambiar el nombre, la IP o el modelo: Inicio → Editar instalación → Fotovoltaica →
**Editar**, o **Fotovoltaica → Avanzado → Inversor → Editar** (ahí también se puede quitar
el inversor). Con el módulo en marcha, estos cambios valen al momento. El alta se guarda en
`/data/fotovoltaica/inversores.yaml`.

### Secciones

- **Panel:** esquema con paneles, batería, red y casa alrededor del inversor, con la
  potencia de cada uno y el sentido de la energía; lecturas por tema (energía, batería,
  red, casa, equipo); ajustes del inversor, modo de trabajo y franjas horarias.
- **Registro:** lo que pasa y lo que se cambia, con quién y cuándo.
- **Avanzado:** datos del inversor dado de alta y todos sus registros, con su número.

### Cómo se cambia un ajuste

Cada cambio se comprueba antes y después de escribirlo:

- El valor tiene que estar dentro del rango del ajuste y por debajo del techo del equipo
  (por ejemplo, el tope de vertido no puede pasar de la potencia nominal).
- Tras escribir, el add-on vuelve a leer el inversor. Si el valor no ha quedado, el
  cambio se da por fallido, se intenta dejar el valor anterior y se avisa.
- Con «Solo lectura» activado no se escribe nada en el inversor.

No se pueden cambiar desde el panel las protecciones de red ni las tensiones de la
batería; se muestran solo para consulta.

---

## Mapeador de Clima: zonas deshabilitadas (`habilitada`)

El mapeador deja guardar zonas a medias o con conflicto (sin termostato, sin
suelo o válvula, suelo · frío sin sensor de humedad, velocidades incompletas,
un relé compartido con otra zona que no es baño…). Esas zonas se escriben en
el `termostatos.yaml` con:

```yaml
  - numero_zona: 22
    alias: "Habitatge 6 - Z22"
    habilitada: false  # deshabilitada: sin vel. media
```

- El motor no evalúa una zona deshabilitada ni toca sus relés. En el Panel sale
  en gris con «deshabilitada».
- Al corregirla y volver a guardar desde el mapeador, la línea desaparece y la
  zona vuelve a funcionar. El valor no se arrastra: se recalcula en cada guardado.
- Solo el booleano `false` deshabilita (`"false"` entre comillas no cuenta).
- **Ojo al actualizar:** una zona que ya funcionaba con suelo · frío y sin
  sensor de humedad pasa a contar como conflicto, y el primer guardado desde
  el Visual la deshabilita. Antes de guardar sale un aviso con la lista de
  zonas: revisarla.

---

## Motor de clima: velocidad por dimmer y fancoil multizona

Dos opciones de zona para fancoils que no son «una válvula y tres relés de
velocidad por zona». Las zonas que no las usan funcionan igual que siempre.

### Velocidad por dimmer 0-10 V (`velocidad_fancoil.dimmer`)

En vez de tres relés (baja, media, alta), la velocidad la da un dimmer 0-10 V,
que en Home Assistant es una `light.` con brillo.

```yaml
    velocidad_fancoil:
      mode_source: {type: climate_fan, entity: "climate.termostato_z2"}
      dimmer:
        entidad: "light.dimmer_velocidad_s1"
        niveles: {low: 33, medium: 66, high: 100}   # % de brillo → 3,3 / 6,6 / 10 V
```

- **Sin demanda** (o con la climatización por aire apagada): el dimmer se
  apaga → 0 V.
- **Con demanda**: el dimmer va al % de la velocidad del termostato (`fan_mode`)
  o de la entidad de velocidades. En `auto`, el motor elige la velocidad por la
  diferencia con la consigna, como con relés.
- Sin `niveles`, se usan 33 / 66 / 100 %. Cada nivel es un % entre 1 y 100 y
  tienen que ir de menos a más.
- El dimmer pasa por las mismas protecciones que un relé: no se le manda nada
  si está caído, no se repite el mismo nivel antes del rate limit (un cambio de
  velocidad sí sale al momento), se reafirma tras un corte de luz y cada cambio
  queda en el registro («dimmer 33 % → 66 %»).
- El antibloqueo de fancoils (impulso) **no** actúa sobre dimmers.
- La validación rechaza: `dimmer` que no sea un mapa, una entidad que no sea
  `light.`, niveles fuera de 1-100 o desordenados, y relés y dimmer a la vez.
- **En el Mapeador:** zona con aire → «Salida de las velocidades» → **Un dimmer
  0-10 V** → poner los tres % → conectar el puerto **Dimmer** con la luz del
  dimmer en la lista de dispositivos. El puerto Dimmer solo acepta luces, y una
  luz solo se puede conectar al puerto Dimmer.

### Fancoil multizona (`fancoil_multizona`)

Un fancoil con varias zonas y **una sola válvula**: cada zona tiene su
termostato y su velocidad, pero todas comparten la `entidad_fancoil`.

```yaml
  - numero_zona: 2
    entidad_fancoil: "switch.rele_fan_p2_l1"
    fancoil_multizona: true
  - numero_zona: 3
    entidad_fancoil: "switch.rele_fan_p2_l1"
    fancoil_multizona: true
```

- La válvula se abre si **cualquiera** de sus zonas pide aire y se cierra
  cuando no pide ninguna. Sale una sola orden por válvula.
- Solo se agrupa si **todas** las zonas que comparten la válvula tienen
  `fancoil_multizona: true`. Si alguna no lo tiene:
  - en el **Mapeador** es un **conflicto** y esas zonas se guardan
    deshabilitadas (como cualquier relé compartido);
  - en la **validación** es un **aviso**, no un error, para que un motor que
    hoy arranca con un YAML escrito a mano no deje de arrancar al actualizar.
    Sin agrupar, la zona sin demanda cierra la válvula de la que pide: hay que
    marcarlas todas o separarlas.
- Solo se comparte la válvula. Los suelos, las velocidades y el resto de
  relés de la zona siguen sin poder compartirse (salvo el baño).
- **En el Mapeador:** marcar **Fancoil multizona (válvula compartida)** en cada
  zona del fancoil y conectar la misma válvula en todas. Una zona marcada cuya
  válvula no comparte nadie sale con un aviso suave, sin deshabilitarse.

---

## Motor de clima: relés por modo (`relays.por_modo`)

Bloque opcional del `termostatos.yaml`, para relés que no dependen de la
demanda de ninguna zona, solo de si el sistema está en **Calentar** o en
**Enfriar**. Por ejemplo, válvulas de tres vías de cambio de temporada.

```yaml
global:
  relays:
    aerotermia: {...}
    bombas: {...}
    por_modo:
      calentar: ["switch.ws_rtu_do8", "switch.ws_rtu_do9"]
      enfriar: []
```

- Cada relé está en **ON** si el `input_boolean` de su lista
  (`selectors.calentar` / `selectors.enfriar`) está en `on`, y en **OFF**
  en cualquier otro caso, también con todo apagado.
- No mira la demanda ni las climatizaciones por aire o por suelo. Con
  Calentar puesto, el relé está en ON aunque ninguna zona pida y aunque el
  motor esté en «solo ACS».
- Un relé que esté en las dos listas está en ON si cualquiera de los dos
  selectores está en `on`.
- Si el selector está `unavailable` o `unknown` (un reinicio de HA), sus
  relés **no se tocan**.
- Sin retardos. Pasan por las mismas protecciones que el resto (debounce,
  rate limit, forzados manuales) y salen en el registro.
- La validación rechaza: un bloque que no sea un mapa, claves distintas de
  `calentar`/`enfriar`, entidades que no sean `switch.`/`input_boolean.` y
  relés que el motor ya mande por otra vía (aerotermia, bombas o relés de
  zona).
- La validación también rechaza los miembros de un helper de grupo que
  ya mande el motor (por ejemplo, un DO de la aerotermia agrupada).
- Con los dos selectores en `on` a la vez, manda Calentar, como en el
  cálculo del modo.
- **Cómo añadirlo:** panel → Clima → pestaña **Mapeador** → en el selector,
  **G · Control de aerotermia** → grupo **Relés por modo clima** → tocar el
  puerto **Calentar** (o **Enfriar**) y después el relé en la lista de
  dispositivos → **Guardar**. Un mismo relé puede ir a los dos puertos.
  Guardar hace un respaldo, valida y recarga el motor en caliente. Si no
  valida, el motor sigue con la configuración anterior.
- También se puede escribir en la vista **YAML** del Mapeador (Editar →
  bloque bajo `relays:` → Validar → Guardar y recargar). Si el bloque está
  mal escrito, el Visual enseña los dos puertos bloqueados y lo conserva tal
  cual al guardar: no lo «arregla» en silencio.
- ⚠️ **No editar el fichero a mano por SSH.** El motor de clima no vigila
  el fichero: no lo recarga, y el texto no pasa por la validación. Si
  tiene una errata, en el siguiente reinicio del add-on el motor no
  arranca y la instalación se queda sin control de clima.
- En el Panel, vista **Actuadores**, salen en la tarjeta «Relés por modo
  clima» (después de aerotermia y bombas) con el deslizador OFF · AUTO · ON
  para forzarlos. También se ven en el registro (ON / OFF / FRENO).

---

## Cableado del Bus F1/F2

### Configuración del Conversor RS485

**Protocolo:** NASA sobre RS485 (9600 baud, 8 bits datos, paridad PAR, 1 stop — 9600 8E1)

**Conexión a la aerotermia:**
- **Borne F1** de la unidad → **terminal RX/A** del conversor
- **Borne F2** de la unidad → **terminal TX/B** del conversor
- El bus F1/F2 solo transmite señal; el conversor necesita **alimentación propia** (típicamente 5–36 V DC).

### Resolución de Problemas

| Síntoma | Causa Probable | Solución |
|---------|---|---|
| No llega nada (error "Sin datos") | Cableado o polaridad | Revisar conexión; si persiste, invertir F1 y F2 |
| Tramas incompletas o CRC incorrecto | Paridad configurada incorrectamente | Verificar 8E1 en el conversor |
| Conexión se abre/cierra | Problemas de estabilidad en red WiFi o serie | Acercar el conversor o usar cable blindado; leer la máquina menos a menudo (Aerotermia → Avanzado → Lectura) |

### Documentación Completa

Para detalles técnicos completos sobre:
- Descripción de pines del conversor USR-DR164/DR302
- Configuración avanzada (modos, reset, tiempos)
- Alternativas de transporte (RS485-Ethernet, USB directo)
- Pruebas y diagnóstico

Para más detalles completos sobre pins del conversor, configuración avanzada, alternativas de transporte y pruebas, consulte `aerotermia-485/conexion-hardware.md` (en este mismo repositorio).

---

## Entidades Publicadas en Home Assistant

Con el módulo Aerotermia en marcha, el add-on publica automáticamente entidades MQTT discovery, un dispositivo por máquina:

### Sensores (Siempre)
- Temperatura exterior
- Temperatura de agua (entrada, salida)
- Caudal de agua
- Presión de agua
- Frecuencia del compresor
- Potencia eléctrica instantánea
- Energía eléctrica acumulada
- Potencia térmica instantánea
- Energía térmica acumulada
- COP (Coeficiente de Rendimiento)
- Estado operacional
- Modo actual
- Código de error
- Diagnóstico del bus

### Mandos (solo los que aparecen: Aerotermia → Avanzado)
- **Encender y apagar:** interruptor
- **Modo:** selector de calefacción o refrigeración
- **Consigna de agua:** caja numérica, entre la consigna mínima y la máxima
- ~~**Modo silencioso**~~: retirado en la v0.2 hasta confirmar el registro contra la
  máquina (ver la nota en «Ajustes dentro de cada módulo»). Sigue disponible en el panel.

### ACS (solo si la máquina «Tiene ACS»)
- Temperatura sonda ACS
- Consigna de ACS
- Estado producción ACS

Las entidades de cada máquina se agrupan bajo un dispositivo llamado «Aerotermia `<nombre>`», con disponibilidad vinculada al estado de conexión del bus.

---

## El módulo Aerotermia en el panel

Se abre desde el menú lateral de Home Assistant (**Llars Control**) → Inicio → tarjeta
**Aerotermia**. Tiene cuatro secciones: **Panel**, **Puesta en marcha**, **Registro** y
**Avanzado**.

### Secciones

La sección **Panel** enseña:

- **Estado Actual:** Marcha, modo, válvula ACS, deshielo
- **Control:** los mandos del día a día — encendido, modo, consigna, ACS, silencioso,
  ausencia. Es la escritura rápida y frecuente; para la puesta en marcha completa está
  la pestaña propia (ver abajo).
- **Energía:** COP, potencias, energías acumuladas
- **Temperaturas:** Impulsión, retorno, exterior, ACS
- **Otros:** Diagnósticos adicionales
- **Actuadores:** Bomba agua, válvulas, ventilador
- **Comunicaciones:** Estado de conexión, interfaz (TCP/serie), salud del bus, identificación de máquina
- **Protección y avería:** lo que está activo ahora; el historial está en **Registro**

La sección **Avanzado** tiene, arriba, los ajustes de «Ajustes dentro de cada módulo» y,
debajo, la tabla completa de registros NASA con búsqueda y filtros, para mirar el bus en
crudo (ver «Puesta en marcha» abajo).

### Puesta en marcha

Pestaña propia, para la instalación inicial y para cualquier ajuste de instalador
posterior. Reúne los parámetros de configuración de la máquina (lo que antes eran los FSV
del mando) agrupados por tema — ley de agua, ACS, apoyos eléctricos, fotovoltaica, etc. —
cada uno con su nombre en castellano, su explicación y el rango en el que se puede mover.

**Los cambios no se escriben hasta pulsar «Aplicar».** Cada valor que tocas en la pestaña
se queda marcado como pendiente; puedes cambiar varios parámetros de varios grupos y se
envían todos juntos al pulsar el botón. Hasta ese momento la máquina no ha recibido nada:
puedes cerrar la pestaña o recargar la página y se pierden, sin riesgo.

**Un valor marcado «sin confirmar» no es un error de la interfaz.** Significa que el panel
escribió el registro pero la máquina no ha devuelto ese valor como el vigente. La causa más
habitual en obra: el mando cableado escribe sobre el mismo bus F1/F2, y si alguien lo tiene
delante puede pisar el cambio justo después de que el panel lo mande. Esa fila se deja
marcada a propósito, en vez de darla por buena, para que el técnico compruebe con el mando
qué ha quedado realmente antes de irse.

**Los grupos que aparecen en gris no son un fallo de la instalación.** Salen así porque la
propia máquina ha declarado, en uno de sus parámetros, que ese equipo no existe en esta
instalación: sin depósito de ACS no hay nada que ajustar en el grupo de ACS, sin resistencia
de apoyo no hay nada que ajustar en apoyos, sin fotovoltaica no hay nada que ajustar en red.
El parámetro que reabre cada grupo (por ejemplo, «Hay depósito de ACS») está dentro del
propio grupo gris, así que sigue siendo accesible: se cambia ese primero y el resto del
grupo se activa.

La antigua pestaña **FSV se ha retirado**. Sus 101 parámetros están todos aquí, explicados
y agrupados por tema; los cinco que ninguna documentación de Samsung nombra (FSV 3034,
4014, 5031, 5032, 5033) están en su propio grupo, «Sin documentar», en solo lectura para no
perderlos de vista. Lo único que se conservaba de utilidad real de aquella pestaña — la
lectura en bloque, porque muchos de estos parámetros no llegan por broadcast y hay que
pedirlos activamente — es ahora el botón **«Leer todo de la máquina»** de esta pantalla.

**Avanzado es la vista en crudo, no una válvula de escape.** Enseña los 651 registros del
bus con sus nombres de máquina, para mirar lo que sea; pero **escribir, solo escribe lo que
está en el catálogo**, exactamente los mismos parámetros que Control y Puesta en marcha y
con los mismos valores permitidos. Un registro que no esté catalogado no trae botón
«Editar» y la API lo rechaza. La diferencia con las otras dos pestañas es que aquí no hay
nombre en castellano, ni explicación, ni agrupación: es la misma escritura, sin ayuda.

Si algún día hace falta tocar un registro que el catálogo todavía no conoce, **se añade al
catálogo** (`gestor/rootfs/app/data/catalogo.yml`), con su etiqueta y su explicación. No
hay ninguna otra puerta, y es a propósito: la explicación obligatoria es la red de
seguridad que sustituyó a la lista blanca de la v0.1.

### Funciones

- **Lectura bajo demanda:** Click en un registro para leerlo activamente
- **Escritura:** Formulario con confirmación explícita (solo registros habilitados)
- **Auditoría:** Log completo de cambios (quién, cuándo, valor anterior, valor nuevo)

> El catálogo (`gestor/rootfs/app/data/catalogo.yml`) es la única fuente de qué se puede
> escribir y **con qué valor**, por las tres vías (Control, Puesta en marcha y Avanzado en
> el panel; los controles de Home Assistant por MQTT): un registro que no esté catalogado
> con su etiqueta, su ayuda y sus opciones o su rango no se escribe, y un valor que no esté
> entre las opciones declaradas —o fuera del rango resuelto— se rechaza y se audita. Lo que
> no está en el catálogo no se escribe por ninguna parte.

---

## Logs y Diagnóstico

### Archivo de Auditoría

Ubicación: `/data/audit.jsonl` en el Home Assistant.

Registro JSONL de toda escritura (UI técnica o MQTT) con timestamp, usuario, registro, valores anterior/nuevo y resultado.

### Historial de Errores

Ubicación: `/data/errores.jsonl` en el Home Assistant.

Log de cambios en el código de error (aparición y resolución) con timestamp.

### Logs de aplicación

Ver en: Home Assistant → Add-ons → **Llars Control** → Pestaña **Registros**.

---

## Soporte y Reportes de Errores

Para problemas:
1. Revise los **Registros** del add-on (pestaña Logs en Home Assistant).
2. Verifique la conexión del bus en Aerotermia → Panel → Comunicaciones.
3. Si es necesario, reporte el problema incluyendo:
   - El fichero de instalación (`instalacion.yaml`)
   - Últimos registros del add-on
   - Archivo de auditoría relevante

Repositorio: https://github.com/douglascrcllarsos/llars-control
