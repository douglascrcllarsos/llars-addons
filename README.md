# Add-ons de Llars Sostenible

Tienda de add-ons de Home Assistant de Llars Sostenible. Contiene tres
add-ons con distinta forma de distribución:

- **Llars Control**: solo metadatos en este repo; el código viaja dentro de
  una imagen privada en GHCR, así que instalarlo requiere acceso de lectura
  a esa imagen.
- **Llars Contadores**: código fuente incluido en este repo; el Supervisor
  lo construye localmente en la propia máquina al instalarlo, sin necesitar
  autenticación contra GHCR.
- **Llars Pluviales** (beta): igual que Contadores, código fuente incluido y
  build local. Arranca y para la bomba del depósito de pluviales según la
  presión y el nivel que lee un módulo Ebyte MA01 por un USR-DR134. Se
  configura desde su propio panel (barra lateral → Pluviales) y trae un
  simulador para probarlo sin hardware.

## Instalación

1. Si vas a instalar **Llars Control**, autentica antes la máquina contra
   GHCR (una vez):
   `ha docker registries add ghcr.io --username <usuario> --password <token read:packages>`
2. Ajustes → Complementos → Tienda → ⋮ → Repositorios → añadir
   `https://github.com/douglascrcllarsos/llars-addons`
3. Instalar el add-on deseado (**Llars Control**, **Llars Contadores** o **Llars Pluviales**)
   desde la tienda.

Las actualizaciones llegan por la tienda (`ha addons update`); las de
Llars Contadores y Llars Pluviales reconstruyen la imagen local con el
código actualizado.
