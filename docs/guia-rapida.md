# Tu barrio en 3D con un agente

**[Ver el video en español · 2 min 13 s](https://github.com/user-attachments/assets/ba1eb15a-6f32-46e2-b7b1-063add13ae1f)** · [Buscar mi barrio](../research/) · [Guía completa](primer-aporte.md)

Tú eliges el lugar y decides qué se publica. El agente prepara las herramientas, modela y te muestra un recorrido. Cambia lo que está entre corchetes antes de copiar los mensajes.

[Elige el nivel de detalle de tu zona](estrategia.md). Si no tienes un barrio en mente, empieza por el Canal o la Calzada de Amador.

## 0:05 · Instala un agente y prepara el proyecto

Instala [Codex](https://developers.openai.com/codex/app/) o [Claude Code](https://code.claude.com/docs/es/quickstart), inicia sesión y abre una carpeta vacía. Necesitas una cuenta de GitHub. Pega este primer mensaje en el chat.

```text
Quiero ayudar a https://github.com/Rolilink/open-pty.
Prepara mi copia en GitHub y descárgala en esta carpeta.
Lee las instrucciones del proyecto. Con mi permiso, instala lo que falte
de Git, GitHub CLI, Blender, Node.js y Python. Ayúdame a iniciar sesión
en GitHub desde el navegador. Comprueba que el proyecto funciona.
Abre una terminal personal en la carpeta de Open PTY para configurar
Mapillary. Yo pegaré la clave en privado. No la leas ni la muestres.
```

## 0:35 · Conecta Mapillary para consultar fotos de calle

1. Entra en [Mapillary → Developers](https://www.mapillary.com/dashboard/developers). Si ya tienes una aplicación, ve al paso 3.
2. Pulsa **Register application**. En **Application name** prueba con *Mi cuadra en Panamá*. En **Description** escribe el propósito real, por ejemplo *Consultar fotos de calles para modelar mi barrio en Open PTY*. Completa tus datos. Para esta consulta, marca solo **READ** y pulsa **Register**.
3. Localiza tu aplicación. En la columna **Access Token**, elige **View** y luego **Copy**. La [documentación de Mapillary](https://mapillary.github.io/mapillary-js/docs/intro/try/) llama a esta clave **Client Access Token**. Ejemplo ficticio abreviado `MLY | 123… | ••••`. **View puede mostrar la clave completa.** Si estás compartiendo pantalla, oculta esa ventana antes de pulsarlo. Mantén la clave fuera del chat.
4. En tu propia terminal, dentro de la carpeta de Open PTY, ejecuta esta línea. El video usa una Mac. En Windows, usa [WSL](https://learn.microsoft.com/es-es/windows/wsl/install).

```sh
python3 scripts/configurar_mapillary.py
```

Espera el aviso del programa. Pega tu clave y pulsa **Enter**. Es normal que no aparezcan caracteres al pegar. La herramienta guarda la clave en tu perfil local, fuera de Git. Si el programa se cierra sin solicitar la clave, vuelve al agente sin pegarla.

## 1:16 · Elige una tarea y pide un video

En el [directorio](../research/), elige el corregimiento. Abre **Sub-issues** y copia el enlace de tu barrio. En Juan Díaz, entra primero en la localidad. Vuelve al agente. Describe algo que puedas reconocer a simple vista, como la entrada, los balcones o la acera de una esquina.

```text
Quiero trabajar en [enlace de la tarea]. Mejora [lugar y detalles].
Verifica que siga pendiente. Trabaja en una rama nueva de mi copia.
Sigue docs/estrategia.md. Recorre la acera desde el cruce hasta la entrada.
Comprueba escalones, rampas, árboles, materiales y cambios de altura.
Revisa OpenStreetMap y varias fotos de Mapillary. Respeta las licencias
y las reglas de Open PTY. Registra fuentes, créditos, agente y modelo.
Actualiza el mapa de aportes y ejecuta las pruebas del proyecto.
Muéstrame un video desde la calle y desde arriba. Dime qué estimaste.
Espera mi aprobación antes de publicar la rama y abrir el pull request.
```

**¿Quieres encargar una zona completa?** Añade esta frase al mensaje anterior.

> Trabaja en [zona y límites], cuadra por cuadra, durante un máximo de [60 minutos] o hasta [mi límite de uso], lo que ocurra primero. En [punto de revisión], evalúa cuánto falta. Si queda poco tiempo, marca como preliminar lo que tenga detalles aproximados. Prepara una tarea de seguimiento con los edificios y tramos pendientes. Al terminar, dame un solo video de toda la zona y la lista de lo que falta. Espera mi aprobación.

## 1:52 · Revisa y aprueba

Si algo se ve raro, pídele un cambio concreto y otro recorrido. Por ejemplo, «Falta el arco de la entrada. Compáralo con las fotos y vuelve a mostrarme esa esquina». Cuando estés de acuerdo, envía este mensaje.

```text
Apruebo los cambios que vi. Publica la rama de mi copia y usa GitHub CLI
para abrir un pull request en Rolilink/open-pty. Relaciona la tarea,
adjunta el recorrido e incluye las fuentes y las pruebas. Revisa que
no haya claves ni archivos temporales. Pásame el enlace para seguirlo.
```

Para preparar una tarea, [descarga el atlas de barrios](https://github.com/Rolilink/open-pty/releases/download/research-2027-01-01/open-pty-research-atlas.html) o abre el [directorio por corregimiento](../research/field/). Busca el número de la tarea y pídele a tu agente que compruebe los puntos, las fotos y las dudas del lugar antes de crear el modelo.

Al enviar tu aporte, indica qué hiciste y quién lo creó. Consulta las [licencias del proyecto](../LICENSING.md). El código general usa MIT, los scripts que llaman a la API de Blender usan GPL-3.0-o-posterior y los modelos originales y las guías usan CC BY 4.0. Conserva las licencias previas y los créditos de los datos y las imágenes.

Un pull request es una propuesta que el equipo puede revisar. El video muestra un ejemplo ya entregado, la [tarea de Río Abajo](https://github.com/Rolilink/open-pty/issues/21) y [Terrano Plaza en el PR 122](https://github.com/Rolilink/open-pty/pull/122). Elige una mejora pendiente para tu propio aporte.
