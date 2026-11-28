# Herramientas de Ezchema

## `proyeccion.py` · cálculo de proyección para un cuarto

Calcula dónde colgar los proyectores, el tamaño de imagen, el brillo, la zona de sombra y el **lienzo de entrada en píxeles** para motion graphics. Escribe un proyecto de Ezchema (`.json`, formato `v: 4`) listo para **Abrir**: hoja de señal, planta con muros extruidos y proyectores colocados y apuntados (Previz), y hoja con el mapa de píxeles.

```
python3 proyeccion.py config.json salida
```

Configuraciones (`"configuracion"`):
- `esquina`: un proyector por muro, de frente; las imágenes se juntan en la esquina, sin blending.
- `muro`: `n` proyectores lado a lado sobre el muro A, con `blend` (fracción del ancho de una imagen, por ejemplo 0.15).

Campos de `config.json` (ver `ejemplos/cuarto-esquina-5x5-config.json` y `ejemplos/cuarto-esquina-5x5-isadora-config.json`):

| Campo | Qué es |
|---|---|
| `cuarto.ancho`, `cuarto.fondo`, `cuarto.alto` | Medidas en m. Muro A = arriba (ancho), muro B = izquierda (fondo) |
| `proyector.res` | `[1920, 1080]` |
| `proyector.trMin`, `trMax` | Throw ratio; se usa `trMin` (zoom más abierto) |
| `proyector.lm`, `modelo`, `aspect` | Lúmenes, nombre, `16:9` / `16:10` / `4:3` |
| `proyector.alturaLente` | Altura de la lente colgada e invertida (m) |
| `holguraTrasera` | Espacio entre la lente y el muro de atrás (m, 0.5 por defecto) |
| `imagenArriba` | Altura del borde superior de la imagen (m); calcula el lens shift |
| `n`, `blend` | Solo para `muro` |
| `proyecto` | `nombre`, `compania`, `venue`, `fecha`, `version`, `descripcion` |
| `fuente` | Texto, o `{key, t, label, modelo, salida, notas}`: por ejemplo `{"key":"pc","t":"tower","label":"Computadora con Isadora","modelo":"HP","salida":"DP"}` |
| `software` | Claves del catálogo, por ejemplo `["sw-isadora"]` |
| `conversor` | `{label, de, a}`: un convertidor por proyector, por ejemplo DP a HDMI |
| `montaje` | `{label}`: soportes de techo y cables de seguridad (uno por proyector) |
| `corriente` | `{label, notas, largo}`: multicontacto con un contacto por proyector y otro para la fuente |

La misma lógica vive en la skill `ezchema-proyeccion`.
