[Directorio de zonas](README.md) · [Tablas y mapas](field/) · [Método](field/WORKFLOW.md)

# Siete maneras de empezar una manzana

Abre el [atlas de barrios](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html). Pega uno de los códigos que empiezan por B en la búsqueda. El contorno delimita una tarea de trabajo. Una vía de borde o un predio puede continuar fuera de él.

Estos ejemplos usan el mismo corte de datos que las tablas. Los números se refieren a objetos cartográficos. Verifica el estado actual antes de modelar y conserva las dudas en la entrega.

## 1. Plaza Herrera, Casco Antiguo

[`B6447b1e19d1d`](field/147/blocks.csv) · [Tarea del corregimiento #147](https://github.com/Rolilink/open-pty/issues/147) · [Objetos](field/147/objects.csv)

Las 88 referencias asignadas incluyen 49 bancas, 11 papeleras y nueve puntos de árbol. El parque [w1328293765](https://www.openstreetmap.org/way/1328293765/history/2) y el área peatonal [r18211488](https://www.openstreetmap.org/relation/18211488/history/1) se leen en conjunto.

**Primera entrega.** Trabaja un tramo de Avenida A. Sitúa las bancas con respecto al camino y al [monumento](https://www.openstreetmap.org/node/5804638649/history/4). Verifica con fotos la orientación del asiento y qué lado ocupa la papelera. Revisa que se pueda caminar sin atravesar una banca. Mantén pendientes las especies, los diámetros de copa y la forma del monumento hasta obtener referencias suficientes.

## 2. Avenida Cincuentenario, San Francisco

[`Bd6215b108aa0`](field/141/blocks.csv) · [#141](https://github.com/Rolilink/open-pty/issues/141) · [Observaciones de calle](field/141/VISUAL.md)

El inventario distingue 28 edificios principales, dos con modelo detallado en la revisión de partida. [P.H. Panorama](https://www.openstreetmap.org/way/1321738151/history/1) registra 40 pisos y [P.H. Boutique Quartier del Mar](https://www.openstreetmap.org/way/1321738154/history/1) registra 37. Panorama contiene las partes `w1321738152` y `w1321738153`. Quartier contiene `w1321738155` y `w1321738156`. Consulta las relaciones `part-in-shell` en `areas/133/141/contact.csv` del paquete.

**Primera entrega.** Compara un frente de cada torre con dos vistas fechadas. Conserva sus plantas, retranqueos, podios y diferencias de ritmo. Evita duplicar el volumen de las partes en la envolvente. Los pisos por sí solos no dan una altura en metros. Las tomas de Calle 79 Este, `w619186383`, muestran un tramo de césped y acera. Detén ese detalle al llegar a la intersección hasta verificar las rampas y el drenaje.

## 3. Calle 31 y Avenida Nacional, Calidonia

[`Bfc145020f368`](field/139/blocks.csv) · [#139](https://github.com/Rolilink/open-pty/issues/139) · [Vías](field/139/streets.csv)

La forma larga y estrecha activa `strip_check`. Siete tramos conforman el borde. No hay objetos asignados ni posibles cubiertas pendientes dentro de la unidad.

**Primera entrega.** Recorre los dos lados de [Avenida Nacional](https://www.openstreetmap.org/way/146990454/history/13) y ubica los enlaces con Calle 31. Verifica si hay una mediana, isleta u otro elemento vial. Busca cortes para peatones y el cambio de nivel de cada borde. Deja el uso del suelo pendiente si la evidencia solo permite trazar el perímetro.

## 4. Avenida Rogelio Arosemena, Arraiján Centro

[`B3071a42099dc`](field/151/blocks.csv) · [#151](https://github.com/Rolilink/open-pty/issues/151) · [Objetos](field/151/objects.csv)

La manzana contiene el [Cementerio de Arraiján](https://www.openstreetmap.org/way/604103612/history/1). Los 48 puntos de posibles cubiertas quedan fuera de ese polígono en el corte analizado. La posición de un punto no determina hasta dónde llega el techo.

**Primera entrega.** Inspecciona las detecciones situadas junto al borde y el acceso desde [Avenida Rogelio Arosemena](https://www.openstreetmap.org/way/623840496/history/6). Comprueba la fecha, la continuidad de cada techo y si hay construcciones anexas. Mantén el cerramiento y la vegetación separados de las estructuras vecinas. No asignes una vivienda a cada detección.

## 5. La Siesta, Tocumen

[`B248088a08c10`](field/157/blocks.csv) · [#157](https://github.com/Rolilink/open-pty/issues/157) · [Objetos](field/157/objects.csv)

Los 127 contornos de casa registran un piso. Otros siete objetos son tramos de muro. La versión de partida conserva las casas como huellas de base. Compara [una casa](https://www.openstreetmap.org/way/1575664140/history/1) y [un muro](https://www.openstreetmap.org/way/1575664149/history/1).

**Primera entrega.** Elige una fila entre dos accesos. Revisa las separaciones estrechas de `areas/136/157/contact.csv`. Respeta los pasillos y los contactos entre volúmenes. Busca varias vistas abiertas antes de proponer variaciones de alero, cubierta, portal, reja o jardín. Documenta qué variaciones siguen siendo provisionales.

## 6. Calle Segunda y Calle X, San Miguelito

[`B0c2c24f45ee7`](field/162/blocks.csv) · [#162](https://github.com/Rolilink/open-pty/issues/162) · [Observaciones de calle](field/162/VISUAL.md)

Siete trazas peatonales suman unos 554 m. Las líneas `w581758860` y `w581758856` se unen en el nodo `5565656962`. La malla de la escena tiene un rango de 10.5 m en la celda `13, -65`. Ese rango describe la celda completa.

**Primera entrega.** Comprueba las cotas en el nodo y en los extremos. Verifica muros, escalones y salida del drenaje antes de conectar los caminos. Busca `w620980711` en la ficha visual. La baranda amarilla solo está respaldada en el tramo visible junto al muro. Conserva pendientes la continuidad del cruce y las rampas.

## 7. Cinta Norteña, Panamá Norte

[`B878fdad0d49d`](field/172/blocks.csv) · [#172](https://github.com/Rolilink/open-pty/issues/172) · [Vías](field/172/streets.csv)

El [punto de cruce](https://www.openstreetmap.org/node/11769201556/history/3) es el primer nodo de la [línea peatonal](https://www.openstreetmap.org/way/1294852347/history/1). La línea mide unos 7.5 m. Ambas referencias pueden describir el mismo paso.

**Primera entrega.** Sigue la línea hasta el nodo `11730764983`, verifica ambos extremos y comprueba la continuidad de la acera. Revisa señalización, rebajes, pavimento táctil y posibles obstáculos. Vincula los dos códigos a una sola intervención si la evidencia confirma la correspondencia.

## Cómo repetir una comprobación

En la carpeta `Open-PTY` del [paquete de investigación](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip), ejecuta estas consultas o pídeselas a tu agente. Funcionan sin conexión con Python 3.9 o posterior.

```sh
python3 field.py block Bd6215b108aa0 --all
python3 field.py feature w1321738151
python3 field.py cell 13 -65 --all
python3 field.py feature w1294852347
```

En la [plantilla de entrega](field/CLAIM.md), identifica la tarea del barrio una vez confirmada la ubicación. Anota el código de manzana, objetos y versiones, conserva enlaces y créditos, separa lo observado de lo inferido y explica qué queda por revisar.

[Fuentes y condiciones por capa](field/SOURCES.md) · [Créditos de las tomas](field/sources/reviewed-views.csv) · © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

Las referencias de cubiertas proceden de Microsoft GlobalMLBuildingFootprints bajo [CDLA-Permissive-2.0](field/sources/CDLA-Permissive-2.0.txt). La malla de terreno utiliza Copernicus GLO-30 modificado. Se aplican los [avisos y límites de elevación](field/SOURCES.md#elevación-y-cobertura-terrestre).
