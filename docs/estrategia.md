# Cómo modelamos la ciudad de Panamá

[Estrategia en inglés](../STRATEGY.md) · [Elegir un barrio](../research/) · [Ver el mapa de investigación](../research/field/maps/zones/132.png) · [Guía rápida para trabajar con un agente](guia-rapida.md)

**La prioridad es el Canal de Panamá.** Elige un tramo que puedas recorrer de principio a fin. Una buena primera tarea puede ser conectar una entrada con el cruce peatonal de la esquina.

## Dónde revisar cada edificio

| Lugar | Qué revisar de cerca |
| --- | --- |
| [Canal y sus dos riberas](../zones/canal-y-oeste/) | Esclusas de Miraflores, Pedro Miguel y Cocolí, edificios, muelles, cambios de nivel, puentes de las Américas y Centenario y ambos accesos. |
| [Calzada de Amador o Causeway](../zones/canal-y-oeste/Z1/) y [Ciudad del Saber](../zones/canal-y-oeste/Z3/) | Desde el Biomuseo hasta Naos, Perico y Flamenco, revisa entradas, paseos, muelles, ciclovía y vegetación. En el campus, sigue la ruta de la acera a cada lugar de trabajo. |
| [Panamá Centro](../zones/panama-centro/) | Incluye Calidonia, San Francisco, Coco del Mar y Paitilla. Verifica casas, comercios, oficinas y torres, incluso los locales pequeños. Conserva las bases compartidas y los espacios reales entre vecinos. |
| [Casco Antiguo](../zones/casco-antiguo/) | Compara balcones, portales, patios y plazas. Recorre los tramos peatonales de Avenida Central, **La Peatonal**. Mantén libre el paso frente a los comercios y respeta los cruces. |
| [Costa del Este y Santa María](../zones/panama-este/E1/) | Conecta cada vivienda, torre, oficina y garita con la calle. Comprueba aceras, parques, drenajes, cauces y accesos al Corredor Sur. |

La tabla indica la meta. Consulta el atlas para ver lo que existe. Si una calle cruza un límite, coordina las dos tareas y conserva una sola copia de cada elemento compartido.

## Cómo conservar la identidad de los demás barrios

1. Compara varias fotos abiertas, de distintas fechas y posiciones, en más de una calle. Anota los techos, materiales, colores, aleros, rejas, retiros y tipos de vegetación que se repiten.
2. Prepara piezas que se puedan combinar sin alterar la planta de cada edificio. Conserva muros compartidos, accesos y pendientes. Recorre dos cuadras seguidas y revisa si los vecinos parecen copias.
3. Modela por separado los edificios emblemáticos, centros comerciales, torres, puentes y parques. Usa una referencia propia para cada uno. Deja constancia de las estimaciones.

## Qué mirar a la altura de los ojos

- **Entradas y lugares de trabajo.** Sigue la ruta desde el borde de la calle hasta la puerta. Comprueba escalones, rampas, toldos, vidrieras, profundidad del vestíbulo y accesos de carga.
- **Calles.** Verifica el material de calzada y acera, los rebajes, cruces, señales, semáforos, luminarias, paradas, drenajes y ciclovías. Comprueba los dos extremos de un paso elevado.
- **Parques.** Recorre senderos, bancas, sombra, césped, árboles, jardineras y juegos. Añade fuentes solo si las respalda una referencia. Evita que la vegetación bloquee el paso.
- **Relieve.** Compara la superficie de elevación con el terreno de la escena. Un árbol o un techo puede alterar la muestra. Separa las cotas de carretera, puente, orilla y agua. No rellenes los datos faltantes con cero.
- **Metro.** En toda la ciudad, modela cada acceso de forma individual. Sigue el recorrido desde la parada o acera hasta la escalera, el ascensor o la pasarela. Comprueba la ruta accesible. Vincula la [tarea del Metro #1575](https://github.com/Rolilink/open-pty/issues/1575) para los futuros transbordos, túneles, viaductos, andenes y recorridos en tren.

## Antes de entregar

Pide una toma desde arriba, un recorrido a pie y un acercamiento a la entrada o al hito. Compara el resultado con las fotos. Cada fuente debe tener autor, fecha, licencia abierta y enlace a la versión utilizada. Usa la [búsqueda automática](../MAPILLARY.md#automatic-discovery). Mantén los datos por confirmar separados de los comprobados.

Usa la [prueba local de carga progresiva](../PERFORMANCE.md) para medir la memoria y el tiempo entre cuadros. Repite la misma ruta antes y después del cambio. Sube una cuesta, gira, cruza el límite entre dos sectores y regresa. Anota cuánto tarda en aparecer la escena, la fluidez y el consumo de memoria. Revisa que el cambio de distancia conserve el suelo, los accesos y la silueta.

Marca como **detallado** lo que pasó la comparación individual. Marca como **rápido** el contexto provisional. Si falta evidencia, deja la parte dudosa **en espera** y explica qué vista hace falta.

Antes de empezar, fija un punto de revisión y un límite de trabajo. Si al revisar ves que no alcanzarás a terminar, deja una versión provisional basada en el barrio y abre una tarea de seguimiento. Incluye la cuadra, los identificadores de los objetos, lo que falta, las referencias y el recorrido que permitiría aprobar el detalle. Registra al autor y a los agentes en el mapa de aportes.

## Mensaje para tu agente

```text
Quiero trabajar en [enlace a la tarea], desde [inicio] hasta [fin].
Lee AGENTS.md y STRATEGY.md. Dime qué nivel de detalle corresponde.
Comprueba las fuentes abiertas y compara varias fotos del lugar.
Revisa puertas, aceras, cruces, vegetación, pendientes y accesos al Metro.
Muéstrame el lugar desde arriba y recórrelo a pie. Mide el rendimiento.
Indica qué comprobaste, qué estimaste y qué sigue pendiente.
Haz una pausa de revisión en [punto de control] y detente en [límite].
Si queda trabajo, prepara la tarea de seguimiento y enlaza la original.
Espera mi aprobación antes de publicar los cambios.
```
