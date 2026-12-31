# Changelog

Todos los cambios notables en este proyecto están documentados en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto se adhiere a [Versionado Semántico](https://semver.org/lang/es/).

## 0.23.0 — 2026-12-31

### Añadido
- **Módulo Alarmas.** Vigila todos los módulos y avisa cuando algo falla. Está en todas las instalaciones, es la primera tarjeta de Inicio y tiene una campana en la barra de los demás módulos. Pestañas: Activas, Registro, Configuración y Envío.
- **Alarmas fijas y personalizadas.** Las fijas vienen con el programa, por módulo; de partida solo están activadas las de «Sin conexión» y las de avería. Las personalizadas avisan de un valor fuera de límite (aerotermia, VMC, inversor o una entidad de Home Assistant), con umbral y valor de vuelta. «Añadir recomendadas» propone las que tienen sentido en cada instalación; ninguna se crea sola.
- **Envío por Telegram.** Uno o varios grupos de Telegram por instalación, con «Enviar prueba». Un mensaje por alarma, agrupado por minuto, con un tope de 6 mensajes por hora y grupo y reintentos durante 24 horas si no hay internet. El mensaje lleva la dirección de Tailscale de la instalación.

### Cambiado
- **Aerotermia: «conectada» quiere decir que llegan datos.** Antes bastaba con que el conversor estuviera abierto; ahora, tres minutos sin ningún dato de la máquina cuentan como sin conexión, en Inicio y en las entidades de Home Assistant.
- El complemento mantiene siempre una conexión con Home Assistant, también en instalaciones sin Clima ni Watchdog: Alarmas la necesita.

## 0.22.0 — 2026-12-28

### Añadido
- **Clima: varios relés para pedir calor o frío a la aerotermia.** «Aerotermia · Calor» y «Aerotermia · Frío» admiten uno o varios relés, como las bombas. Con demanda se encienden todos juntos, con los retardos de siempre; si alguien apaga uno a mano, el motor lo vuelve a encender en su siguiente pasada (como mucho, a los minutos de «reafirmar», 10 por defecto), igual que el resto de relés. Para casas con dos aerotermias en un depósito común o una aerotermia que se pide con dos relés.
- Con un solo relé no cambia nada: la configuración se guarda igual que antes.

## 0.21.0 — 2026-12-14

### Cambiado
- **Watchdog: la vigilancia por termostato es solo para el Aqara W100.** El detector de silencio, el sondeo, el ciclo de modo, la entrevista automática, la ronda nocturna y la guarda de antena se pensaron para el W100; en otros modelos daban «sin respuesta» y entrevistas sin motivo (el sondeo pide un dato que solo tiene el W100). Ahora los demás termostatos no se sondean, no se ciclan, no entran en la ronda y no cuentan para la guarda de antena. Siguen valiendo para todos los termostatos los límites de consigna, y para toda la instalación la vigilancia de las antenas de Zigbee2MQTT.
- **Clima → «Conexión dispositivos»: un termostato que no es W100 se ve, sin vigilancia.** Conserva conexión, último mensaje y señal; «Watchdog · 7 d» sale con una raya y no se le ofrecen «Sondear», «Ciclar» ni «Pausar vigilancia» (sí «Entrevistar en Z2M» y la consigna). La selección múltiple pasa a ser «Seleccionar Aqara W100». El Watchdog dice cuántos W100 vigila.
- **Watchdog: en una casa sin ningún W100 no salen los ajustes de detección por silencio ni de ronda, ni «Ronda ahora».**

## 0.20.1 — 2026-12-14

### Corregido
- **Clima → «Conexión dispositivos»: termostatos y relés que respondían salían «Sin conexión».** Pasaba cuando una entidad del aparato que no se usa (un ajuste del termostato como «frost», o un canal libre del relé) estaba como «desconocido» o sin conexión en Home Assistant. Ahora solo cuentan las entidades mapeadas: el termostato de la zona y los canales con un uso.

## 0.20.0 — 2026-12-14

### Añadido
- **Aerotermia: ley de agua de refrigeración.** El bloque «Ley de agua» lleva un selector «Calefacción | Refrigeración». Abre en la que aplica la máquina (marcada con un punto) y deja ver la otra, con la nota de que ahora no se aplica. «Ajustar» cambia la ley que se está viendo. La ley de refrigeración se lee sola al conectar.
- **Nombre de la instalación.** Se escribe en Inicio → «Editar instalación» → General. Sale en la barra de arriba, en todas las pantallas, y en la pestaña del navegador. Si está vacío se usa el nombre de la casa en Home Assistant. Cambiarlo no pide reiniciar.

### Cambiado
- **Aerotermia: la gráfica de la ley de agua ya no lleva el recuadro de «Consigna» e «Impulsión actual» encima.** Tapaba la curva. Las dos cifras y su diferencia siguen en la franja de debajo.
- **Aerotermia:** en refrigeración, «Consigna calculada» sale de la ley de refrigeración (antes quedaba vacía). Los ajustes de esa ley salen de «Avanzado»: ya están en el Panel.

## 0.19.1 — 2026-12-14

### Corregido
- **Clima → «Conexión dispositivos»: relés que respondían salían «Sin conexión».** Pasaba cuando un interruptor de ajuste del propio relé (la luz de fondo, «Backlight mode») estaba como «desconocido» en Home Assistant. Esos interruptores ya no cuentan: solo las salidas.

## 0.19.0 — 2026-12-14

### Añadido

- **Clima, Panel nuevo.** Esquema de la instalación arriba y tres vistas: «Zonas» (tabla con temperatura, consigna, humedad, modo, salidas y estado), «Actuadores» (un aparato por tarjeta) y «Conexión dispositivos» (conexión, último mensaje, señal y origen de cada aparato).
- **Forzar una salida con caducidad** (15 min, 1 h, 4 h o hasta que se libere), desde el Panel y desde el Mapeador.
- **Conexión dispositivos:** columna «Origen» (instancia de Zigbee2MQTT o integración de Home Assistant), buscador y cabeceras que ordenan. Acciones del Watchdog sobre uno o varios termostatos: sondear, pausar, reanudar y «Más acciones».
- **Zonas:** columna «Humedad» si alguna zona tiene sensor, y cabeceras que ordenan.
- **Registro de Clima:** una sola lista con lo que hace el motor y lo que hace el Watchdog, con filtros por tipo.
- **Filtro por fecha en todos los registros** (Aerotermia, VMC, Fotovoltaica y Clima): «Hoy», «Ayer», «7 días» y «Desde / Hasta».

### Cambiado

- **Clima:** las pestañas quedan en Panel · Mapeador · Watchdog · Registro.
- **Mapeador:** conexiones arriba, destino de cada canal a la vista, resalte al pasar por una zona o un canal, y zoom en el móvil.
- **Watchdog:** un solo bloque de estado, que lleva dentro los avisos. Las opciones que solo valen para el termostato Aqara W100 no salen en casas sin W100.
- El registro del motor de Clima se guarda en disco (2000 entradas) y sobrevive a un reinicio del complemento.

## 0.18.1 — 2026-12-03

### Corregido
- **Aerotermia: el Panel daba la máquina «en espera» con el agua circulando.** Pasaba en instalaciones donde el agua la mueven las bombas de la instalación y la bomba de la máquina está parada. Ahora manda el caudal: si hay caudal, los tubos del esquema van en color, la climatización sale en «Calor» o «Frío» y la ley de agua compara la impulsión con la consigna. La bomba de la máquina se sigue viendo como «OFF».

### Cambiado
- **Aerotermia → Avanzado → «Ajustes de la máquina»:** si hay ajustes que todavía no se han leído de la máquina, un aviso lo dice y recuerda el botón «Releer parámetros».

## 0.18.0 — 2026-12-03

### Añadido
- **Aerotermia: esquema de la instalación en el Panel.** Un dibujo con la máquina, el depósito de agua caliente sanitaria y la climatización, y los datos de ahora junto a cada pieza.
  - Encima de la máquina, lo que está haciendo (calefacción, refrigeración, agua caliente, deshielo o parada). Debajo, el compresor en Hz y el consumo eléctrico en kW: amarillo si consume, gris si es 0 o no hay dato.
  - Junto a la máquina, la impulsión, el caudal y el retorno. Los tubos dicen la temperatura del agua con el color: naranja la más caliente, azul la más fría, gris si no circula.
  - En una máquina sin depósito de ACS, el dibujo sale sin él. En el móvil el dibujo no encoge: se desliza a los lados.
- **Aerotermia: la ley de agua, en el Panel.** Una gráfica con la ley en uso. La mirilla marca la consigna que la máquina calcula con la temperatura exterior de ahora y el rombo, la impulsión actual. Debajo, una franja con las cifras. El bloque se puede ocultar y se queda en una línea.
- **Aerotermia: «Ajustar» la ley de agua.** Abre una ventana con la gráfica en grande para cambiar la ley en uso (suelo radiante o fancoil), el desplazamiento y los dos extremos. No se envía nada a la máquina hasta pulsar «Guardar».
- **Aerotermia: energía de las últimas 24 h**, eléctrica y térmica, en el bloque «Energía». Es el contador de ahora menos el de hace 24 horas, que sale del historial de Home Assistant. Si no hay historial, sale «—».
- **Aerotermia → Avanzado: «Ajustes de la máquina».** Los parámetros de instalador, por grupos plegados. Cada ajuste va en una línea, con su código siempre a la vista (número FSV o dirección del registro), la explicación en la «i», el valor y el botón «Cambiar». Hay un buscador por código o nombre y el botón «Releer parámetros».

### Cambiado
- **Aerotermia: Panel nuevo.** De arriba abajo: esquema, mandos, ley de agua y lecturas.
  - Los mandos están siempre a la vista y se envían al tocarlos: Climatización, Modo silencioso, Agua caliente sanitaria y Consigna del depósito. En una máquina sin depósito de ACS salen solo los dos primeros.
  - Las lecturas van en seis bloques: Temperaturas, Agua caliente sanitaria, Energía, Hidráulica, Protección y avería, y Comunicaciones.
  - El desplazamiento de la ley de agua ya no es un mando del Panel: se cambia en «Ajustar».
- **Aerotermia: los ajustes de instalador se cambian de uno en uno**, en Avanzado → «Ajustes de la máquina», con la ventana de escritura de siempre. Los de uso diario y los de la ley de agua de calefacción no salen ahí porque ya están en el Panel.
- **Aerotermia → Avanzado → Mandos en Home Assistant:** «Consigna de agua» pasa a llamarse «Desplazamiento de la ley de agua», que es lo que mueve. En Home Assistant, la caja «Consigna agua» conserva su nombre y su entidad.
- **VMC con las piezas comunes del panel.** Primera pantalla del trabajo de dejar los cuatro módulos con el mismo aspecto.
  - Las tarjetas de «Estado actual», «Temperaturas» y «Comunicaciones» son como las de Fotovoltaica: franja de color arriba, dibujo y cifra grande. Los dibujos sustituyen a las letras («CO₂», «HR», «V»…).
  - Las ayudas «i» se abren al tocarlas, también en el móvil.
  - Si una orden falla, el motivo sale en un aviso flotante rojo abajo, en lugar de una línea ámbar al pie de la caja.
  - «Poner a cero» el contador de filtro pide confirmación en una ventana del panel, con «Cancelar» y «Poner a cero».
  - «Corrección del CO₂» se abre con el botón «Mostrar» y se cierra con «Ocultar». El botón «Guardar puntos» pasa a llamarse «Guardar».
- **Fotovoltaica con las piezas comunes del panel.**
  - «Quitar inversor» es un botón rojo y pide confirmación en una ventana del panel.
  - Si se pierde la conexión con el inversor, sale una franja roja arriba, como en Aerotermia y VMC.
  - Los errores salen en el aviso flotante rojo. Antes salían en ámbar, igual que los avisos.
  - El estado de cada franja horaria es una etiqueta «ON» / «OFF».
  - Los botones dicen «Guardar» y «Descartar».
- **Aerotermia:** los errores salen en el aviso flotante rojo, no en una franja al final de la página. El chip dice «Sin conexión» en lugar de «Desconectada».
- **Mismos botones, interruptores y campos en todo el panel.** Clima, Watchdog, Aerotermia e Inicio usan ya el botón principal (degradado con letra blanca), el secundario gris y el rojo de peligro; el interruptor mediano; los días de la semana cuadrados; los «− / +» dentro de una caja y el mismo selector de vistas.
- **Las preguntas de confirmación salen en una ventana del panel**, no en la del navegador: quitar una zona del Mapeador, guardar con zonas deshabilitadas, volver del YAML sin guardar, activar o desactivar el Watchdog y reiniciar una antena.
- Todos los errores del aviso flotante salen en rojo; el ámbar queda para los avisos.
- En el Mapeador, «Cancelar» pasa a llamarse «Descartar». En los Ajustes del Watchdog, «Guardar ajustes» pasa a «Guardar».
- Los desplegables «N entradas» de los Registros de Aerotermia, VMC y Fotovoltaica tienen el aspecto de los demás campos.

### Eliminado
- **Aerotermia: pestaña «Puesta en marcha».** Quedan Panel, Registro y Avanzado. Sus parámetros están en Avanzado → «Ajustes de la máquina». Con ella se van la barra «Aplicar» y los filtros «Solo lo esencial» y «Sin lo raro».
- **Aerotermia: mando «Modo» del Panel.** Calefacción o refrigeración lo decide la máquina según lo que se le pida. Se sigue viendo como lectura.
- **Aerotermia: mando «Consigna de impulsión» del Panel.** La calcula la máquina con la ley de agua. El Panel enseña la consigna calculada.
- **Aerotermia: selector «Modo» en Home Assistant.** Deja de publicarse y su entidad se retira sola al actualizar. Queda el sensor «Modo», de lectura. Tampoco está ya en Avanzado → Mandos en Home Assistant. El resto de entidades no cambia.

## 0.17.0 — 2026-11-27

### Añadido
- **Pantalla de Inicio.** Al abrir Llars Control se ve una tarjeta por módulo (Clima, Aerotermia, VMC y Fotovoltaica), con el dibujo del equipo, tres datos y su estado. Al pulsar una tarjeta se entra en el módulo. Con varias aerotermias hay una sola tarjeta, con flechas para pasar de una máquina a otra. Debajo, el bloque «General»: solo lectura, reiniciar el complemento y la versión.
- **La instalación se monta desde el panel: «Editar instalación».** En Inicio se añaden y se quitan módulos y se da de alta cada equipo con su conexión: las máquinas de aerotermia (nombre, conexión y si tiene ACS), la VMC (nombre, conexión y dirección Modbus) y el inversor de la fotovoltaica. También se activa el Watchdog y «Solo lectura». Si un dato no vale, se dice junto al campo. Al guardar aparece el aviso «Cambios sin aplicar» con el botón «Reiniciar»; el complemento se reinicia solo y el panel vuelve a Inicio. En una casa nueva, Inicio abre directamente en «Editar instalación».
- **Ajustes dentro de los módulos.** En **Aerotermia → Avanzado**: qué mandos aparecen en Home Assistant (encender y apagar, modo, consigna de agua, modo silencioso), la consigna mínima y máxima, y cada cuántos segundos se lee la máquina. La VMC estrena la sección **Avanzado**, con cada cuántos segundos se lee. Se guardan al cambiarlos y se aplican al reiniciar el complemento.
- **Copia automática con respaldo.** La instalación se guarda en un fichero nuevo, `instalacion.yaml`, en la carpeta de configuración del complemento (junto a `termostatos.yaml`); entra en las copias de seguridad de Home Assistant. Cada vez que se guarda, el anterior queda como `instalacion.yaml.anterior`.
- **Icono y logotipo del complemento.** La tienda de complementos y la ficha de Llars Control en Home Assistant muestran la casa con la hoja de Llar Sostenible. En la barra lateral de Home Assistant, el icono pasa de la bomba de calor a una hoja dentro de un círculo.
- **Quitar una máquina de aerotermia pide confirmación.** La papelera de cada máquina pregunta «¿Quitar …?» antes de quitarla, igual que al quitar un módulo.

### Cambiado
- **Navegación sin fila de módulos.** Ya no hay pestañas de módulo arriba. Dentro de un módulo, «‹ Inicio» vuelve a la pantalla de Inicio y el botón con el nombre del módulo despliega los demás. Con varias aerotermias, ese desplegable lista cada máquina y sustituye al selector de máquina.
- **La pestaña «Configuración» del complemento queda vacía.** Todo lo que había en ella está ahora en el panel: los módulos, las máquinas, la VMC y «Solo lectura» (antes «Escritura habilitada») en Inicio → Editar instalación; los mandos de la aerotermia y los segundos de lectura, en la sección Avanzado de cada módulo.
- **El complemento arranca aunque un módulo esté mal configurado.** Antes un dato mal puesto impedía arrancar y solo se veía en el registro de Home Assistant. Ahora ese módulo no arranca, su tarjeta dice por qué y ofrece «Editar», y los demás funcionan con normalidad.
- **Fotovoltaica: el inversor se da de alta en Inicio**, como los demás equipos. La pantalla de Fotovoltaica sin inversor ya no ofrece su asistente de cuatro pasos: lleva a «Editar instalación».
- El logotipo de Llar Sostenible sale junto a «Llars Control» en la barra.

### Al actualizar una casa ya instalada
- No hay que hacer nada. La primera vez que arranca esta versión, el complemento copia solo lo que había en la pestaña «Configuración» al fichero `instalacion.yaml` y la casa sigue funcionando con los mismos módulos.
- Antes de copiar, guarda lo que había en `respaldo/opciones-home-assistant-<fecha>.json`, dentro de la carpeta de configuración del complemento (la de `termostatos.yaml`). El complemento no borra ese fichero nunca; sirve para rehacer la configuración a mano si algo saliera mal.
- Si el complemento no consigue recuperar la configuración anterior, no da la casa por nueva: arranca sin módulos, Inicio lo avisa y no deja editar. Reiniciar el complemento para que lo reintente.
- Tras actualizar, abrir Inicio y comprobar que están las mismas tarjetas que antes.

## 0.16.0 — 2026-11-26

### Añadido
- **Módulo Fotovoltaica (beta).** Lee y ajusta un inversor híbrido GoodWe GW12K-ES-C10 por Modbus TCP. Nueva opción `modulo_fotovoltaica`; el inversor se da de alta desde el panel (búsqueda en la red, modelo y nombre), sin escribirlo en la configuración del add-on y sin reiniciar. Pestaña «Fotovoltaica» con tres secciones: **Panel** (esquema con paneles, batería, red y casa alrededor del inversor, lecturas por tema, ajustes, modo y franjas horarias), **Registro** y **Avanzado** (datos del inversor y todos sus registros). Cada cambio se comprueba contra el rango y el techo del equipo, se relee para confirmarlo y, si no queda, se intenta volver al valor anterior.
- El módulo está **en beta** y lo dice en el menú («Fotovoltaica · beta»). No crea entidades en Home Assistant ni publica en MQTT, y admite un solo inversor de este modelo. Todos los ajustes, el modo y las franjas se pueden cambiar, pero las escrituras aún no se han probado una a una en el equipo real: no activar el módulo en una instalación sin hablarlo antes. Queda por decidir qué podrá ver y tocar el cliente desde Home Assistant.

## 0.15.0 — 2026-11-19

### Añadido
- **Clima: el dimmer de velocidad en Resumen y Actuadores.** En el Resumen, junto a la válvula, el icono de la velocidad (1, 2 o 3 rayas; la aguja si el % no es un nivel) con el % al lado. En Actuadores, la fila «Dimmer» con su estado real («Media · 66 %») y un desplegable Auto · Apagado · Baja · Media · Alta · Manual; en Manual se escribe el % (0-100) y se aplica con Intro o al salir de la casilla. El mismo desplegable sale en la lista de dispositivos del Mapeador, con el % en lugar de ON/OFF. Forzarlo no toca la válvula, que es otro actuador. Maqueta: `docs/mockup/dimmer-panel.html`.
- `api/clima/forzar` acepta dimmers (`light.`) con `brillo_pct` (0-100; ON sin % = 100 %); el forzado guarda el % y la reafirmación tras un corte lo vuelve a mandar. `api/clima/overrides` devuelve `brillos` y `api/clima/entidades` el `brillo` de cada `light.`.

### Corregido
- El chip «N forzados · liberar todos» había perdido su estilo con el mapeador v2 y salía como un botón gris; vuelve a ser ámbar.
- La lista de dispositivos (Mapeador y Actuadores por dispositivo) ya no enseña los `switch.` con «backlight» en el nombre (luz de fondo del relé Zigbee, no es un relé físico) ni, en un dimmer, sus `switch.` de ajustes («Do not disturb»…): de un dispositivo con `light.` solo salen sus `light.`.

## 0.14.0 — 2026-11-17

### Añadido
- **Clima: velocidad del fancoil por un dimmer 0-10 V.** Nueva opción `velocidad_fancoil.dimmer` (`entidad: light.…`, `niveles: {low, medium, high}` en %, por defecto 33/66/100) como alternativa a los tres relés de velocidad. Sin demanda, o con la climatización por aire apagada, el dimmer se apaga (0 V); con demanda va al % de la velocidad del termostato (o de `auto`). Mismas protecciones que los relés (caídos, rate limit, reafirmación tras un corte, registro). El impulso de fancoil no actúa sobre dimmers. En el Mapeador: «Salida de las velocidades → Un dimmer 0-10 V», con los tres % y un puerto Dimmer que solo acepta luces. Caso de origen: Federico Llinars.
- **Clima: fancoil multizona.** Nueva opción de zona `fancoil_multizona: true` para un fancoil con varias zonas y una sola válvula: la válvula se abre si cualquiera de sus zonas pide aire. Solo se agrupa si todas las zonas que comparten la válvula lo tienen marcado; en el Mapeador es una casilla por zona, y una válvula compartida con alguna zona sin marcar sigue siendo conflicto.
- El panel de dispositivos del Mapeador lista también las `light.` (para los dimmers).

### Corregido
- **Clima: una válvula de fancoil en varias zonas se cerraba (o abría y cerraba sin parar) aunque una de ellas pidiera aire.** Las órdenes de apagar de las zonas sin demanda iban detrás de la de encender. Con `fancoil_multizona` en todas esas zonas ya no pasa. Sin la marca se mantiene el comportamiento anterior y la validación avisa (aviso, no error, para no dejar sin arrancar un motor con un YAML escrito a mano).

## 0.13.3 — 2026-10-30

### Cambiado
- **Clima: cambiar de frío a calor (o viceversa) ya no toca los termostatos.** Antes, al cambiar Calentar, Enfriar o la climatización por aire o por suelo, el motor ponía todos los termostatos en calor o frío, o los apagaba, y encendía los que el cliente tenía apagados. Ahora cada termostato se queda como está. **Ojo al actualizar:** un termostato que sigue en calor con el sistema en frío (o al revés) no genera demanda hasta que se cambia a mano.

## 0.13.2 — 2026-10-27

### Corregido
- **Clima: tras un corte de luz los relés podían quedarse apagados mientras Home Assistant los daba por encendidos** (issue #4, Pirineos 27/10). El motor solo mandaba una orden si Home Assistant decía un estado distinto del deseado, así que un relé que arrancaba apagado tras el corte no se corregía nunca. Ahora el motor vuelve a mandar a cada relé su estado deseado aunque Home Assistant diga que ya lo tiene: 2 minutos después de arrancar, cada 10 minutos (ajustable en Mapeador → G → Avanzado → «Reafirmar relés cada», `proteccion.reafirmar_min`; 0 = solo al arrancar) y, al momento, cuando un relé vuelve de «no disponible». A los relés forzados desde el panel se les reenvía su estado forzado; los caídos y los que están en mitad de un impulso de fancoil se saltan; los modos de los termostatos no se tocan. Cada pasada deja una sola línea en el Registro («reafirmados N relés»).

## 0.13.1 — 2026-10-19

### Corregido
- **Aerotermia con varias máquinas: los controles del Panel eran siempre de la misma máquina.** La sección Control (y Puesta en marcha) se cargaba una sola vez al abrir la página y no se recargaba al cambiar de máquina, así que se veían y se movían los valores de otra; además, los cambios sin aplicar seguían marcados al pasar a otra máquina y «Aplicar» los escribía en la que estuviera elegida. Ahora los controles se recargan al cambiar de máquina, al abrir la página salen los de la máquina guardada y, si hay cambios sin aplicar, se pide confirmación y se descartan antes de cambiar.

## 0.13.0 — 2026-10-16

### Añadido
- **Corrección del CO₂ de la VMC por dos puntos.** En el panel técnico (Mandos técnicos → Corrección del CO₂, bloque plegable) se introducen dos parejas *lectura de la VMC → medidor de referencia* y el add-on corrige el CO₂ con la recta entre ellas, sin bajar nunca de 400 ppm. Con la corrección activa, el control de velocidad, el esquema y la nueva entidad «CO₂ retorno corregido» usan el valor corregido. Se rechazan calibraciones incoherentes y viene desactivada, con puntos neutros. Cada cambio queda en el registro como orden de técnico.

### Cambiado
- La entidad «CO₂ retorno» pasa a diagnóstico y sigue publicando lo que mide el sensor, sin corregir; conserva su `entity_id` y su histórico.
- En el esquema de la VMC, la caja «Retorno» muestra los ppm en grande y la temperatura y la humedad en la línea pequeña.

## 0.12.0 — 2026-10-16

### Cambiado
- **Clima: cuatro pestañas.** El módulo Clima pasa a tener Panel · Mapeador · Registro · Watchdog. El mapeador («Configuración de zonas») y el Registro de acciones salen del Panel a pestañas propias; desaparece el conmutador Estado/Registro.
- Al salir del Mapeador con cambios sin guardar (a otra pestaña, a otro módulo o cerrando la página) sale un aviso para volver o descartar. La pestaña lleva un punto ámbar mientras haya cambios.
- **Clima · Panel:** el Estado del motor pasa a tener tres vistas. **Resumen:** una tabla con una fila por zona (temperatura, consigna, modo, demanda y el estado de cada relé). **Actuadores:** los relés en tarjetas, agrupados por zona, por rol o por dispositivo, con el deslizador OFF · AUTO · ON para forzarlos y «liberar todos». **Termostatos:** consigna, modo y velocidad del ventilador de cada zona. Desaparecen las tarjetas de zona, el bloque de aerotermia y bombas y el mini-registro.
- El relé de baño se pinta con un váter en gris claro (antes una bañera rosa).
- **Relés por modo clima** (`relays.por_modo`): en Actuadores salen en su propia tarjeta, después de aerotermia y bombas, con el deslizador para forzarlos como cualquier otro relé.
- **Mapeador de Clima v2.** El tablero de cables se sustituye por dos paneles: a la izquierda la zona (con un selector de zona con buscador, «+ nueva zona» al final de la lista y la papelera) y a la derecha los dispositivos de Home Assistant, con los conectados a la zona primero y el resto plegado tras «mostrar otros». Se conecta tocando un puerto y después un canal. Siempre editable: Guardar y Cancelar aparecen solo con cambios. El control de aerotermia y bombas, con el Avanzado, está en la opción «G» del selector. Cada canal lleva el deslizador OFF · AUTO · ON y «recargar» vuelve a leer los dispositivos de HA.
- Fuera del mapeador: el zoom y la pantalla completa, el modo lectura con «Editar», el modal «+ Actuador» y el dial del termostato (los termostatos se manejan en la vista Termostatos del Panel).

### Añadido
- Los termostatos que lo admiten se pueden poner en «Solo ventilador» (termostato de pared) o «Automático» (Aqara) desde el panel, y el ventilador en velocidad automática si el termostato la anuncia. El motor sigue tratando esos dos modos como sin demanda.
- `tools/panel_clima_demo.py`: servidor de demostración del panel de Clima sin Home Assistant, para desarrollo.
- **Zonas deshabilitadas.** Se puede guardar con conflictos (falta el termostato, el suelo, la válvula, la humedad con suelo frío, alguna velocidad, el selector de velocidades o el sensor de válvula elegidos, o un relé compartido con otra zona que no es baño, con la aerotermia, con una bomba o con los relés por modo). Esas zonas se guardan con `habilitada: false` y un comentario con lo que les falta; el motor no las evalúa ni toca sus relés hasta que se corrigen y se vuelve a guardar. La validación las lista. **Ojo al actualizar:** una zona que hoy funciona pero tiene suelo · frío sin sensor de humedad cuenta como conflicto, así que el primer guardado desde el Visual la deshabilita (sale el aviso con la lista antes de guardar). Revisar esas zonas antes de guardar.
- **Relés por modo clima en el mapeador.** La G se ordena en tres grupos: Aerotermia, Bombas y Relés por modo clima, con dos puertos opcionales (Calentar y Enfriar) para el bloque `relays.por_modo`. Un mismo relé puede ir a los dos. Si el bloque del YAML está mal escrito, los puertos salen bloqueados y el bloque se conserva tal cual.
- `tools/clima_ui_demo.py`: el panel real con un Home Assistant simulado para mirar la UI de Clima sin banco.

### Arreglado
- El Watchdog ya no falla al leer una zona sin termostato.
- La validación ya no da «dos dueños» entre un relé de `relays.por_modo` y una zona deshabilitada.

## 0.11.0 — 2026-10-14

### Añadido
- **Relés por modo en el motor de clima** (`global.relays.por_modo` en `termostatos.yaml`, opcional). Los relés de la lista `calentar` (o `enfriar`) están en ON si ese selector está en `on`, y en OFF en cualquier otro caso. No dependen de la demanda ni de las climatizaciones por aire o suelo, y si el selector está caído no se tocan; con los dos selectores en `on`, manda Calentar. Pensado para válvulas de cambio de temporada (primer caso: Blasco). La validación rechaza bloques mal formados y relés que ya mande el motor por otra vía, incluidos los miembros de sus helpers de grupo. El mapeador aún no lo muestra, pero lo conserva al guardar. Detalles en DOCS.md.

## 0.10.1 — 2026-09-29

### Cambiado
- **Freecooling automático en la VMC.** El interruptor «Bypass (freecooling)» pasa a llamarse «Freecooling» y ya no fuerza la válvula: es un modo. Con el modo activo el add-on abre el bypass cuando el aire fresco está «delta» °C por debajo del retorno (5 °C por defecto) y lo cierra cuando el aire fresco sube más de «histéresis» °C por encima de ese límite (1 °C por defecto); con el modo apagado el bypass se mantiene cerrado. Delta e histéresis son mandos técnicos del panel. La válvula real se ve en el nuevo sensor binario «Bypass abierto». El `entity_id` del interruptor se conserva.
- El registro anota cada apertura o cierre automático del bypass con las temperaturas y el umbral aplicado.

## 0.10.0 — 2026-09-29

### Añadido
- Módulo **VMC** (`modulo_vmc`): controla una VMC de doble flujo ALDES InspirAIR Side 250 por Modbus RTU (conversor USR-DR134/DR164 o serie 8N1). El add-on fuerza siempre el modo Manual de la máquina y decide él la velocidad por CO₂ con dos umbrales del cliente y una histéresis técnica; el estado deseado (encendida, bypass, umbrales, histéresis, velocidad) se guarda y la máquina se corrige en cada ciclo si alguien la cambia desde la pantalla.
- Entidades en Home Assistant bajo el dispositivo «VMC»: CO₂, humedad y cuatro temperaturas de aire, velocidad, modo de decisión, días de filtro, fallos, conexión; mandos del cliente: encendida, bypass (freecooling) y los dos umbrales de CO₂; y un **esquema animado** de la máquina como entidad de imagen (SVG por MQTT) para la tarjeta del dashboard.
- Panel técnico: módulo «VMC» con esquema en vivo, control del cliente, mandos técnicos (velocidad por CO₂ o fija, histéresis, puesta a cero del filtro), estado, temperaturas, comunicaciones y registro de eventos propio.
- `sim/vmc_sim.py`: simulador de la VMC para el banco.

### Cambiado
- `RegistroMaquina` admite un juego de tipos propio; el transporte serie admite la paridad como parámetro.

## 0.9.2 — 2026-09-28

### Arreglado
- El selector de máquina no se desplegaba: la lista colgaba de la barra de secciones, que recorta lo que se sale de ella (`overflow-x: auto`), así que se abría pero quedaba oculta. Ahora la lista cuelga del navbar y se coloca bajo el botón.

## 0.9.1 — 2026-09-28

### Cambiado
- Selector de máquina nuevo, a la izquierda de las secciones (Panel, Puesta en marcha, Registro, Avanzado): un botón con el nombre de la máquina y un punto de estado (verde conectada, gris sin conexión, rojo con protección o avería) que abre una lista propia con solo los nombres. Sustituye al desplegable del navegador, que salía con fondo blanco y sin las opciones visibles. Sigue oculto con una sola máquina.
- Las opciones del add-on ya no piden `alias`, `conexion` ni `acs_instalado` sueltos: con varias máquinas basta la lista `maquinas`. Una instalación que aún los tenga guardados sigue funcionando (el Supervisor los aparta con un aviso y el add-on los lee si están); con el módulo de aerotermia activo y sin lista, el add-on no arranca y lo dice.

## 0.9.0 — 2026-09-28

### Añadido
- Varias aerotermias en un mismo add-on: lista `maquinas` en las opciones (alias, conexión y si tiene ACS por máquina). Cada una tiene su cliente NASA, su registro, su dispositivo en Home Assistant y su panel; selector de máquina en la barra superior (oculto con una sola). En el selector, un punto marca la máquina con protección o avería activa o desconectada.
- Rutas `/api/m/<id>/...` por máquina; `/api/estado` lista las máquinas con su estado.

### Cambiado
- Las instalaciones con una sola máquina no cambian nada: sin lista, se construye con los campos `alias`/`conexion`/`acs_instalado` de siempre, y la primera máquina de la lista conserva los identificadores de hoy en HA, MQTT, API y datos.
- Al quitar una máquina de la lista, su discovery retenido se borra del broker en el siguiente arranque.

## 0.8.0 — 2026-09-25

### Añadido
- Pestaña **Registro** por máquina: protecciones de la exterior (0x8235), averías en pantalla (0x0202), escrituras con su resultado, vida del bus (conexión, reconexión, caída), acciones del panel (lotes, motor de clima) e instalación (arranque con versión y cambios de opciones). Filtros por tipo, búsqueda de texto y número de entradas; misma ergonomía que el registro del watchdog.
- Entidad «Avería en pantalla» (0x0202) en Home Assistant, junto a «Protección de la exterior» (antes «Código de error», mismo identificador). Hoy la máquina de Camp 64 puede estar en protección 407 sin que la pantalla del cliente muestre nada: ahora se ven las dos cosas.
- `GET /api/registro?tipo=&q=&n=` y `activos` (protección y avería en curso) en `/api/estado`.

### Cambiado
- La auditoría antigua se importa al registro en el primer arranque (`audit.jsonl.migrado` queda como copia). El historial de errores antiguo no se importa: estaba lleno de «Error 65535» falsos.
- Datos por máquina en `/data/maquinas/<id>/`, con `<id>` derivado del alias (preparación de la 0.9.0, varias máquinas). Cambiar el alias en las opciones crea una carpeta nueva: el registro anterior queda en la carpeta del alias antiguo.

### Retirado
- Pestaña «Auditoría», `GET /api/auditoria` y `GET /api/errores`.

## 0.7.3 — 2026-09-25

### Cambiado
- Cada lectura activa va a la unidad dueña del registro: los de la exterior (0x8xxx, identificación 0x06xx) se piden a la exterior en 0x10 y el resto a la placa hidráulica. Antes todo iba a la hidráulica, que rellena con 0xFF lo que no es suyo (origen de los «Error 65535» y la «presión -0,01 bar» de Camp 64).
- El sondeo rutinario de la hidráulica cubre los diez registros que enseña el panel (consigna de ACS, impulsión, retorno, caudal, potencia y energía térmica, además de sonda de ACS, válvula, bomba y velocidad): tarjetas frescas cada 10 s sin pulsar nada.
- Los parámetros de límites de usuario y los de la ley de agua (FSV 2041 y curva de calefacción) se leen al conectar y se reintentan solos cada minuto hasta completarse; el gráfico de la ley de agua se repinta solo cuando llegan y ya no pide «Forzar lectura».

### Retirado
- El botón «Forzar lectura» del panel y `POST /api/forzar-lectura`. «Leer todo de la máquina» pasa a llamarse «Releer parámetros».

### Arreglado
- Una línea corrupta en la auditoría (reinicio a mitad de escritura) ya no tumba `/api/auditoria` con 500: se salta con aviso en el log.

## 0.7.2 — 2026-09-25

### Arreglado
- El relleno «sin dato» de NASA (todos los bytes a 0xFF) ya no se decodifica ni se publica. La máquina lo devuelve para un registro que conoce pero no mide (la aerotermia de Camp 64 contesta 0xFFFF a la presión de agua 0x82FE porque no monta sensor) y la unidad interior lo devuelve para cualquier registro de la exterior que se le pida (cada «Forzar lectura» del panel dejaba una ráfaga de «estado 255», «error 65535», «exterior -0.1 °C» y cerraba y reabría el error real en el historial). En HA esos sensores quedan en «desconocido» en vez de mostrar «-0.01 bar». Los ENUM que definen 255 en su tabla (0x4002 «NULL mode», 0x8247 «No defrost»…) siguen aceptándolo como valor.

## 0.7.1 — 2026-09-15

### Arreglado
- La columna «Zona» del watchdog muestra el número real de cada zona (el campo `numero_zona` del YAML, la numeración propia de la instalación) en vez de inventarse una numeración por posición en el fichero.
- El botón «Reparar emparejamiento» permite relanzar la reparación con el técnico delante del aparato: re-abre una escalera que esperaba su reintento (sin aguardar los 30 min/2 h) o que ya se había rendido, con contador fresco. Solo sigue bloqueado mientras hay órdenes en vuelo.
- La espera de la re-entrevista sube de 120 a 180 s: medida en instalaciones reales, la ficha nueva tarda ~75-90 s en llegar y el presupuesto antiguo podía declarar un fallo falso con la entrevista aún en marcha.
- El motor de clima ya no re-afirma los modos hvac al arrancar: cada reinicio o actualización del add-on volvía a encender (en el modo de temporada) las zonas que un usuario había apagado. El cambio real de los selectores de temporada sigue propagándose a todas las zonas, como siempre.
- Un ciclo manual lanzado justo después de apagar una zona ya no puede re-encenderla: la acción refresca el modo real desde Home Assistant antes de decidir (y su restauración y cura se registran con origen manual, no como automáticas).

## 0.7.0 — 2026-09-15

### Añadido
- Límites de setpoint para **todos** los termostatos vigilados (no solo W100): el watchdog detecta cualquier consigna fuera de los límites configurados — venga de Home Assistant, de MQTT o de la rueda física del aparato — y la recorta al momento, respetando el paso real del dispositivo. La orden de corrección toca **solo** la temperatura, nunca el modo ni el encendido.
- Los límites se configuran por modo (calor y frío, cada uno con su mínimo y máximo) para toda la instalación. El límite efectivo es siempre el más estricto entre el global y el de fábrica del propio aparato.
- Autodetección del setpoint de cada modelo desde los `exposes` de Zigbee2MQTT (nombre de la propiedad, límites de fábrica y paso): sin listas de modelos cableadas a mano. Una zona cuyo termostato no expone setpoint simplemente no se vigila.
- Cupo silencioso de 3 correcciones por zona y hora (ventana deslizante): si alguien se pelea con el límite o el aparato no obedece, el watchdog deja de insistir hasta la hora siguiente, sin generar avisos de atención — la detección sí queda en el registro para diagnóstico.
- Columna «Setpoint» en la tabla de zonas (valor en gris con su motivo cuando la zona no se vigila: apagada, sin respuesta, sin expose…) con marca ✂ y detalle de los recortes recientes; grupo de Ajustes «Límites de setpoint» (interruptor y pares calor/frío); filtro y badge «setpoint» en el Registro.
- Campos nuevos en `/api/watchdog/estado` por zona (`setpoint`, `setpoint_ts`, `setpoint_limites`, `modo_actual`, `ultimo_recorte`), filtro `?tipo=setpoint` en `/registro` y bloque `setpoints` con sus rangos en `/ajustes`. Los recortes aplicados cuentan como intervención de zona; las detecciones sin orden física, no.
- Guardas de seguridad: nada se evalúa en zonas apagadas, pausadas o sin modo conocido; gracia de 60 s tras cualquier cambio de modo (evita recortar la consigna nueva contra los límites del modo viejo); anti-eco de 30 s tras cada recorte; en modo observación solo se anota, sin órdenes físicas.

### Arreglado
- Actualizar el add-on ya no puede descartar la configuración afinada de la instalación: un `watchdog.json` escrito por una versión anterior (sin los bloques nuevos) se migra rellenando solo lo que falta, en vez de darse por corrupto entero y caer a los valores por defecto.
- Los eventos de la sonda de modo W100 salen ahora con su badge «modo» propio en el Registro y el filtro «Modo» aparece en el selector de tipos (la API ya lo soportaba, pero el panel no lo ofrecía).

## 0.6.0 — 2026-09-14

### Añadido
- Sonda real del modo termostato W100: en vez de fiarse de un toggle a ciegas, el watchdog lee el atributo propietario del W100 (`0xFFF2`) y decide ON/OFF con el contenido real de la respuesta del dispositivo. La sonda **sustituye** al toggle nocturno: la ronda pasa a sondeo + ciclo simétrico (una zona en calor/frío cicla off→modo como hasta ahora; una zona que ya está en OFF recibe un re-envío de «OFF», nunca cambia su estado final) + corrección dirigida, que solo actúa sobre las zonas que la sonda confirma apagadas.
- Detección de «emparejamiento incompleto» en zonas W100 (dispositivo casado sin el binding que necesita para responder bien) y reparación automática: re-entrevista Z2M + reconfiguración + corrección, con una escalera de reintentos de 3 intentos en 24 h (inmediato, +30 min, +2 h); si los tres fallan, sube un aviso de atención y queda un reintento diario dentro de la ronda nocturna hasta que una reparación entre.
- Acciones manuales nuevas en Opciones de la tabla de zonas: «Sondear modo real» y «Reparar emparejamiento», por selección múltiple.
- Columna «Modo» en la tabla de zonas (ON, OFF, desconocido, o «— No es Aqara W100» en zonas sin ese termostato) e insignia «emparejamiento incompleto» junto al alias de las zonas afectadas.
- Grupo de Ajustes «W100»: gracia tras el arranque/reconexión de una antena antes de sondear, sonda automática al ver «Failed to configure» en el log de Zigbee2MQTT, reparación automática activable/desactivable y timeout de la sonda.
- Comprobación `sondas_modo` en `/api/watchdog/salud` (9ª del checklist de auto-diagnóstico): degrada si alguna zona W100 lleva más de una hora con `modo_real: off` sin una corrección o reparación en curso — el equivalente anti-fallo-silencioso de un OFF crónico que nadie está corrigiendo.
- Eventos nuevos en el registro del watchdog (`sonda_modo`, `modo_on`, `reparacion`, con los bytes crudos de cada sonda para diagnóstico) y filtro de tipo «modo» en la vista Registro del panel.

### Arreglado
- El tooltip ⓘ (ayuda de columna) ya no se recorta al quedar dentro de un contenedor con scroll horizontal de la tabla de zonas: pasa a un globo flotante posicionado fuera del recorte, igual para el de LQI, el de la nueva columna Modo y el de la insignia «emparejamiento incompleto».
- La ronda nocturna ya no puede quedarse colgada para siempre en una zona cuya corrección de modo no llega a salir (por ejemplo si se apaga el interruptor general del watchdog justo en ese momento): esa espera pasa a tener su propio tope, como el resto de pasos de la ronda. Antes, esa situación dejaba la ronda muerta noche tras noche hasta reiniciar el add-on.
- La reparación del emparejamiento espera ahora a que Zigbee2MQTT termine de configurar el aparato antes de mandarle el encendido. Antes, la configuración podía pisar ese encendido y la reparación se daba por fallida sobre un aparato que en realidad había quedado bien.
- La reparación tampoco se rinde ya porque Zigbee2MQTT publique su lista de dispositivos por un motivo ajeno (un aparato distinto que se da de alta, un renombrado…): sigue esperando su turno mientras le quede plazo.
- La reparación solo se da por buena si la sonda de verificación confirma el encendido **y** el emparejamiento deja de estar incompleto, y esa sonda ya actualiza la columna Modo y el registro (con sus bytes crudos). Antes, tras una reparación correcta la columna Modo seguía marcando «OFF» en rojo y el auto-diagnóstico degradaba en falso una hora después.
- El latido del watchdog ya no se para mientras el propio watchdog trabaja: una sonda o una reparación largas hacían que el auto-diagnóstico declarase el proceso muerto justo cuando estaba en plena remediación.
- El botón «Re-entrevistar y configurar» responde de inmediato en vez de dejar la petición abierta durante todo el proceso (que con varios aparatos seleccionados podía superar el tiempo máximo del proxy y acabar en un error engañoso).
- Las sondas lanzadas a mano quedan registradas como manuales (antes se anotaban como automáticas, así que el filtro por origen del Registro no las encontraba y contaban en el resumen de acciones automáticas de 24 h).
- Un dispositivo con estructura inesperada en la lista de Zigbee2MQTT ya no puede pasar por «sano» en silencio: el fallo queda contado y trazado en el registro.

## 0.5.3 — 2026-09-08

### Arreglado
- El watchdog ya casa las zonas cuando el nombre del dispositivo en Zigbee2MQTT lleva mayúsculas o espacios («Z1» → `climate.z1`): el casado usa la misma normalización de nombres que Home Assistant y conserva el nombre real del dispositivo para hablarle por MQTT. Antes, una instalación con nombres en mayúscula quedaba con 0 zonas vigiladas.

## 0.5.2 — 2026-09-08

### Añadido
- Eventos de demanda en el registro de clima: transición de demanda por zona (fancoil y suelo, etiqueta DEMANDA) y eventos ESTADO (cambio de modo global, termostato caído/recuperado). El primer refresco tras arrancar fija la línea base sin anotar nada.
- «Antibloqueo de fancoils» configurable desde el panel: sección nueva al final del Avanzado de la tarjeta «Aerotermia y bombas» (solo en modo edición), guardada con el mismo Guardar del tablero. El generador del Visual siempre emite el bloque `impulso_fancoil`. Además, endpoints `GET/POST /api/clima/impulso_fancoil` para diagnóstico por curl (edición quirúrgica del YAML que preserva comentarios).
- Registro de clima como subpestaña del Panel (Estado | Registro), con cabeceras de columna, columna Rol, y filtros de fecha y tipo de orden. El registro del watchdog pasa a tabla con cabeceras.
- Alias de la zona bajo «Zona X» en el Estado del motor y en las tarjetas del tablero.

### Arreglado
- El vigilante ya no puede fallar el reinicio de Z2M en silencio: un `addon_restart` rechazado por HA queda como evento «reinicio_z2m: error» y motivo de atención; un `addon_slug` sin pinta de slug (p. ej. el campo *repository* a secas) se rechaza al guardar; y el add-on pide el rol de Supervisor que necesita el desplegable de add-ons (antes 403 y desplegable vacío).
- Tablero recortado hasta tocar el zoom: las medidas ya no se aplican con la pestaña oculta y se recalculan al volver a ella.
- Guardar desde el mapeador Visual ya no borra en silencio el bloque `impulso_fancoil` del YAML: el generador lo transporta tal cual (regresión detectada en banco el mismo 08/09).
- La barra «Roles requeridos conectados» solo aparece en modo edición; fuera los chips «Modo global» y «frenos · última hora»; título «Últimos registros» sobre el mini-registro.

## 0.5.0 — 2026-09-07

### Añadido
- Módulo Watchdog (activable con `modulo_watchdog: true` en las opciones, independiente de `motor_clima`): vigila los termostatos Zigbee de la instalación y los repara solo cuando puede, con una escalera de intervención cada vez más intrusiva (sondeo silencioso → ciclo de modo → entrevista Z2M de diagnóstico) y una ronda preventiva nocturna que pasa por todas las zonas para curar tontos antes de que se noten. Porte al add-on del `watchdog_climate` de AppDaemon, con su lógica de detección/remediación validada en banco.
- Vigilante de las propias instancias de Zigbee2MQTT: detecta una antena caída y la reintenta reiniciar con una escalera exponencial (inmediato, 5, 10, 20... minutos hasta un techo de 4 h), marcándola como «rendida» si se agotan los intentos en 24 h y requiere intervención manual.
- Subpestaña **Watchdog** dentro de Clima (Estado · Registro · Ajustes), con cabecera común: switch general, botón de ronda manual, diagrama de la máquina de estados (Desactivado · Observación · Vigilando · Sondeando · Curando · Ronda, con el estado actual encendido y su progreso), y chips de atención (motivos vigentes) y de acciones de las últimas 24 h.
- Vista **Estado**: tarjetas de las antenas Zigbee detectadas (estado, escalera de reinicio, botón de reinicio manual) y tabla de zonas ordenada por gravedad, con salud, calidad de enlace Zigbee (LQI, coloreado), minutos de silencio, intervenciones de los últimos 7 días y última acción; selección múltiple con acciones en lote (sondear, ciclar modo, toggle del switch de modo del termostato, entrevistar en Z2M, pausar/reanudar vigilancia de mantenimiento, poner a cero el contador de intervenciones).
- Vista **Registro**: historial filtrable por fecha, zona o antena, tipo de evento (cura, observación, ronda, z2m, ajuste, error) y origen (reactiva, ronda, manual), con drill-down directo desde una fila o antena de la vista Estado.
- Vista **Ajustes**: umbral de silencio, timeouts de sondeo y de ciclo, guarda de antena, modo observación (detecta y anota sin ejecutar ninguna remediación — pensado para las primeras noches de una instalación nueva), configuración completa de la ronda preventiva (activación, hora, días, qué zonas cicla) y de las antenas Z2M (ping de salud, reinicio automático, qué add-on reiniciar por instancia, autodescubiertas del propio tráfico MQTT); guardado en caliente, sin reiniciar el add-on, con cada cambio anotado en el registro.
- API REST de depuración `/api/watchdog/*` (9 rutas): pensada para que Douglas y Claude diagnostiquen el watchdog por SSH con `curl` sin pasar por la UI — incluye un endpoint de auto-diagnóstico (`/salud`) con un checklist de 8 invariantes (latido, conexión MQTT viva, antenas vistas, zonas casadas, ronda reciente, registro escribible, errores internos, OFF pendientes de reponer) que delata cualquier fallo silencioso del módulo. Guía completa en [`docs/watchdog-api.md`](docs/watchdog-api.md).
- Contrato anti-fallo-silencioso: ninguna excepción del watchdog se traga en silencio — toda queda contada, trazada en memoria, anotada en el registro (badge «error») y volcada en el log del add-on.
- Alta de antenas desde la UI: el watchdog escucha el broker en modo solo lectura y ofrece en Ajustes las instancias de Zigbee2MQTT que ve pero todavía no vigila («detectada, sin configurar»); se adoptan eligiendo su add-on y pulsando «Guardar ajustes» (la vigilancia arranca en el siguiente reinicio del add-on). Antes, una instalación nueva no tenía forma de configurar su primera antena sin editar el JSON a mano.
- Editar `termostatos.yaml` (añadir o quitar zonas) se recoge en caliente, sin reiniciar el add-on: el watchdog recasa conservando las escaleras en curso.

### Arreglado (revisión final de rama)
- El switch general ya no podía dejar un termostato apagado: con el watchdog desactivado se paran la vigilancia, las rondas y toda cura nueva, pero una cura ya en marcha termina su camino de vuelta (encender de nuevo el termostato) en vez de quedarse a medias. Las acciones manuales que apagan algo (ciclar modo, ronda) se rechazan con un mensaje claro mientras el watchdog está apagado.
- Una antena Z2M mal configurada desde Ajustes ya no puede tumbar el add-on entero al reiniciarse: se valida al guardar (con mensaje claro) y el arranque tolera configuraciones antiguas o escritas a mano.
- La opción «— no reiniciar —» de una antena ya no la borraba de la vigilancia: se conserva vigilada (ping de salud, detección de caída), simplemente no se reinicia sola.
- El modo observación ya no podía confundir al arranque: sus anotaciones («esto es lo que habría hecho») ya no se emparejan como si fueran acciones reales, ni para reponer algo que nunca se apagó ni para dar por resuelto algo que sigue pendiente.
- «Toggle del modo termostato» (acción manual del W100) apaga y vuelve a encender, como promete su descripción, en vez de dar un único cambio de estado que podía dejarlo encendido; si el add-on muere entre medias, se repone al arrancar.
- «Poner a cero Interv. 7 d» sobrevive a un reinicio del add-on.
- Una antena reiniciada a mano ya no enciende el aviso de «atención» mientras revive con normalidad.
- Los mensajes de error del panel se muestran en limpio (antes salía el JSON crudo del backend), los minutos de silencio de la tabla de zonas se redondean, y un `POST /api/watchdog/activo` con un cuerpo mal escrito se rechaza en vez de apagar el watchdog en silencio.

## 0.4.3 — 2026-09-08

### Añadido
- Impulso de fancoil (`global.impulso_fancoil`, desactivado por defecto): hay fancoils que se pierden un flanco (no arrancan al subir la demanda, no paran al bajarla) o se quedan sordos a mitad de demanda sostenida, y solo despiertan con un cambio de velocidad. El motor ahora puede repetir el flanco de los relés de velocidad: un re-flanco `retardo_s` (30 s) después de cada transición de demanda y un impulso periódico cada `intervalo_min` (60 min) de demanda sostenida. La pata de ida manda el estado contrario durante `ancho_s` (3 s) y la vuelta la pone la reconciliación normal (`refresh_all`), con un segundo refresh de seguridad contra el rate limit. Solo actúa sobre los relés de velocidad (la válvula/alimentación queda fuera a propósito), respeta los forzados manuales, cancela el impulso pendiente si la demanda vuelve a cambiar y nunca lanza dos impulsos a la misma zona en menos de 2 minutos. Cada impulso queda anotado en el registro de acciones con la etiqueta IMPULSO.

  ```yaml
  global:
    impulso_fancoil:
      activado: true
      retardo_s: 30
      ancho_s: 3
      intervalo_min: 60   # 0 = sin impulso periódico
  ```

## 0.4.2 — 2026-09-02

### Añadido
- Panel de clima con mapeador en modo lectura: tarjetas termostato estilo Home Assistant con dial interactivo para ajustar consigna de forma táctil o con botones − / +, control de modo y velocidad de fancoil, y lectura de humedad.
- Nuevos endpoints: `GET /api/clima/termostatos` y `POST /api/clima/termostato` para auditabilidad de cambios enviados desde el dial.
- «Estado del motor» operativo: chips de salud (forzados activos, entidades sin conexión, frenos de la última hora), selectores globales conmutables desde el panel (calentar/enfriar/por suelo/por aire, auditados), zonas con sus relés en vivo, fila de Aerotermia y bombas, y mini-registro con salto al registro completo. Endpoints nuevos: `GET /api/clima/selectores`, `POST /api/clima/selector` y `GET /api/clima/registro?resumen=1`.
- Navegación en dos niveles: módulos (Clima primero) como pestañas primarias y las secciones del módulo activo subordinadas debajo; en pantallas estrechas la marca cede su sitio a las pestañas.
- El editor YAML abre en solo lectura: editar exige pulsar «Editar» (evita modificaciones accidentales); guardar, descartar o volver al tablero lo devuelven a solo lectura.
- Interfaz móvil mejorada: soporte para paneo y zoom con pinch (rango 40–130 %), pantalla completa con giro automático.
- Zonas plegables en lectura: presentación compacta de la información del mapeador.
- Registro de acciones en pestaña dedicada con selector de cantidad de entradas (25, 50, 100, 200).
- Termostatos y relés sin conexión visibles en el panel (con estado de bloqueo forzado cuando el relé está caído).
- Leyenda del mapeador eliminada en favor de una UI más clara.
- Nombres de rol en lectura («Suelo Z1», «Válvula Z1», «Baño Z2·Z3»…) en vez del entity_id, tanto en el mapeador como en el Estado del motor; el entity_id queda en el icono ⓘ (hover) y un click lo copia al portapapeles.
- Tarjetas de zona del Estado del motor en dos mitades: termostato (temperatura, consigna, modo, demanda) a la izquierda y actuadores en columna a la derecha, cada relé con el mismo icono y color de rol que el mapeador.

### Arreglado (validación en banco)
- Los deslizadores de forzado ya no se recortan por la derecha en móvil (las filas de canal encogen con elipsis en vez de desbordar la tarjeta).
- El scroll vertical de la página vuelve a funcionar con la rueda o el dedo sobre el tablero.
- El tablero abre ajustado al ancho de la pantalla (zoom inicial automático) en vez de recortado.
- Un arrastre de consigna cancelado por el navegador se descarta sin enviar órdenes tardías; consignas nulas o fuera de rango se pintan con seguridad.
- Los banners «Módulo aerotermia desactivado» y «Sin conexión con la máquina» ya no se colaban en el módulo Clima; el segundo solo se pinta con Aerotermia activo.
