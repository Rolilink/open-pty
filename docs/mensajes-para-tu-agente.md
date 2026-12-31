# Mi primera cuadra en Open PTY

Abre [Open PTY](https://github.com/Rolilink/open-pty) y [elige una tarea](https://github.com/Rolilink/open-pty/issues). En GitHub, **Fork** crea una copia en tu cuenta. Usa tus enlaces reales en lugar de los corchetes. Si ya tienes una copia, conserva tu trabajo.

## 1. Preparar

```text
Quiero contribuir a Rolilink/open-pty desde mi copia [enlace de tu fork].
La tarea es [enlace del issue]. El lugar es [cuadra, edificio y entrada].
Revisa únicamente [cambio concreto]. Habla conmigo en español.
Dedica como máximo [10 minutos] a esta primera revisión y dime qué falta.
Comprueba qué tengo instalado. Propón solo lo que falte para mi sistema,
incluidos Git y GitHub CLI. Antes de instalar algo dime para qué sirve,
cuánto espacio requiere y espera mi permiso.
Pídeme iniciar sesión en GitHub en privado si es necesario. Verifica
la conexión sin imprimir mi cuenta, contraseñas, claves ni códigos.
Descarga mi copia, o reutilízala sin sobrescribir mi trabajo. Lee
AGENTS.md, CONTRIBUTING.md, SOURCES.md y .agents/skills/map-open-pty/SKILL.md.
Actualiza la base sin descartar cambios, crea una rama para la tarea
y prepara el entorno de Blender que indica el proyecto. Verifica el motor.
Prepara el buscador de fotos siguiendo MAPILLARY.md. Dime cuándo abrir
mi propia terminal en la carpeta del proyecto para configurar Mapillary.
Nunca leas archivos de credenciales ni me pidas una clave en el chat.
No edites el mapa ni publiques nada todavía.
```

## 2. Autorizar en privado

En tu propia terminal, si hace falta, conecta GitHub con `gh auth login --web`. Revisa la cuenta, la dirección y los permisos. Para las fotos de calle, crea tu acceso en el [panel de Mapillary](https://www.mapillary.com/dashboard/developers). En tu aplicación, busca **Access Token**. Oculta esa ventana si compartes pantalla. En la carpeta del proyecto ejecuta `python3 scripts/configurar_mapillary.py`. Espera el aviso, elige **View → Copy** en Mapillary y pega el valor solo en la terminal. Pulsa Enter. Limpia el portapapeles y su historial.

## 3. Revisar las referencias

```text
Usa las herramientas automáticas del proyecto. Comprueba el contorno
y la versión en OpenStreetMap. Muéstrame varios ángulos de Mapillary
y las referencias abiertas disponibles de Wikimedia Commons.
Registra enlaces, autores, fechas, licencias y qué se ve en cada vista.
Separa lo comprobado de las estimaciones. No copies fotos como texturas.
Si falla una búsqueda, informa del error sin revelar claves.
Enséñame qué cambiarías y espera mi aprobación.
```

## 4. Modelar

```text
Apruebo [detalle]. Trabaja solo en esa rama y respeta [mi límite].
Modela el relieve en Blender. Mantén la planta, partes, alturas comprobadas
y accesos. Muéstrame el antes y el después desde las mismas cámaras
a nivel de calle y desde arriba. Ejecuta las pruebas, comprueba la
compilación y las exportaciones. Registra el modelo del agente, su aporte,
si usa pesos abiertos, el nivel de detalle y mi nombre público [nombre].
Actualiza el mapa de contribuciones y los créditos. Muéstrame qué
archivos subirías. No incluyas claves, fotos descargadas, cachés ni
capturas temporales. Detente antes de subir archivos.
```

## 5. Publicar solo después de revisar

```text
Apruebo estos cambios. Sube únicamente la rama revisada a mi copia.
Usa GitHub CLI para abrir un pull request en Rolilink/open-pty hacia main.
Incluye Refs #[número de tarea], los enlaces con créditos, las pruebas,
las dudas y las vistas acreditadas desde la calle y desde arriba.
Comprueba la rama, el destino, los adjuntos y el enlace. Devuélveme
la dirección del pull request. Deja la tarea abierta. No hagas merge.
```

[Guía completa](https://github.com/Rolilink/open-pty/blob/main/docs/primer-aporte.md) · [Ejemplo real de Río Abajo](https://github.com/Rolilink/open-pty/pull/122)
