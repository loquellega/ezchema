# Ezchema · Hoja de ruta

Versión publicada: **v0.47**: une la v0.46 de papel (encajar planta, escala que conserva medidas, doble carta en dos cartas, folio) con la v0.46 de la Previz con cámara en vivo, que salieron en conversaciones distintas.

Antes: **v0.45** (dirección pública corregida: hectorcruz.com.mx/app/ezchema/). v0.44: abrir y compartir proyectos con un enlace.

## v0.47 · Cámara en vivo en la Previz (hecho)

Primer paso del Previz vivo de la Constelación Auriga: ver en la maqueta lo que sale de cualquier media server sin compilar nada.

- [x] Fuente `src3: "vivo"` en proyectores en planta y pantallas: webcam o cámara virtual (NDI Webcam, SpoutCam, OBS) por `getUserMedia`.
- [x] Una cámara por proyector; el proyecto guarda su nombre en `cam3` y la reabre al entrar a la Previz.
- [x] Encuadre, «Editar esquinas» y sombras igual que con video.
- [ ] Probar con dos proyectores en la PC con 4090 y en la MacBook Pro M3 (NDI Webcam, SpoutCam, OBS).
- [ ] Siguiente: contrato de escena (entrada por proyector, piezas móviles, versión numerada) y Previz de escritorio con NDI nativo.

## v0.46 · Papel, primera parte (hecho)

- [x] Encajar planta en la hoja con escala estándar automática (1:50 a 1:300).
- [x] Cambiar la escala conserva las medidas reales.
- [x] Doble carta impresa en dos cartas con marcas de unión.
- [x] Folio (código del proyecto) en el pie de cada hoja.
- [ ] Hoja de partitura (tres carriles, hitos, curva, cues): ver Whiteboard «Partitura escénica».
- [ ] QR en cada hoja: llega con Estudio, porque apunta al proyecto en el servidor.

## Estudio (ezchema.hectorcruz.com.mx) · siguiente

- [x] Subdominio creado; el hosting trae SQLite.
- [ ] Inicio de sesión, lista de proyectos, abrir y guardar en el servidor, versiones.
- [ ] Respaldo diario y botón «Respaldo completo» (zip).
- [ ] Copia externa a la carpeta de Google Drive (Apps Script que baja el respaldo con un token; sin credenciales de Google en el servidor).
- [ ] Bitácora y catálogo.

## v0.44 · Enlaces (hecho)

- [x] `#p=` con el proyecto comprimido en el enlace y `?src=URL` para abrir un .json publicado.
- [x] Botón «Enlace» que copia el enlace del proyecto.
- [x] Skill pública en `loquellega/ezchema-skill` que entrega archivo y enlace.

Cada entrega lleva un número nuevo; nunca se reutiliza uno.

## v0.42 · Legibilidad y nodos compactos (hecho)

- [x] **Texto de hojas en tema oscuro.** Las hojas siempre son blancas: notas, rótulos de planta y textos de hoja deben usar tinta oscura fija, no el color del tema.
- [x] **Tres tamaños de nodo** (por nodo, por selección o para todo el diagrama):
  - *Completo*: como hoy.
  - *Compacto*: nombre + puertos de entrada y salida, sin datos secundarios.
  - *Mínimo*: solo nombre; los puertos quedan como puntos en el borde y los cables siguen conectados.
  - Se expande y contrae desde el inspector, el menú contextual o la tecla C; el estado se guarda en el proyecto (`fold`).
- [x] **Escala de nodos por selección.** Seleccionar varios y reducir su escala (50–100 %) sin tocar la planta; campo `ns` por nodo.
- [x] **Encajar en hoja.** Botón que compacta o escala lo seleccionado para que entre en el marco carta vertical.

## v0.43 · Cálculo de proyección completo (hecho)

- [x] **Resolución del proyector** en el proyector en planta (`beamer`): `resX`, `resY`. Pendiente: llevarla también a la tarjeta `proj-*`.
- [x] **Apuntar a una superficie**: `aim` con el id de un muro o volumen; Ezchema calcula `ang` y `dist` y lo mantiene perpendicular; botones para alinear la imagen al inicio, centro o final del muro.
- [x] **Blending entre proyectores**: `cvg` (lienzo), `cvo` (orden) y `blend` (px de traslape con el anterior). Por ahora en fila horizontal.
- [x] **Lienzo de entrada**: elemento que suma los proyectores del grupo y da el tamaño total en px, la proporción, las zonas de blend y la densidad (px/m) por superficie.
- [x] **Mapa de píxeles**: hoja de PDF y PNG plantilla para el equipo de motion graphics, con cortes (esquinas, juntas) y zonas de blend marcadas.
- [x] **Aviso de interferencias**: cuando un haz choca con un volumen o con otro proyector.

## v0.46 · Plantillas de espacio

- [ ] Lienzos en dos filas o mosaico (hoy solo en fila horizontal) y blending vertical.
- [ ] Resolución también en la tarjeta `proj-*` del diagrama, sincronizada con el proyector en planta.

- [ ] **Generador de cuarto**: largo × ancho × alto → piso y cuatro muros extruidos, listos para Previz.
- [ ] Plantillas de escenario (caja negra, italiano, cámara negra) con medidas editables.

## Skill `ezchema-proyeccion` (primera versión hecha)

- [x] Recibe el espacio (medidas, superficies objetivo) y el equipo (throw ratio, resolución, lúmenes).
- [x] Calcula opciones de colocación con un script (no a ojo): distancia, tamaño de imagen, brillo aproximado (lux), densidad, blend y lienzo total en px.
- [x] Entrega un informe breve + un `.json` de Ezchema con muros extruidos y proyectores ya colocados y apuntados.
- [x] Script en `herramientas/proyeccion.py` (configuraciones esquina y muro con blending).
- [ ] Más configuraciones: tres muros, piso, proyección cenital, rear.
- [ ] Se puede llamar desde `ezchema-borrador` y desde otros proyectos (aurigaQ, media server, metáforas visuales).

## Pendientes fuera del código

- [ ] Crear la etiqueta y release `v0.41` en GitHub.
- [ ] Activar GitHub Pages (Settings → Pages → `main`, raíz).
