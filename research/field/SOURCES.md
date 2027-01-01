# Fuentes y permisos de uso

[Volver al índice](README.md) · [Catálogo con las huellas SHA-256](sources/datasets.csv) · [Versión para programas](sources/datasets.json)

Este paquete conserva capas independientes. Los términos de cada fuente siguen vigentes. Si separas una tabla, una imagen o un mapa, incluye la atribución y las licencias que le corresponden. Comprueba la edición antes de reutilizar un recurso vivo. Una descarga actual puede tener contenido diferente.

Los textos originales del atlas y las fichas se ofrecen bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cita a Open PTY y los autores indicados, enlaza la versión y señala tus cambios. Los créditos individuales, las licencias de las fuentes y los avisos de cada producto siguen vigentes. Consulta la [guía del proyecto](https://github.com/Rolilink/open-pty/blob/main/LICENSING.md).

## Geometría, atributos y obra previa

© OpenStreetMap contributors. Datos y derivados de OSM bajo [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Ver [atribución y condiciones](https://www.openstreetmap.org/copyright). [Extracto de Panamá de Geofabrik](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf) del 26 de diciembre de 2026. Se conservaron identificadores y versiones. La selección se proyectó al espacio de la escena, se clasificó y se dividió en zonas de trabajo, tramos y manzanas. Los mapas son representaciones de ese corte.

El archivo [plan.sqlite](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip) incluye la selección vectorial y las relaciones derivadas. Las tablas de área, los índices de cobertura y las exportaciones GeoJSON que derivan de OSM conservan ODbL. Los nombres y términos de otras fuentes se indican por separado. La selección no representa un padrón catastral.

Versión de [Open PTY](https://github.com/Rolilink/open-pty/tree/a78aaf4fbb7cf6b579494de2191ee3d80622af67) usada para verificar modelos, ajustes del relieve y créditos. Consulta los [registros anteriores](sources/project-files.csv) y su [lista de evidencias](sources/earlier-evidence.csv). Las licencias del proyecto y las de cada fuente se conservan. Los números de GitHub provienen del árbol de [#132](https://github.com/Rolilink/open-pty/issues/132).

## Censo, lugares y datos públicos

Instituto Nacional de Estadística y Censo de Panamá, Contraloría General de la República. [Censos 2023, cuadros 2 y 3](https://www.inec.gob.pa/publicaciones/Default3.aspx?ID_CATEGORIA=19&ID_PUBLICACION=1231) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se seleccionaron nombres, filas y viviendas particulares ocupadas. Las pistas geográficas, las zonas de trabajo y las agrupaciones de tareas son elaboraciones de este proyecto. Se conservan filas parciales.

[GeoNames](https://www.geonames.org/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se filtran localidades panameñas y variantes del nombre. Los enlaces utilizan el ID original. Las coincidencias solo sirven de orientación.

Las siguientes fichas del portal oficial describen la licencia de cada tabla. Se usaron comparaciones de nombre o proximidad. Se excluyeron enlaces de localización ajenos a las fuentes de trabajo.

- [AIG - Puntos de acceso de la Red Nacional Internet (InternetParaTodos) Vigente al 6 sept 2022](https://www.datosabiertos.gob.pa/dataset/aig-puntos-de-acceso-de-la-red-nacional-internet-internetparatodos-vigente-al-6-sept-2022) · 2022-09-16 · Creative Commons Attribution.
- [CSS Localización Unidades Ejecutoras de Salud](https://www.datosabiertos.gob.pa/dataset/css-localizacion-unidades-ejecutoras-de-salud) · 2020-01-08 · Creative Commons Attribution.
- [Línea 1 del Metro de Panamá S.A.- Estaciones y trazado georeferenciado](https://www.datosabiertos.gob.pa/dataset/estaciones-georeferenciadas-linea1-del-metro-de-panama) · 2022-07-28 · Creative Commons Attribution.
- [Línea 2 del Metro de Panamá S.A. - Estaciones y trazado georeferenciado](https://www.datosabiertos.gob.pa/dataset/estaciones-georeferenciadas-de-linea-2-del-metro-de-panama) · 2022-07-28 · Creative Commons Attribution.
- [Alcaldía de Panamá (MUPA) - Dirección de Gestión Ambiental](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-mupa-direccion-de-gestion-ambiental) · 2022-08-19 · Creative Commons CCZero.
- [Alcaldía de Panamá - Dirección de Gestión Ambiental -Arborización 2025](https://www.datosabiertos.gob.pa/dataset/alcaldia-de-panama-direccion-de-gestion-ambiental-arborizacion-2025) · 2026-01-30 · Creative Commons CCZero.

AIG y Caja de Seguro Social aportan referencias históricas de lugares. Metro de Panamá aporta posiciones de las líneas 1 y 2 de 2022. Se conservan las diferencias con los puntos de referencia de OSM. Los nombres de parques y reportes de plantación del Municipio de Panamá se compararon por corregimiento. Estas fuentes no definen las coordenadas de cada árbol ni confirman la apertura de un lugar hoy.

Panatrans-dataset © www.panatrans.org contributors, distributed under Open Database License. [Versión archivada de 2016](https://github.com/merlos/panatrans-dataset/tree/3064df0e992112cd9e5b00515689525e2a526433) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [DbCL 1.0](https://opendatacommons.org/licenses/dbcl/1-0/). Se extrajeron referencias de paradas y secuencias históricas. Las relaciones con posibles plataformas actuales usan un radio de 75 m, sin confirmar servicio ni recorrido.

## Elevación y cobertura terrestre

[Copernicus GLO-30](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf). Se interpoló la superficie en una cuadrícula de 25 m, se calcularon perfiles y se produjo sombreado. Las alturas son ortométricas en EGM2008. El dato original incluye árboles y edificios. La superficie se conserva separada del terreno de escena y de los valores etiquetados en OSM.

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

Zanaga et al. · [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se muestreó por clase más próxima. El agua y la vegetación aparecen como contexto. Los resúmenes de cada celda se calcularon a partir de las clases muestreadas.

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.

## Comprobación independiente de cubiertas

Microsoft · [GlobalMLBuildingFootprints](https://github.com/microsoft/GlobalMLBuildingFootprints/tree/82577ce04b0e30668a4eecef124c38ba08b86c13) · archivos de Panamá del 12 de noviembre de 2026 · [CDLA-Permissive-2.0](https://cdla.dev/permissive-2-0/). Incluye la [licencia íntegra](sources/CDLA-Permissive-2.0.txt). Se conservaron puntos de referencia, áreas y resultados de comparación. Una detección automática no autoriza por sí sola un edificio. Los campos de origen se mantienen separados de la geometría OSM.

## Imágenes y crítica

El [catálogo de vistas revisadas](sources/reviewed-views.csv) contiene 1,131 referencias individuales de Mapillary. Los enlaces incluyen el original, su autor, su perfil, la fecha y la licencia. Esta carpeta usa enlaces a las imágenes. La columna de adaptación indica la vista empleada en la revisión. Las imágenes y sus adaptaciones se comparten bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Consulta la [política de imágenes de Mapillary](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data). La distancia indica la separación al punto de estudio.

La [evidencia anterior](sources/earlier-evidence.csv) enlaza a páginas individuales de Wikimedia Commons y Mapillary. Los permisos varían por imagen. Las pistas de cámara adicionales son enlaces para investigar y no se cuentan como vistas revisadas. El paquete no incluye credenciales, respuestas originales de la API ni panoramas completos.

Las observaciones y relaciones geográficas derivadas se comparten como datos abiertos bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Las [condiciones de Mapillary para datos derivados](https://help.mapillary.com/hc/en-us/articles/115001777705-OpenStreetMap-compatibility) exigen que estén disponibles públicamente bajo esa licencia al compartirlos fuera de OSM. Entrega la base derivada o los cambios que correspondan junto con las atribuciones.

## Composición

Source Sans 3 · Adobe, [SIL Open Font License 1.1](sources/Source-Sans-3-OFL.txt). Las ilustraciones vectoriales, mapas y cuadros de análisis se produjeron para Open PTY con las atribuciones indicadas. El lector local [field.py](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research.zip) se ofrece bajo [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Esta declaración se limita al código de ese lector.

Fuentes consultadas para el inventario de trabajo al 2027-01-01. La fecha de cada conjunto se conserva por separado en el catálogo.
