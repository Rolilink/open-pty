# Aporta una cuadra de Panamá con tu agente

Puedes ayudar aunque nunca hayas programado ni abierto Blender. Un agente es un asistente que, con tu permiso, puede trabajar en una carpeta de tu computadora. Tú eliges el lugar y revisas el resultado. El video usa una computadora Mac como ejemplo. También hay indicaciones para Linux y Windows con WSL.

**[Empezar con el video corto y tres mensajes](guia-rapida.md)** · [Tutorial detallado en español latino](https://github.com/user-attachments/assets/f58ceaa0-71e9-4c1e-8139-ce03eede8cc7) · [Elegir una tarea](../research/) · [Leer las reglas del proyecto](../AGENTS.md)

**[Copiar los mensajes para tu agente](mensajes-para-tu-agente.md)**

El tutorial detallado dura 5 min 28 s. Busca el paso que necesites en la barra del video.

| Tiempo | Qué aprenderás |
|---|---|
| 0:19 | Encontrar una tarea y crear tu copia en GitHub |
| 0:55 | Escribir el encargo para tu agente |
| 1:25 | Instalar GitHub CLI y autorizar la cuenta |
| 2:02 | Preparar Blender |
| 2:23 | Consultar OpenStreetMap y registrar una aplicación de Mapillary |
| 2:59 | Guardar tu clave en privado |
| 3:28 | Revisar fotos, geometría y créditos |
| 4:20 | Pedirle al agente que abra el pull request |
| 4:56 | Abrir el enlace y seguir la revisión |

Consulta [qué modelar en tu zona](estrategia.md). Puedes empezar por una sola entrada, recorrer la acera hasta el cruce y comprobar si la pendiente y los materiales coinciden con las fotos.

## 1. Elige un lugar pequeño

En el [directorio de Open PTY](../research/), elige una zona y un corregimiento. Abre **Sub-issues** y selecciona tu barrio o localidad. Lee los comentarios y las propuestas relacionadas para no duplicar el trabajo. En el video usamos la [tarea 21 de Río Abajo](https://github.com/Rolilink/open-pty/issues/21) como ejemplo histórico. Esa tarea está cerrada. Usa el enlace de tu barrio en el directorio actual. El [PR 122](https://github.com/Rolilink/open-pty/pull/122) ya incluye Terrano Plaza. Elige otro cambio pendiente para tu aporte.

Puedes dejar un comentario como este.

> Voy a revisar la entrada de [lugar], entre [calle] y [calle]. Me ocuparé solo de esa entrada.

**Para avisar de un error basta un comentario.** Incluye un enlace público, el punto de vista, la fecha y lo que observas. Puedes terminar aquí. Si quieres proponer un cambio en 3D, sigue con el paso 2.

## 2. Crea una copia

Inicia sesión en GitHub. En la página de Open PTY, pulsa **Fork** y luego **Create fork**. Verás tu nombre de usuario antes de `/open-pty`. Copia la dirección de esa página. Si ya tienes una copia, dile al agente que compruebe si está al día y que conserve tu trabajo.

## 3. Dale una tarea a tu agente

Abre una carpeta vacía con tu asistente de programación. Pega este mensaje después de sustituir los campos entre corchetes. Puedes usar el agente que prefieras. Controla tu propio límite de gasto.

```text
Quiero ayudar a Open PTY. Mi copia es [enlace de tu fork].
La tarea original es [enlace del issue]. Revisa solo [lugar y detalle].
Comprueba Git y GitHub CLI. Cuando autorice las instalaciones y el acceso,
descarga mi copia en esta carpeta. Lee AGENTS.md, CONTRIBUTING.md,
SOURCES.md y .agents/skills/map-open-pty/SKILL.md.
Crea una rama separada. Explícame en español qué necesitas instalar
y pide permiso antes de hacerlo. Comprueba el proyecto localmente.
Dedica como máximo diez minutos o [mi límite menor]. Si no alcanza,
dime qué quedó pendiente. No publiques ni uses otros agentes.
Nunca pidas mis contraseñas ni claves. No abras archivos de credenciales.
```

El agente puede preparar las herramientas si tiene acceso a tu equipo. Si un programa pide que inicies sesión, hazlo en su propia ventana. Revisa el nombre del programa y los permisos antes de aceptar.

### Conecta GitHub una vez

**Git** guarda los cambios en tu equipo. **GitHub CLI**, también llamada `gh`, le permite al agente enviar tu propuesta a GitHub. El programa de terminal es la ventana donde se escriben los comandos. Puedes dejarle al agente las comprobaciones y las instalaciones que autorices.

```text
Comprueba Git y GitHub CLI con git --version y gh --version.
Si falta algo, consulta las instrucciones oficiales para mi equipo.
Antes de instalar, dime qué necesitas y espera mi autorización.
Si tengo que iniciar sesión, detente y guíame sin ver mis códigos.
Comprueba después la conexión sin imprimir mis datos de cuenta.
```

En una Mac que ya tenga Homebrew, el agente puede usar [la fórmula oficial](https://formulae.brew.sh/formula/gh) si falta GitHub CLI.

```sh
brew install gh
```

Si usas otro sistema o no tienes Homebrew, el agente puede seguir [las instrucciones de GitHub CLI](https://github.com/cli/cli#installation) y [las de Git](https://git-scm.com/downloads). En el video ya estaban instalados. La comprobación evita instalarlos dos veces.

Si el agente indica que no hay conexión con tu cuenta, **deja de compartir pantalla**. En tu propia terminal ejecuta esta línea y sigue [la autorización de GitHub](https://cli.github.com/manual/gh_auth_login) desde tu navegador. Confirma el dominio, el usuario y los permisos. Escribe el código temporal únicamente donde te lo pida GitHub.

```sh
gh auth login --web
```

Dile al agente que valide la conexión con `gh auth status --hostname github.com` sin mostrar la salida. El ejemplo del video descarga solo la raíz del proyecto para mostrar la rama. Para trabajar, pide una copia completa de tu fork. Si el agente usó una copia parcial como la del video, debe activar el resto de los archivos con `git sparse-checkout disable` antes de continuar. Comprueba que estén las carpetas `scripts` y `.agents`.

## 4. Comprueba Blender

Para mirar una captura o señalar un error no hace falta instalar nada. Para cambiar un modelo, el agente puede preparar el motor de Blender dentro de una carpeta de trabajo. La aplicación de escritorio sirve para abrir el archivo editable `.blend`.

```text
Prepara solo lo necesario para esta tarea. Revisa las versiones en la
guía del repositorio. Mantén separados el entorno de Blender y el de
Mapillary. Verifica que el motor de Blender funcione, abre un estudio
existente y enséñame una vista local. No cambies el original.
```

Si quieres abrirlo tú, usa [la descarga oficial de Blender](https://www.blender.org/download/) y elige tu sistema. En Mac abre el archivo descargado y arrastra Blender a Aplicaciones. En Windows abre el instalador y sigue el asistente. Consulta la [guía oficial](https://docs.blender.org/manual/en/latest/getting_started/installing/) si tu equipo necesita otra versión. El agente debe seguir las versiones del proyecto para generar los modelos.

## 5. Crea tu acceso a Mapillary

Este paso solo hace falta para buscar fotos de calle desde la herramienta. El mapa incluido y las consultas al extracto local de OpenStreetMap funcionan sin esa clave.

1. Inicia sesión en [Mapillary](https://www.mapillary.com/) con tu propia cuenta. Abre el [panel de desarrolladores](https://www.mapillary.com/dashboard/developers).
2. Si ya tienes una aplicación, busca su fila. Si necesitas una, elige **Register application**. En **Application name** puedes escribir *Mi cuadra en Panamá*. En **Description** describe el uso real, por ejemplo *Consultar fotos de calles para modelar mi barrio en Open PTY*. Completa tus datos y activa solo **READ** para esta consulta. Pulsa **Register**.
3. En la fila de tu aplicación, busca la columna **Access Token**. Al elegir **View** puede aparecer el valor completo. Si grabas o compartes pantalla, oculta esa ventana antes de abrirlo. La [guía de Mapillary](https://mapillary.github.io/mapillary-js/docs/intro/try/) llama a esta clave **Client Access Token**. Espera el aviso del siguiente paso antes de copiarla.

## 6. Guarda la clave tú mismo

**Mantén el valor fuera de las grabaciones y la pantalla compartida.** No pegues la clave en el chat, una instrucción del agente, un comentario, un archivo del repositorio o una captura. El agente solo necesita decirte cómo abrir una terminal personal en la carpeta que contiene `README.md` y `scripts`.

En Mac, abre Finder, busca la carpeta del proyecto, haz clic en ella con el botón derecho y elige **Nueva ventana de Terminal en la carpeta** en Servicios. En Linux puedes usar **Abrir en una terminal** en tu gestor de archivos. Si no encuentras la opción, pide instrucciones para tu equipo. Ejecuta esta línea personalmente sin agregar nada al final. En Windows, el ejemplo requiere [WSL](https://learn.microsoft.com/es-es/windows/wsl/), la misma carpeta de trabajo y el mismo usuario que usarás para ejecutar el proyecto.

```sh
python3 scripts/configurar_mapillary.py
```

Espera el aviso. Vuelve a Mapillary, pulsa **View** y luego **Copy** en privado, regresa a la terminal y pega la clave **una sola vez**. Pulsa **Enter**. No aparecen letras ni puntos. El programa guarda el valor en tu perfil con acceso solo para tu usuario, en `~/.config/open-pty/mapillary.token`. Es un archivo local de texto con permisos restringidos, no una caja fuerte cifrada. Si detecta una clave existente o una variable configurada, las conserva. Copia un texto sin importancia para sustituir el contenido actual del portapapeles. Si usas un historial del portapapeles, borra también esa entrada.

Si no aparece el aviso, no pegues la clave. Comprueba que abriste tu propia terminal, fuera del chat, en la carpeta correcta. Si se publicó una clave por error, revócala en Mapillary y genera una nueva. Consulta la [configuración de Mapillary](../MAPILLARY.md#setup) para otras opciones.

## 7. Comprueba las fotos y el modelo

Vuelve al agente. Para probar el ejemplo del video, copia este mensaje.

```text
Usa el buscador aprobado en MAPILLARY.md. Comprueba la foto pública
1171424687639166 cerca de 9.0157587, -79.5052548, con radio de 65 metros.
La herramienta puede usar su configuración local. No leas ni muestres
la clave. Dime si coincide el identificador de la imagen y muéstrame
el enlace público. Distingue una foto encontrada de una foto revisada.
```

[Ver la foto de Terrano Plaza de kaart_1, 7 de enero de 2024, CC BY-SA 4.0](https://www.mapillary.com/app/?pKey=1171424687639166). Una foto antigua puede mostrar una etapa diferente. Si no aparece o hay un error, anota la duda. Un error aislado no demuestra que falten fotos o que la clave sea inválida.

El agente puede reproducir esta prueba desde la raíz del proyecto con el entorno de [MAPILLARY.md](../MAPILLARY.md). No necesita que le entregues tu clave.

```sh
.cache/mly-tools/bin/python scripts/map_harness.py discover \
  --near 9.0157587 -79.5052548 --radius 65 --image 1171424687639166
```

Busca la coincidencia en `sites.near.mapillary.match`. El [registro de Río Abajo](../evidence/blocks/rio-abajo-oeste.json) relaciona tres tomas con [la planta de Terrano Plaza](https://www.openstreetmap.org/relation/17719118). Revisa las curvas de los balcones y el acceso vehicular antes de sugerir un cambio.

Después, vuelve a **tu** lugar con este mensaje.

```text
Para [mi lugar], usa la búsqueda automática del proyecto. Comprueba el
contorno y la versión en OpenStreetMap. Revisa varios ángulos de Mapillary
y las imágenes disponibles de Wikimedia Commons. Confirma autor, fecha,
enlace y licencia abierta de cada referencia antes de usarla. Si un dato
no se ve, deja la duda escrita. No copies texturas de las fotos.
Antes de editar muéstrame lo que encontraste. Después de mi aprobación,
ajusta solo el elemento elegido en Blender. Muestra el antes y el después
desde la misma posición en la calle y desde arriba. Conserva el resto.
```

Revisa la forma, las alturas, la sombra de los balcones y la separación entre edificios. En una calle, fíjate en los cruces, las entradas, la pendiente y la continuidad de la acera. Una fuente abierta también puede exigir créditos o compartir las adaptaciones con la misma licencia.

## 8. Revisa y envía tu propuesta

```text
Comprueba las fuentes, la geometría, las pruebas y la compilación. Registra
mi nombre público, la tarea, el área, el nivel de detalle, qué hizo cada
agente, su modelo y si sus pesos son abiertos. Actualiza los créditos y
el mapa de contribuciones. Enséñame los archivos que subirías. Excluye
claves, fotos de referencia, cachés y capturas de prueba. Prepara dos
capturas acreditadas del modelo para adjuntarlas a la propuesta.
Detente para que yo revise el resultado.
```

Si estás conforme, dale permiso con un último mensaje.

```text
Sube solo esta rama a mi copia. Usa GitHub CLI para abrir un pull request
en Rolilink/open-pty
hacia main. Escribe «Refs #[número de tarea]». Adjunta las vistas desde
la calle y desde arriba, los enlaces de referencia con créditos, las
pruebas y las dudas pendientes. No cierres la tarea completa ni combines
la propuesta. Dame el enlace para seguir la revisión.
```

El agente puede usar [`gh pr create`](https://cli.github.com/manual/gh_pr_create) después de subir la rama. Si tu copia es un fork, el origen tiene la forma `TU_USUARIO:mi-cuadra`. El agente debe sustituir los campos por los valores reales y preparar la descripción en un archivo local sin credenciales. Por ejemplo, si ya comprobó que está en tu copia y que `origin` apunta a tu cuenta, puede usar estos comandos.

```sh
git push --set-upstream origin mi-cuadra
gh pr create --repo Rolilink/open-pty --base main \
  --head TU_USUARIO:mi-cuadra --title "Mejora la entrada de mi cuadra" \
  --body-file .cache/propuesta.md
```

En el video la cuenta podía crear una rama directamente en el proyecto. Por eso se ve `--head atlas/rio-abajo-oeste` sin prefijo de usuario. En ambos casos el agente debe comprobar que el enlace devuelto muestre tu rama, que las vistas se abran y que la propuesta esté dirigida a `main`. Si ya existe una propuesta para esa rama, actualiza la misma.

Un *pull request* es una propuesta. El equipo puede comentarla y pedir cambios. Si prefieres enviarla a mano, sigue la [guía de GitHub](https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request-from-a-fork).

### Créditos del video

Capturas de GitHub, [GitHub CLI](https://cli.github.com/), [Homebrew](https://formulae.brew.sh/formula/gh), [Blender](https://docs.blender.org/manual/en/latest/getting_started/installing/) y [Mapillary](https://mapillary.github.io/mapillary-js/docs/intro/try/). Sesiones de terminal reales reproducidas con letra grande y tiempos ajustados. El ejemplo de ingreso utiliza una clave ficticia en una carpeta temporal. Los recorridos muestran modelos de Open PTY. Las imágenes de referencia se enlazan en el registro del proyecto.

Datos © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. [Créditos del terreno y la cobertura vegetal](../SOURCES.md). Narración sintética en español latino creada con Sound y música original del proyecto.
