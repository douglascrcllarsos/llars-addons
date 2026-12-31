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
| **Desplazamiento de la ley de agua** | Una caja numérica, «Consigna agua», para subir o bajar toda la ley de agua. |
| **Modo silencioso** | Nada por ahora (ver la nota). |

- **Desplazamiento mínimo y máximo** (°C; de fábrica, −5,0 y 5,0): cuánto se puede bajar y
  subir el desplazamiento desde Home Assistant. El mínimo tiene que ser menor que el máximo.
- Con «Solo lectura» activado, ningún mando escribe en la máquina aunque aparezca.
- Desde la 0.18.0 no hay mando «Modo»: calefacción o refrigeración lo decide la máquina
  según lo que se le pida. En Home Assistant queda el sensor «Modo», de lectura. Al
  actualizar, el selector antiguo se retira solo.
- La caja «Consigna agua» conserva su nombre y su entidad en Home Assistant. Lo que mueve
  es el desplazamiento de la ley de agua, no una temperatura de impulsión.

> **Modo silencioso: retirado desde la v0.2.** El interruptor no se publica en Home
> Assistant. El registro que conmuta el modo silencioso (`0x4046`) tiene dos valores y la
> tabla del protocolo se contradice sobre cuál es «encendido». Hasta comprobarlo en una
> máquina, no se le pone delante al cliente. En el panel sigue disponible, en Aerotermia →
> Panel → Mandos.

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
400 ppm. «Guardar» guarda la calibración; el interruptor activa o desactiva la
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

## Módulo Alarmas

Alarmas vigila todos los módulos de la instalación y avisa cuando algo falla. Está siempre: no se
activa ni se quita. Es la primera tarjeta de Inicio, y en los demás módulos una campana en la barra
dice cuántas alarmas hay.

### Cómo vive una alarma

| Estado | Qué significa |
|---|---|
| En espera | Se ha visto el fallo, pero aún no ha durado lo bastante. No se avisa. |
| Activa | El fallo ha durado su tiempo de espera. Se avisa una vez. |
| Recuperándose | El fallo ha desaparecido. Si vuelve antes de que pase el tiempo de recuperación, la alarma sigue siendo la misma y no se avisa otra vez. |

- Cuando falla algo de lo que dependen otros aparatos (Home Assistant, MQTT, una antena), se avisa
  de la causa y no de cada aparato.
- Los cinco primeros minutos tras arrancar el complemento no se abre ninguna alarma.
- Si de un dato no se sabe nada (el módulo no contesta), la alarma se queda como estaba: «Sin dato»
  no es «está bien».

### Pestañas

- **Activas:** lo que hay ahora, por módulo.
- **Registro:** cada alarma con cuándo empezó, cuándo acabó y por qué se cerró.
- **Configuración:** qué alarmas hay y con qué tiempos.
- **Envío:** a dónde se mandan.

### Configuración

**Alarmas fijas.** Vienen con el programa, agrupadas por módulo; solo salen las de los módulos de
esta instalación. De cada una se puede cambiar si está activada, la espera y la recuperación.
De partida vienen activadas las de «Sin conexión» y las de avería (aerotermia, VMC e inversor); el
resto, apagadas.

**Alarmas personalizadas.** Para un valor fuera de límite: un dato (de la aerotermia, la VMC, el
inversor o una entidad de Home Assistant), una condición (mayor o menor que un umbral) y un valor
de vuelta, que evita que la alarma entre y salga cuando el valor baila alrededor del umbral.
Máximo 50.

**Añadir recomendadas.** Propone alarmas personalizadas ya rellenas (por ejemplo, presión de agua
baja) solo para los datos que esta instalación tiene. Nada se crea solo: se marcan y se añaden.

### Envío: dar de alta un grupo de Telegram

Hace falta un bot (uno para toda la empresa vale) y un grupo donde estén los técnicos.

1. En Telegram, abrir una conversación con **@BotFather**.
2. Escribir `/newbot` y seguir los pasos (nombre y usuario del bot).
3. Copiar la clave que da al final. Es como una contraseña: no compartirla.
4. Crear el grupo de Telegram (o usar uno que ya exista) y añadir el bot como un miembro más.
5. Escribir en el grupo un mensaje que empiece por `/`, por ejemplo `/hola`.
6. En un navegador, abrir `https://api.telegram.org/bot<CLAVE>/getUpdates`, con la clave en lugar
   de `<CLAVE>`.
7. Buscar `"chat":{"id":` : el número que sigue, con su signo menos, es el identificador del grupo
   (por ejemplo `-1001234567890`).
