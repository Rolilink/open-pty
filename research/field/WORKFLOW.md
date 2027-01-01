# Cómo preparar una manzana de Open PTY

[Índice](README.md) · [Datos y consultas](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip) · [Fuentes](SOURCES.md)

## 1. Define un trabajo pequeño

Abre la tarea de GitHub y comprueba si alguien ya está trabajando en esa calle. Lee el plan del corregimiento y su archivo VISUAL.md. El mapa del barrio sirve para comenzar la búsqueda. Confirma primero la identidad del lugar.

Elige una unidad que puedas mostrar completa en un recorrido corto.

| Unidad | Cuándo usarla | Qué conservar |
|---|---|---|
| Manzana B… | Hay un recinto vial claro | Calles de borde, huellas reales, patios y conexiones |
| Celda i, j | Faltan recintos cerrados o hay una ladera | Recorte de 125 m, vecinos y perfiles |
| Tramo w… / número | Una fracción de calle tiene un problema concreto | Sentido, distancia al origen, ambos extremos y veredas |
| Cruce X… | Se superponen recorridos | Cada nivel, nodos, márgenes, terraplenes y continuidad |
| Enlace R… | Hay un intercambio de autopista | Ramales, empalmes, cambios de carril y retornos |
| Objeto n…, w… o r… | Un edificio, parada, parque o elemento requiere atención individual | Revisión, geometría, relación con otras piezas y fotografías |
| Unión de equipos | Una calle o volumen cruza el borde del trabajo | Código de shared-edges.csv, participantes y cotas compartidas |

Si un trazado continúa al otro lado, acuerda los extremos con el otro equipo. Una sola persona mantiene el objeto común. En el resto de la zona úsalo como referencia. Para probar el lector desde la raíz del paquete usa estos ejemplos.

~~~sh
python3 field.py find "Villa Zaíta"
python3 field.py issue 180
python3 field.py block Bfef21fcfc648 --all
python3 field.py cell 4 -99 --all
python3 field.py shared J8003917929
python3 field.py crossing X07042
~~~

## 2. Separa los datos de las decisiones

| Etiqueta en tu registro | Cuándo corresponde | Ejemplo de uso |
|---|---|---|
| Documentado | Dato identificable de un mapa, directorio o medición | Piso declarado en OSM con versión |
| Visible | Rasgo reconocible y localizado en una imagen fechada | Alero curvo visible desde dos sentidos |
| Inferido | Aproximación acotada por comparables o repetición | Módulo provisional de una vivienda corriente |
| Pendiente | Falta evidencia, las fuentes chocan o el objeto cambió | Altura bajo un puente, parte oculta o vía en obra |

Cada etiqueta se aplica a un atributo. Una fachada visible puede tener la altura pendiente. Una calle con pavimento conocido puede carecer de evidencia de ancho. Guarda las medidas con sus unidades, procedencia y fecha. Registra por separado el estado del modelo.

Antes de dibujar, fija la versión del mapa, la fecha de las imágenes y el conjunto de elevación. Compara dos vistas compatibles, preferiblemente en sentidos opuestos, y una tercera desde otra esquina para torres, centros comerciales, puentes y accesos complejos. Si faltan ángulos, deja en espera las caras ocultas. Evita mezclar fases de construcción.

Una cámara próxima puede estar detrás de un muro, dentro de un vehículo o mirando al lado equivocado. Abre la vista, comprueba la alineación sobre la calle y reconoce al menos dos puntos de apoyo, como una esquina y un acceso. Guarda el identificador de la foto y anota el tramo que se ve. Un panorama visto con dos recortes sigue siendo una sola toma.

## 3. Fija el terreno y los encuentros antes de añadir adornos

1. Lee los perfiles de las calles y celdas vecinas. Compara la superficie satelital con el terreno de escena. Comprueba al menos un punto alto, uno bajo y cada cambio de rasante.
2. Identifica cómo drena el sitio. Traza ríos, cunetas, desagües, alcantarillas y muros sin interrumpir el flujo en el borde de la celda. Mantén visibles las dos orillas cuando haya un puente.
3. Comprueba las rampas de entrada y salida, escaleras y accesos peatonales. En una ladera, separa plataformas, contenciones y zócalos. Conserva pendientes transversales donde exista evidencia.
4. No sustituyas una cota ausente por cero. Nunca deduzcas el gálibo de un puente o una altura de edificio restando el terreno a un píxel de superficie. Mantén la calzada, el paso inferior y el agua como superficies independientes.
5. Vuelve a cruzar cada borde desde el lado opuesto. Busca escalones, bases flotantes, árboles suspendidos, volúmenes enterrados y puntos de agua que suban contra la pendiente.

