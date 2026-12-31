# Aporta una cuadra de Panamá con tu agente

Puedes ayudar aunque nunca hayas programado ni abierto Blender. Un agente es un asistente que, con tu permiso, puede trabajar en una carpeta de tu computadora. Tú eliges el lugar y revisas el resultado. El video usa una computadora Mac como ejemplo. También hay indicaciones para Linux y Windows con WSL.

**[Ver el video en español](https://github.com/user-attachments/assets/84f88de3-4ff3-446b-8ec7-52cc04676dbd)** · [Elegir una tarea](https://github.com/Rolilink/open-pty/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22) · [Leer las reglas del proyecto](../AGENTS.md)

El video dura 3 min 59 s. Ve a **1:11** para Blender, **1:34** para Mapillary, **2:06** para guardar la clave y **3:18** para enviar la propuesta.

## 1. Elige un lugar pequeño

Abre **Issues** en [Open PTY](https://github.com/Rolilink/open-pty). Busca una zona que conozcas. Lee los comentarios y las propuestas relacionadas para no duplicar el trabajo. En el video usamos la [tarea 20 de Betania y El Dorado](https://github.com/Rolilink/open-pty/issues/20) como ejemplo. El arco de San Antonio de Padua ya se corrigió.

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
Descarga mi copia en esta carpeta, lee AGENTS.md, CONTRIBUTING.md,
SOURCES.md y .agents/skills/map-open-pty/SKILL.md.
Crea una rama separada. Explícame en español qué necesitas instalar
y pide permiso antes de hacerlo. Comprueba el proyecto localmente.
Dedica como máximo diez minutos o [mi límite menor]. Si no alcanza,
dime qué quedó pendiente. No publiques ni uses otros agentes.
Nunca pidas mis contraseñas ni claves. No abras archivos de credenciales.
```

El agente puede preparar las herramientas si tiene acceso a tu equipo. Si un programa pide que inicies sesión, hazlo en su propia ventana. Revisa el nombre del programa y los permisos antes de aceptar.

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
2. Si ya tienes una aplicación, ábrela. Si no, elige **Register Application**. Pon un nombre reconocible, como *Mi revisión de Betania*, y describe el uso real, por ejemplo *Consultar imágenes públicas para revisar una cuadra de Panamá en 3D*. Completa los campos que te pida el formulario. No necesitas publicar fotos.
3. **Deja de compartir y grabar tu pantalla.** Abre la ficha de tu aplicación. Localiza **Client Access Token**. Espera el aviso del siguiente paso para copiarlo. El identificador y el secreto de la aplicación son campos distintos. La [guía de Mapillary](https://mapillary.github.io/mapillary-js/docs/intro/try/) explica dónde obtener la clave.

## 6. Guarda la clave tú mismo

**Pausa cualquier grabación y deja de compartir pantalla.** No pegues la clave en el chat, una instrucción del agente, un comentario, un archivo del repositorio o una captura. El agente solo necesita decirte cómo abrir una terminal personal en la carpeta que contiene `README.md` y `scripts`.

En Mac, abre Finder, busca la carpeta del proyecto, haz clic en ella con el botón derecho y elige **Nueva ventana de Terminal en la carpeta** en Servicios. En Linux puedes usar **Abrir en una terminal** en tu gestor de archivos. Si no encuentras la opción, pide instrucciones para tu equipo. Ejecuta esta línea personalmente sin agregar nada al final. En Windows, el ejemplo requiere [WSL](https://learn.microsoft.com/es-es/windows/wsl/), la misma carpeta de trabajo y el mismo usuario que usarás para ejecutar el proyecto.

```sh
python3 scripts/configurar_mapillary.py
```

Espera el aviso. Vuelve a Mapillary, copia el **Client Access Token** en privado, regresa a la terminal y pega la clave **una sola vez**. Pulsa **Enter**. No aparecen letras ni puntos. El programa guarda el valor en tu perfil con acceso solo para tu usuario, en `~/.config/open-pty/mapillary.token`. Es un archivo local de texto con permisos restringidos, no una caja fuerte cifrada. Si detecta una clave existente o una variable configurada, las conserva. Copia un texto sin importancia para sustituir el contenido actual del portapapeles. Si usas un historial del portapapeles, borra también esa entrada.

Si no aparece el aviso, no pegues la clave. Comprueba que abriste tu propia terminal, fuera del chat, en la carpeta correcta. Si se publicó una clave por error, revócala en Mapillary y genera una nueva. Consulta la [configuración de Mapillary](../MAPILLARY.md#setup) para otras opciones.

## 7. Comprueba las fotos y el modelo

Vuelve al agente. Para probar el ejemplo del video, copia este mensaje.

```text
Usa el buscador aprobado en MAPILLARY.md. Comprueba la foto pública
490921025388687 cerca de 9.0218964, -79.5192341, con radio de 65 metros.
La herramienta puede usar su configuración local. No leas ni muestres
la clave. Dime si coincide el identificador de la imagen y muéstrame
el enlace público. Distingue una foto encontrada de una foto revisada.
```

[Ver el punto del ejemplo](https://www.mapillary.com/app/?pKey=490921025388687). Una foto antigua puede mostrar una etapa diferente. Si no aparece o hay un error, anota la duda. Un error aislado no demuestra que falten fotos o que la clave sea inválida.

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
Sube solo esta rama a mi copia y abre un pull request en Rolilink/open-pty
hacia main. Escribe «Refs #[número de tarea]». Adjunta las vistas desde
la calle y desde arriba, los enlaces de referencia con créditos, las
pruebas y las dudas pendientes. No cierres la tarea completa ni combines
la propuesta. Dame el enlace para seguir la revisión.
```

Un *pull request* es una propuesta. El equipo puede comentarla y pedir cambios. Si prefieres enviarla a mano, sigue la [guía de GitHub](https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request-from-a-fork).

### Créditos del video

Las pantallas de registro son ilustraciones. El recorrido muestra modelos reales de Open PTY y no reproduce las fotografías de referencia. Datos © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. [Terreno y cobertura vegetal](../SOURCES.md). Voz sintética local [Daniela, Piper](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_AR/daniela/high/MODEL_CARD), modelo entrenado por larcanio con [OpenSLR 61](https://www.openslr.org/61/), © 2018, 2019 Google, Inc., [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Música instrumental original del proyecto.