8. En Llars Control: Alarmas → Envío → «Añadir grupo de Telegram».
9. Poner un nombre, la clave del bot y el identificador del grupo, y «Guardar».
10. Abrir el grupo recién creado y pulsar «Enviar prueba». Debe llegar «PRUEBA · nombre de la
    instalación».

El mismo bot sirve para todas las instalaciones; cada una puede escribir en el mismo grupo o en
uno distinto. Una vez guardada, de la clave solo se ven los cuatro últimos caracteres.

### Qué llega y cuándo

- Un mensaje cuando una alarma pasa a activa. No se repite mientras siga activa.
- Las alarmas que saltan en el mismo minuto llegan juntas en un mensaje.
- Como mucho 6 mensajes por hora y grupo; lo que no cabe espera y sale junto.
- Sin internet, se reintenta (al minuto, a los 2, a los 5 y luego cada 15) durante 24 horas.
- Telegram no depende de la VPN: basta con que la instalación tenga internet.
- Al instalar, las alarmas que ya estaban activas llegan en un solo mensaje, «Alarmas ya activas
  al instalar», después del primer mensaje que llegue al grupo.

### Enlace en el mensaje

Cada mensaje acaba con la dirección para abrir la instalación. Es la de Tailscale: al abrir
Alarmas → Envío desde Tailscale el campo sale relleno y se guarda con «Guardar». Desde la red
local no se rellena. Se puede corregir a mano.

### Si «Enviar prueba» falla

| Mensaje | Qué mirar |
|---|---|
| clave del bot no válida | La clave está mal copiada o el bot se ha borrado. |
| grupo no encontrado | El identificador está mal; suele faltar el signo menos. |
| el bot no está en el grupo | Añadir el bot al grupo, o lo han echado. |
| Telegram respondió 400 | El grupo ha pasado a «supergrupo» y su identificador ha cambiado: repetir los pasos 5 a 7. |
| sin internet / sin respuesta de Telegram | La instalación no llega a internet. |

### Dónde se guarda

- `/config/alarmas.yaml`: qué alarmas hay y sus tiempos. Va en las copias de seguridad de Home Assistant.
- `/data/alarmas/`: estado, registro y grupos de envío (con la clave del bot).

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
- Modo actual (calefacción o refrigeración; solo lectura)
- Código de error
- Diagnóstico del bus

### Mandos (solo los que aparecen: Aerotermia → Avanzado)
- **Encender y apagar:** interruptor
- **Desplazamiento de la ley de agua:** caja numérica «Consigna agua», entre el
  desplazamiento mínimo y el máximo
- ~~**Modo**~~: retirado en la 0.18.0. El modo lo decide la máquina; se ve en el sensor
  «Modo actual». La entidad del selector se retira sola al actualizar.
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
**Aerotermia**. Tiene tres secciones: **Panel**, **Registro** y **Avanzado**.

### Panel

De arriba abajo: el esquema de la instalación, los mandos, la ley de agua y las lecturas.

#### Esquema

Un dibujo de la instalación con los datos de ahora:

- **La máquina**, a la izquierda, con su ventilador. Encima, lo que está haciendo:
  «Calefacción», «Refrigeración», «Agua caliente», «Deshielo» o «Parada». El ventilador
  gira cuando la máquina está en marcha.
- **Debajo de la máquina**, el compresor (Hz) y el consumo eléctrico (kW). El consumo sale
  en amarillo cuando la máquina consume y en gris si es 0 o no hay dato.
- **Junto a la máquina**, la temperatura exterior, la impulsión, el caudal y el retorno.
  En el retorno, la bomba (con su porcentaje, si la máquina lo da) y la presión del agua,
  si hay sensor.
- **A la derecha**, el depósito de agua caliente sanitaria (temperatura y consigna) y la
  climatización («Calor», «Frío» o «En reposo»). En una máquina sin depósito de ACS, el
  dibujo sale sin él.
- **Los tubos** dicen la temperatura del agua con el color: naranja la más caliente, azul
  la más fría y gris cuando no circula. Los puntos que corren marcan hacia dónde va el agua.
- **Sin conexión**, el dibujo se atenúa, enseña los últimos valores y avisa con
  «Sin conexión con la máquina». Abajo a la derecha dice de cuándo es la última lectura.

En el móvil el dibujo no encoge: se desliza a los lados con el dedo.

#### Mandos

Están siempre a la vista y **se envían a la máquina al tocarlos**. No hay botón de aplicar.

| Mando | Qué hace |
|---|---|
| **Climatización** | Enciende o apaga la calefacción y la refrigeración. |
| **Modo silencioso** | Limita el ruido de la unidad exterior. |
| **Agua caliente sanitaria** | Enciende o apaga la producción de agua caliente. |
| **Consigna del depósito** | Temperatura a la que se calienta el depósito. Se cambia con «−» y «+» y se envía al dejar de pulsar. |