### En Blender

Usa metros, un origen local cercano y una transformación reversible. Los ejes de la escena son x al este, z al sur e y hacia arriba. Para editar en Blender, una opción con eje vertical Z es X = x − x₀, Y = z₀ − z, Z = y − y₀. Conserva el origen. Prueba la conversión de ida y vuelta con dos esquinas y un punto elevado antes de exportar.

Guarda el identificador de fuente, el dueño, el origen y el nivel de confianza por objeto. Agrupa los materiales por uso. Conserva una sola malla para cada elemento de borde y referencias en las celdas vecinas. Exporta un GLB de prueba con escala aplicada, normales, materiales, colisiones cuando proceda y niveles de detalle. Verifica orientación y alturas en el visor de destino. En un motor con eje vertical Y, comprueba que el exportador haya convertido los ejes una sola vez.

## 4. Recorre las calles a pie y en vehículo

- **Calzada.** Empieza en un cruce y termina en el siguiente. Comprueba sentido, carriles, radios aparentes, medianas, giros, separación física, pintura, refugios, tratamiento de superficie, accesos a garajes y paradas. Si el ancho es desconocido, conserva el eje y etiqueta las bandas de prueba como provisionales.
- **Aceras.** Revisa ambos costados de forma independiente. Sigue el ancho libre, material, bordillo, vados, guías táctiles, escalones, barandales, bancos, postes, cajas, árboles, sombra y basura. Comprueba el recorrido completo entre esquinas antes de afirmar que es accesible.
- **Cruces.** Distingue cebra, cruce sin pintar, paso elevado y cruce solo geométrico. Comprueba cada aproximación, orientación de semáforos, línea de parada, isleta, rampa, botón y giro permitido. No inventes fases de semáforo ni conexiones de tráfico.
- **Bicicletas.** Distingue ciclovía separada, franja pintada y circulación compartida. Sigue las transiciones por intersecciones, puentes, paradas y entradas. Comprueba sentidos, separadores, anchos y fin del carril.
- **Corredores.** Conserva ambas calzadas. Sigue cada ramal desde la bifurcación hasta la incorporación. Contrasta flechas, cebreados, peaje, defensas, muros, taludes, drenajes, vías de servicio y cada cambio de nivel. Comprueba las entradas a los corredores Norte y Sur sin fusionar calzadas próximas.
- **Viaductos.** Separa tablero, parapeto, vigas, pilas, estribos y vano inferior. Sigue la rampa de transición por separado. Un cruce en planta puede tener varios niveles. Verifica el nivel de la vía inferior y los enlaces peatonales.
- **Metro y MiBus.** Revisa posición y sentido de cada plataforma, acceso público, cubierta, escalera, ascensor, zona de pago, pasillo, acera, bahía, bancos e iluminación. Una parada histórica puede haberse trasladado. Conserva la diferencia entre una parada, una boca de estación y el punto de referencia de una línea.
- **Ríos y bahía.** Comprueba cauce, puentes, alcantarillas, senderos, taludes y protección de orilla. En marinas, deja agua entre pantalanes. Distingue muelles, boyas y embarcaciones transitorias. No uses la línea de agua de una sola foto como cota permanente.

## 5. Comprueba cada volumen y su relación con la calle

Empieza por los polígonos con sus huecos. El ancho y la profundidad de la caja girada sirven para detectar escalas incorrectas. Los puntos aislados y anillos defectuosos quedan en espera. Inspecciona las relaciones de partes y fachadas antes de extruir un contorno general.

