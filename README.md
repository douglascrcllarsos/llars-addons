# Add-ons de Llars Sostenible

Tienda de add-ons de Home Assistant de Llars Sostenible. Este repositorio lleva
solo la ficha de cada add-on; el código viaja dentro de imágenes privadas en
GHCR, así que instalarlos o actualizarlos requiere acceso de lectura a ellas.

- **Llars Control**: aerotermia, motor de clima y gestión de la instalación.
- **Llars Contadores**: contadores de agua por Modbus.
- **Llars Pluviales** (beta): bomba del depósito de pluviales.
- **Llars Puente NASA**: acceso al bus de la aerotermia desde la red de la casa.

## Instalación

1. Autentica la máquina contra GHCR (una vez):
   `ha docker registries add ghcr.io --username <usuario> --password <token read:packages>`
2. Ajustes → Complementos → Tienda → ⋮ → Repositorios → añadir
   `https://github.com/douglascrcllarsos/llars-addons`
3. Instalar el add-on deseado desde la tienda.

Las actualizaciones llegan por la tienda.