- En una máquina sin depósito de ACS solo salen los dos primeros.
- Si la máquina no acepta un cambio, el panel lo dice en un aviso («rechazado» o
  «sin confirmar») y el mando vuelve a enseñar lo que tiene la máquina.
- Con «Solo lectura» activado, o sin conexión, los mandos no envían nada.

Tres mandos de versiones anteriores ya no están en el Panel:

- **Modo.** Calefacción o refrigeración lo decide la máquina según lo que se le pida. Se
  sigue viendo, como lectura, en el esquema y en «Temperaturas».
- **Consigna de impulsión.** La calcula la máquina con la ley de agua. El Panel enseña la
  consigna calculada.
- **Desplazamiento de la ley de agua.** Se cambia en «Ley de agua» → «Ajustar».

#### Ley de agua

La máquina calcula a qué temperatura impulsa el agua con la ley de agua y la temperatura
exterior. El bloque enseña la ley que está en uso (suelo radiante o fancoil):

- **La gráfica.** La línea gruesa es la ley en uso, con su cifra en cada extremo. Si hay
  desplazamiento, la ley sin desplazar sale en una línea fina de puntos.
- **La mirilla** (un círculo con cuatro marcas) es la consigna calculada con la
  temperatura exterior de ahora.
- **El rombo** blanco es la impulsión actual. Cuanto más cerca de la mirilla, mejor sigue
  la máquina su consigna.
- **La franja de cifras**, debajo: consigna calculada, impulsión actual (y cuánto se
  separa de la consigna), exterior, desplazamiento y ley en uso con sus dos extremos.

«Ocultar» recoge el bloque en una sola línea con la consigna, la impulsión actual, la
exterior, la ley y el desplazamiento. «Mostrar» lo vuelve a abrir. El panel recuerda la
última elección en ese navegador.

El rombo no sale cuando no hay impulsión que comparar: con la máquina en espera o
produciendo agua caliente sanitaria. En refrigeración la gráfica sale atenuada, porque es
la ley de calefacción y no se está aplicando. En los tres casos lo dice una nota debajo.

**«Ajustar»** abre una ventana con la gráfica en grande y estos valores:

| Valor | Qué es |
|---|---|
| **Ley en uso** | Suelo radiante o fancoil. |
| **Desplazamiento** | Sube o baja toda la ley los grados que se pongan. |
| **Extremo de frío** | La temperatura exterior más fría de la ley y el agua que le corresponde. |
| **Extremo templado** | La temperatura exterior más cálida de la ley y el agua que le corresponde. |

- Las dos temperaturas exteriores son las mismas para suelo radiante y para fancoil. La
  temperatura del agua de cada extremo es propia de cada ley.
- La gráfica de la ventana se mueve con cada cambio, pero **no se envía nada hasta pulsar
  «Guardar»**. «Cancelar», la «×» o Escape cierran sin cambiar la máquina.
- Si la máquina no acepta alguno de los valores, la ventana se queda abierta y dice cuál.
  Los demás ya están guardados.

Si el bloque dice «Sin datos de la ley de agua», pulsar «Leer de la máquina».

#### Lecturas

Seis bloques. En una máquina sin depósito de ACS no sale el de agua caliente.

| Bloque | Qué enseña |
|---|---|
| **Temperaturas** | Impulsión y retorno, el salto entre las dos, la consigna calculada, la exterior y el modo. |
| **Agua caliente sanitaria** | Temperatura del depósito, consigna y estado («Calentando», «En reposo» o «Apagada»). |
| **Energía** | COP instantáneo; potencia eléctrica y térmica de ahora; energía eléctrica y térmica de las últimas 24 h; energía acumulada. |
| **Hidráulica** | Caudal, bomba de agua, presión (si hay sensor), compresor, ventilador y hacia dónde produce la máquina. |
| **Protección y avería** | Lo que está activo ahora y desde cuándo, y si hay deshielo. El historial está en **Registro**. |
| **Comunicaciones** | Conexión al bus, interfaz, tramas correctas y con error, reconexiones, máquina y número de serie. |

**Energía de las últimas 24 h.** Es el contador de ahora menos el de hace 24 horas. El
valor de hace 24 horas sale del historial de Home Assistant. Si Home Assistant no lo tiene
(complemento recién instalado, o parado a esa hora), sale «—». Se actualiza cada cinco
minutos.

### Registro

El historial de la máquina, con fecha y hora: protecciones, averías, escrituras, vida del
bus, acciones del panel y cambios de la instalación. Se filtra por tipo y con el buscador.

