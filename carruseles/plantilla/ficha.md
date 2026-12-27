# Ficha de estilo · {{MARCA}}

Se define una sola vez y queda fija para todos los carruseles de esta marca. Cómo se llena: `guia/DISENO-CARRUSELES.md`, Parte 2.

**Estado de la ficha:** SIN LLENAR

| # | Dato | Respuesta | Ejemplo |
|---|---|---|---|
| 1 | Cuenta | [@CUENTA] | @tu_marca |
| 2 | Foto de perfil | `avatar.png` en esta carpeta: [FALTA / LISTA] | La cabeza completa cabe en el círculo |
| 3 | Palomita azul | [SÍ / NO] | Solo si la cuenta la tiene |
| 4 | Logo | `logo.png` en esta carpeta: [FALTA / LISTO / NO LLEVA] | El archivo oficial, sin rediseñar |
| 5 | Color de fondo | [#......] | `#F6F6F4` gris cálido casi blanco |
| 6 | Color del texto | [#......] | `#1B1C22` negro azulado |
| 7 | Color de acento (uno solo) | [#......] | `#D9573E` coral |
| 8 | Letra de titulares | [NOMBRE] | Instrument Serif |
| 9 | Letra del texto | [NOMBRE] | Jost |
| 10 | Letra de etiquetas | [NOMBRE] | Jost, en mayúsculas espaciadas |
| 11 | Cómo se destaca la frase clave | [RESPUESTA] | En cursiva y en el color de acento |
| 12 | Tipo de visuales | [RESPUESTA] | Dibujos de línea propios, con un toque del acento |
| 13 | Cuántas slides | [DE X A Y] | De 5 a 7, o lo que pida el tema |
| 14 | Cómo cierra | [RESPUESTA] | «Comenta PALABRA y te lo mando» · «Escríbenos por WhatsApp al…» |
| 15 | Lo que nunca va | [LISTA] | Emojis, fotos de banco de imágenes, un segundo color de acento |
| 16 | Carruseles que le gustan | [3 A 6 LINKS] | Sus imágenes se guardan en `referencias/` |
| 17 | ¿Llevan su foto? | [SÍ / NO / SEGÚN EL TEMA] | Se decide viendo la muestra con las dos portadas |

Claude calcula solo lo que falta a partir de estas respuestas: el gris del texto secundario, el color de las líneas y el tono claro del acento para rellenos.

## Lo que pidió para sus carruseles

| Dato | Respuesta |
|---|---|
| Temas | [TEMAS] |
| De dónde salen las ideas | [DE SUS VIDEOS / DE UN CARRUSEL QUE LE GUSTÓ / ELLA O ÉL PASA EL TEMA / SE LAS PROPONE CLAUDE] |
| Cuántos a la semana | [N] |
| Qué aprueba | El tema, la vista previa y el texto de la publicación |
| Tono | [TONO] |
| Datos reales que sí se pueden decir | [LISTA. Si no hay, se escribe NINGUNO] |
| Nombres que deben ir bien escritos | [LISTA] |

## Valores para la plantilla

Con la ficha llena, Claude anota aquí los valores exactos que van en `:root` de cada `preview.html` de esta marca:

```css
--fondo:[#......]; --texto:[#......]; --acento:[#......];
--gris:[#......]; --linea:[#......]; --tinte:[#......];
--f-titulo:'[LETRA]',serif;
--f-texto:'[LETRA]',sans-serif;
--f-etiqueta:'[LETRA]',sans-serif;
```
