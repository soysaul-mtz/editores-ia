# Editor de {{MARCA}} · el estilo de esta marca

**Estado:** SIN APROBAR

Este archivo ES el editor de la marca: lo que aquí dice se aplica igual en todas sus piezas. Se llena una sola vez, con una muestra que la persona ve y aprueba (`CREAR-EDITOR-DE-MARCA.md`). Después solo cambia si ella lo pide, y el cambio se anota con fecha en `CORRECCIONES.md`.

## 1. La marca en una mirada

| Dato | Respuesta |
|---|---|
| Cuenta | [@CUENTA] |
| A quién le habla | [RESPUESTA] |
| De qué habla | [RESPUESTA] |
| Cómo habla | [TONO] |
| A dónde manda a la gente (una sola llamada a la acción) | [RESPUESTA] |
| Lo que nunca va | [LISTA] |
| Datos reales que sí se pueden decir | [LISTA. Si no hay: NINGUNO] |

## 2. Qué motor hace cada pieza

| Tipo de pieza | Motor | Cuándo |
|---|---|---|
| Video a cámara del diario | `cinematic-cut/` | [SÍ / NO APLICA] |
| Video a cámara importante, con animaciones | `cinematic-3d/` | [SÍ / NO APLICA] |
| Testimonio o entrevista | `testimoniales/` | [SÍ / NO APLICA] |
| Video sin cámara | `videos-animados/` | [SÍ / NO APLICA] |
| Carrusel | `carruseles/` | [SÍ / NO APLICA] |

Si un video no dice de qué tipo es: [MOTOR POR DEFECTO].

## 3. Cómo se ve (aprobado con la muestra)

| Dato | Respuesta |
|---|---|
| Aspecto en Cinematic 3D (`cinematic-3d/guia/ESTILOS.md`) | [cine / editorial / cálido / impacto / color / técnico] |
| Color de acento | [#......] |
| Subtítulos | [CÓMO VAN: tamaño, posición, palabras resaltadas] |
| Palabras que se resaltan | [LISTA: van en `kit.json › claves`] |
| Retoque de cara | El tenue de `kit.json › piel`. No se sube. |
| Música | [CARPETA O «SIN MÚSICA»] |
| Duración | [DE X A Y SEGUNDOS] |
| Cómo abre | [RESPUESTA] |
| Cómo cierra | [RESPUESTA] |
| Videos animados | [BLANCO Y NEGRO DE FÁBRICA / CAMBIOS APROBADOS] |
| Carruseles | Su ficha está en `carruseles/marcas/{{CLAVE}}/ficha.md` |

## 4. Reglas fijas de esta marca

1. [REGLA]
2. [REGLA]

## 5. Muestra aprobada

| Dato | Respuesta |
|---|---|
| Archivo | [RUTA DEL VIDEO DE MUESTRA] |
| Fecha en que la aprobó | [AAAA-MM-DD] |
| Qué pidió cambiar antes de aprobar | [LISTA] |