### Avanzado

De arriba abajo:

1. **Mandos de esta aerotermia en Home Assistant** y **Lectura**: los ajustes de «Ajustes
   dentro de cada módulo».
2. **Ajustes de la máquina**: los parámetros de instalador.
3. **Registros (avanzado)**: la tabla completa de registros del bus.

#### Ajustes de la máquina

Los parámetros de instalador de la máquina (los FSV del mando y algunos registros más),
por grupos: agua caliente sanitaria, legionela, apoyos eléctricos, bomba y zonas,
fotovoltaica y red… Sustituyen a la antigua pestaña «Puesta en marcha».

- **Los grupos salen plegados.** Al pulsar uno se abre; al lado del título dice cuántos
  ajustes tiene.
- **Cada ajuste ocupa una línea:** su código, siempre a la vista (el número FSV o la
  dirección del registro), el nombre, la explicación en la «i», el valor que tiene la
  máquina y el botón «Cambiar».
- **«Cambiar»** abre la ventana de escritura de siempre, con las opciones o el rango
  permitido. Se cambia un ajuste cada vez y se envía al confirmarlo en esa ventana.
- **El buscador** encuentra un ajuste por su código o por su nombre («3042», «0x4066»,
  «legionela»). Mientras se busca, salen abiertos los grupos con algún resultado.
- **«Releer parámetros»** vuelve a pedir todos los valores a la máquina. Tarda unos
  segundos. Hace falta porque la máquina no envía estos parámetros por su cuenta.
- Un ajuste marcado «Solo lectura» se ve pero no se puede cambiar.

Ya no hay barra «Aplicar» ni filtros «Solo lo esencial» y «Sin lo raro».

Los grupos «Control diario» y «Emisores y ley de agua de calefacción» no salen aquí: lo
suyo se maneja en el Panel, con los mandos y con «Ajustar».

**Un cambio «sin confirmar» no es un error del panel.** Significa que el panel escribió
el valor pero la máquina no lo ha devuelto como vigente. La causa más habitual en obra:
el mando cableado escribe sobre el mismo bus F1/F2, y si alguien lo tiene delante puede
pisar el cambio justo después de que el panel lo mande. Comprobar con el mando qué ha
quedado realmente antes de irse.

**Un grupo atenuado no es un fallo de la instalación.** Sale así porque la propia máquina
ha declarado, en uno de sus parámetros, que ese equipo no existe: sin depósito de ACS no
hay nada que ajustar en el grupo de ACS, sin resistencia de apoyo no hay nada que ajustar
en apoyos. Al abrirlo dice el motivo. El parámetro que lo reactiva (por ejemplo, «Hay
depósito de ACS») está dentro del propio grupo.

Los parámetros que ninguna documentación de Samsung nombra (FSV 3034, 4014, 5031, 5032 y
5033) están en su propio grupo, «Sin documentar», en solo lectura.

#### Registros (avanzado)

**Es la vista en crudo, no una válvula de escape.** Enseña los 651 registros del bus con
sus nombres de máquina, con búsqueda y filtros, para mirar lo que sea; pero **escribir,
solo escribe lo que está en el catálogo**, exactamente los mismos parámetros que el Panel
y «Ajustes de la máquina», y con los mismos valores permitidos. Un registro que no esté
catalogado no trae botón «Editar» y la API lo rechaza. Aquí no hay nombre en castellano,
ni explicación, ni agrupación: es la misma escritura, sin ayuda.

Si algún día hace falta tocar un registro que el catálogo todavía no conoce, **se añade al
catálogo** (`gestor/rootfs/app/data/catalogo.yml`), con su etiqueta y su explicación. No
hay ninguna otra puerta, y es a propósito: la explicación obligatoria es la red de
seguridad que sustituyó a la lista blanca de la v0.1.

### Funciones

- **Lectura bajo demanda:** Click en un registro para leerlo activamente
- **Escritura:** Formulario con confirmación explícita (solo registros habilitados)
- **Auditoría:** Log completo de cambios (quién, cuándo, valor anterior, valor nuevo)

> El catálogo (`gestor/rootfs/app/data/catalogo.yml`) es la única fuente de qué se puede
> escribir y **con qué valor**, por todas las vías (los mandos y la ley de agua del Panel,
> «Ajustes de la máquina» y «Registros» en Avanzado; los controles de Home Assistant por
> MQTT): un registro que no esté catalogado con su etiqueta, su ayuda y sus opciones o su
> rango no se escribe, y un valor que no esté entre las opciones declaradas —o fuera del
> rango resuelto— se rechaza y se audita. Lo que no está en el catálogo no se escribe por
> ninguna parte.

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