- **Viviendas.** Incluye casas bajas y edificios sin rótulo. Comprueba patios, fachadas compartidas, techos inclinados, aleros, retranqueos, cercas, portones y estacionamientos cubiertos. Registra las unidades por huella comprobada. Evita inferir ocupación, residentes o datos privados.
- **Torres y hoteles.** Identifica basamento, pórtico, recesos, relieves, balcones, esquinas, ritmo de ventanas, planta técnica y corona. Comprueba el perfil en tres vistas y el encuentro con el suelo desde la acera opuesta. Cuando los cambios se leen en la silueta, represéntalos con geometría. Rechaza un prisma liso si las tomas muestran cambios de plano.
- **Frente de avenida Balboa.** El orden comunicado por el usuario es BICSA, Hilton, The Waters y Yoo. Es una indicación para comprobar contra las fichas y las vistas de calle. Revisa los espacios mínimos y verifica si hay un paso real. Comprueba el basamento común y los arcos de Princesa y Condesa, además del contacto con Yoo. Mantén el derecho de vía donde se documente.
- **Centros comerciales y referentes.** Revisa cada fachada, entradas de clientes, taxis y entregas, accesos peatonales, lucernarios, patios, estacionamientos y cambios de volumen. Modela por separado las piezas que cambian la silueta. Conserva el contexto de la manzana.
- **Naves y talleres.** Comprueba crujías, lucernarios, muelles de carga visibles, patios y cercas. Ajusta el perfil al techo real. Distingue la vía pública del acceso de servicio.
- **Obras.** Distingue fecha de captura, estructura en construcción y forma terminada. No mezcles una fase reciente con una antigua sin dejarlo explícito.
- **Casco histórico.** Conserva el ancho de cada parcela visible, paños, zócalos, pórticos, ritmo de puertas, balcones, soportales, cubierta y patios. Trabaja primero en la continuidad de la calle. Los elementos ocultos quedan abiertos.

## 6. Añade vegetación y variación con respaldo

Compara fotografías de varias calles próximas antes de definir una familia de viviendas, árboles o mobiliario. Registra los rasgos que se repiten y los rangos observados. Conserva manualmente los referentes y las torres. En el resto, varía ritmo, inclinación, color y retranqueo dentro de esos rangos. Revisa el resultado en cinco posiciones y elimina secuencias idénticas visibles desde la acera.

Usa WorldCover como contexto de copa, césped, humedal o manglar. Comprueba dónde queda suelo plantable. Los reportes municipales de plantones dan pistas de especies y fechas. Una especie registrada en el corregimiento no establece su presencia en una calle. No distribuyas árboles sobre edificios, bordillos, puentes, agua o recorridos. Conserva los activos decorativos en una capa removible.

En parques, comprueba entradas, continuidad de senderos, iluminación, equipamiento, áreas de juego, canchas, mobiliario, fuentes, circulación de bicicletas y vistas hacia el agua. Contrasta la relación entre sombra, vegetación y plazas abiertas. Registra el origen y la licencia de toda textura o modelo.

## 7. Haz una revisión independiente

Entrega al revisor las fuentes abiertas y los renders del mismo objeto, alineados por posición y dirección. Pide una lista de diferencias con evidencia y un criterio de cierre. Tras corregir, repite las mismas cámaras. Conserva ambos resultados.

| Verificación | Condición para aceptar |
|---|---|
| Identidad | Lugar, dirección, fecha y fase de obra coherentes |
| Volumen | Huella, altura respaldada o provisional y silueta coherente desde varias vistas |
| Relieve | Contacto continuo con suelo y bordes adyacentes, sin asumir cotas ausentes |
| Calle | Todos los accesos revisados desde ambos sentidos y a pie |
| Separación | Sin pasos falsos, cruces imposibles, torres duplicadas ni pilares dentro de la calzada |
| Rendimiento | Carga por zona, sin duplicación en bordes ni saltos visibles de detalle |
| Fuentes | Cada rasgo importante tiene respaldo o una marca de inferencia o espera |
| Registro | Tarea, modelos y colaboradores enlazados, con vistas antes y después |

Si una revisión detecta un patrón recurrente, añade un ejemplo y una prueba a la guía del proyecto antes de encargar otra manzana. Separa un defecto observado de una petición estética. No cierres una tarea que conserve un conflicto de identidad, altura o acceso crítico.

## 8. Entrega al responsable

Copia la [plantilla de entrega](CLAIM.md). Adjunta una vista desde arriba, dos desde el nivel de la calle y una comparación con las referencias. Acompaña las intersecciones complejas de un recorrido corto. Incluye la lista de decisiones, asuntos pendientes, geometría de los encuentros y pruebas ejecutadas.

Mantén la investigación y el modelado en espacios de trabajo distintos. No añadas capturas temporales, material sin licencia, secretos ni archivos intermedios. Registra quién hizo cada cambio, el agente, el modelo, el tipo de pesos cuando se conozca y el grado de detalle. Presenta el recorrido al responsable antes de solicitar la publicación.
