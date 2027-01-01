"""Rebuild the GitHub reading copy of the Open PTY research snapshot.

Use the extracted Open-PTY directory as input. A new destination is required.
This tool never downloads photos or edits the source tables.
"""

# SPDX-License-Identifier: MIT
from pathlib import Path
from collections import Counter
import csv
import hashlib
import io
import json
import sys

GIT = "https://github.com/Rolilink/open-pty"
TAG = "research-2027-01-01"
DOWNLOAD = GIT + "/releases/download/" + TAG + "/"
ZIP = DOWNLOAD + "open-pty-research.zip"
ATLAS = DOWNLOAD + "open-pty-research-atlas.html"
TOP = Path(__file__).resolve().parents[1]
FILES = [
    "objects",
    "blocks",
    "streets",
    "crossings",
    "ramps",
    "transit",
    "shared-edges",
    "public-places",
]
TARGETS = [162753, 5673, 59473, 7993, 631, 1243, 9765, 380]
FOOT = """© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0 · INEC Panamá 2023 y GeoNames · CC BY 4.0
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def contents(file):
    return file.read_text(encoding="utf-8-sig")


def read_json(file):
    return json.loads(contents(file))


def table(path):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    value = (
        "\n".join(line.rstrip() for line in value.splitlines()).rstrip() + "\n"
        if path.suffix in {".md", ".txt"}
        else value
    )
    with path.open("x", encoding="utf-8", newline="") as stream:
        stream.write(value)


def hexdigest(path):
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def locator(ref):
    if not ref:
        return "Por ubicar"
    if ref.startswith("gn"):
        return f"[{ref}](https://www.geonames.org/{ref[2:]}/)"
    kind = {"n": "node", "w": "way", "r": "relation"}[ref[0]]
    return f"[{ref}](https://www.openstreetmap.org/{kind}/{ref[1:]})"


def plain(value):
    return " ".join(value.replace("|", "¦").replace("[", "〔").replace("]", "〕").split())


def github(n):
    return f"[#{n}]({GIT}/issues/{n})"


def section(md, begin, end):
    return md[md.index(begin) : md.index(end, md.index(begin) + 1)].strip()


def action_code(assigned, buildings, checks):
    if checks:
        return "check_roofs"
    if not assigned:
        return "survey_perimeter"
    return "review_frontage" if buildings else "verify_land_use"


def block_sheet(path, roads, references):
    """Add a starting task. A roof detection is evidence to check, never a dwelling."""
    output = io.StringIO(newline="")
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = csv.DictReader(f)
        extra = ["first_task", "perimeter_names", "reviewed_features"]
        writer = csv.DictWriter(output, fieldnames=data.fieldnames + extra, lineterminator="\n")
        writer.writeheader()
        for r in data:
            perimeter = r["perimeter_roads"].split()
            names = sorted({roads[x] for x in perimeter if roads.get(x)})
            text = " / ".join(names)
            if text.lstrip().startswith(("=", "+", "-", "@")):
                text = "'" + text
            assigned = int(r["assigned_objects"])
            buildings = int(r["assigned_buildings"])
            checks = int(r["possible_roofs"])
            task = action_code(assigned, buildings, checks)
            counts[task] += 1
            writer.writerow(
                dict(
                    r,
                    first_task=task,
                    perimeter_names=text,
                    reviewed_features=" ".join(sorted(references.get(r["block"], set()))),
                )
            )
    return output.getvalue(), dict(counts)


def snapshot(base, out, draft=False):
    require(
        base.is_dir() and not out.exists(),
        "Specify the extracted Open-PTY directory and a new output path",
    )
    areas = read_json(TOP / "research/areas.json")["corregimientos"]
    require(len(areas) == 37, "Unexpected district set")
    if not draft:
        manifest = read_json(TOP / "research/snapshot.json")
        require(manifest["datasetTag"] == TAG, "Different research edition")
        require(
            hexdigest(base / "SHA256SUMS.txt") == manifest["kitManifestSha256"],
            "Check the edition of the extracted archive",
        )
        sums = {}
        for line in contents(base / "SHA256SUMS.txt").splitlines():
            sha, name = line.split("  ", 1)
            file = (base / name).resolve()
            require(
                file.is_file()
                and base.resolve() in file.parents
                and (base / name).absolute() == file
                and name not in sums,
                "Invalid archive member",
            )
            require(hexdigest(file) == sha, "Invalid checksum " + name)
            sums[name] = sha
        require(
            set(sums)
            == {
                p.relative_to(base).as_posix()
                for p in base.rglob("*")
                if p.is_file() and p.name != "SHA256SUMS.txt"
            },
            "File list differs",
        )
    maps = {}
    for n in range(132, 176):
        path = f"zones/{n}.png" if n < 139 else f"districts/{n}.webp"
        original = base / "maps" / path
        if draft and not original.is_file():
            continue
        maps[n] = path
        image = out / "maps" / path
        image.parent.mkdir(parents=True, exist_ok=True)
        with image.open("xb") as target:
            target.write(original.read_bytes())

    street_map = base / "maps/street-evidence.png"
    if not draft or street_map.is_file():
        with (out / "maps/street-evidence.png").open("xb") as target:
            target.write(street_map.read_bytes())

    direct = read_json(base / "data/directory.json")
    evidence = read_json(base / "data/review-books.json")
    region = read_json(base / "data/regions.json")["admin"]
    issues = list(table(base / "issues.csv"))
    require(len(issues) == len(direct["rows"]) == 1394, "Incomplete row list")
    ids = {int(s["issue"]) for s in issues if s["issue"]}
    require(draft or len(ids) == 1394, "Issue reconciliation pending")
    output = io.StringIO(newline="")
    cols = "issue parent area epic row name locality census_table occupied_dwellings partial status locator lat lon street_check candidate method conflicts url".split()
    writer = csv.DictWriter(output, fieldnames=cols, lineterminator="\n")
    writer.writeheader()
    info = {}
    for row in issues:
        k = row["row"]
        src = direct["rows"][k]
        n = src["owner"]
        require(str(n) == row["area"] and k not in info, "Place ownership " + k)
        pos = direct["refs"].get(src["anchor"])
        lat, lon = "", ""
        if pos:
            lat = round(8.97 - pos["z"] / 110601, 7)
            lon = round(pos["x"] / 109967 - 79.52, 7)
        road = src.get("roadReview")
        candidate = src.get("spellingCheck", {})
        conflicts = " ".join(candidate.get("duplicates", []))
        rec = dict(
            row,
            lat=lat,
            lon=lon,
            street_check=road[0] if road else "",
            candidate=candidate.get("ref", ""),
            method=candidate.get("reason", ""),
            conflicts=conflicts,
        )
        writer.writerow({k: rec[k] for k in cols})
        info[k] = rec
    put(out / "locations.csv", output.getvalue())
    totals = Counter()
    directories = []
    points = set()
    blocks = set()
    by_zone = Counter()
    roads = {
        r["osm"]: r["name"]
        for area in areas
        for r in table(base / "areas" / str(area["epic"]) / str(area["issue"]) / "streets.csv")
    }
    require(len(roads) == 59473, "Street owners")
    action_counts = Counter()
    for a in areas:
        n = a["issue"]
        z = a["epic"]
        here = out / str(n)
        root = base / "areas" / str(z) / str(n)
        meta = region[str(n)]["totals"]
        local = sorted((v for v in issues if int(v["area"]) == n), key=lambda v: v["row"])
        hits = sum(bool(v["locator"]) for v in local)
        records = [
            v
            for group in evidence["records"].values()
            for v in group
            if v["issue"] == n and v["verdict"] != "pending"
        ]
        photos = sum(len(v["frames"]) for v in records)
        holds = sum(v["verdict"] == "hold" for v in records)
        totals["photos"] += photos
        totals["leads"] += hits
        references = {}
        inspected = {
            ref
            for ref, group in evidence["records"].items()
            if any(v["issue"] == n and v["verdict"] != "pending" and v["frames"] for v in group)
        }
        per = {}
        steps = {}
        for key in FILES:
            src = root / (key + ".csv")
            size = 0
            for r in table(src):
                size += 1
                require(None not in r and None not in r.values(), "Malformed CSV row")
                if key == "objects":
                    require(r["osm"] not in points, "Overlapping owner")
                    require(
                        -81 < float(r["lon"]) < -78 and 8 < float(r["lat"]) < 10,
                        "Position out of bounds",
                    )
                    points.add(r["osm"])
                    if r["osm"] in inspected and r["block"]:
                        references.setdefault(r["block"], set()).add(r["osm"])
                if key == "blocks":
                    require(r["block"] not in blocks, "Duplicate block")
                    blocks.add(r["block"])
                    for street in set(r["perimeter_roads"].split()) & inspected:
                        references.setdefault(r["block"], set()).add(street)
            per[key] = size
            totals[key] += size
            if key == "blocks":
                body, steps = block_sheet(src, roads, references)
                action_counts.update(steps)
            else:
                body = contents(src)
            put(here / src.name, body)
        require(
            per["objects"] == meta["features"] and len(local) == a["barrios"] + a["localities"],
            "Area totals",
        )
        row = dict(
            issue=n,
            epic=z,
            name=a["name"],
            leads=hits,
            places=len(local),
            buildings=meta.get("buildings", 0),
            photos=photos,
            checks=len(records),
            holds=holds,
            steps=steps,
            **per,
        )
        by_zone[z] += len(local)
        directories.append(row)
        breadcrumb = f"[Índice](../README.md) · [Directorio de zonas](../../README.md) · {github(z)} → {github(n)}"
        foot = (
            "\n\n---\n\n"
            + FOOT
            + "\n[Fuentes y licencias](../SOURCES.md) · [Método](../WORKFLOW.md) · [Créditos](../../../credits/)\n"
        )
        overview = contents(root / "README.md")
        b = [
            breadcrumb,
            "",
            "# " + a["name"],
            "",
            overview.splitlines()[4],
            "",
            f"[{per['objects']:,} puntos](objects.csv) · [{per['blocks']:,} manzanas](blocks.csv) · [{per['streets']:,} trazas](streets.csv) · [{photos} fotos enlazadas](VISUAL.md)",
            "",
            f"[Abrir los datos en el atlas]({ATLAS}) · [Descargar las fichas y el relieve]({ZIP})",
            "",
            f"En el atlas busca {chr(96)}#{n}{chr(96)}. En el archivo descomprimido entra en {chr(96)}areas/{z}/{n}/{chr(96)} para ver las fichas por barrio y manzana. Ejecuta las consultas desde la carpeta Open-PTY.",
            "",
            *([f"![Mapa de {a['name']}](../maps/{maps[n]})", ""] if n in maps else []),
            section(overview, "Según el INEC", "## Fichas de barrios"),
            "",
            "## Barrios y lugares poblados",
            "",
            "El identificador y la posición son pistas para comprobar. Las filas sin ubicación se mantienen sin coordenadas. La etiqueta «variante» señala una coincidencia de nombre por comprobar. «Compartida» indica que el mismo lugar figura en más de una fila. Las tareas de calle cercanas orientan la inspección y pueden estar fuera del barrio.",
            "",
            "| Tarea | Nombre | Referencia censal | Pista | Revisión cercana |",
            "| --- | --- | --- | --- | --- |",
        ]
        for x in local:
            k = x["row"]
            p = direct["rows"][k]
            r = info[k]
            name = plain(p["name"]) + (" (parte)" if p["partial"] else "")
            ident = github(x["issue"]) if x["issue"] else "Borrador"
            location = locator(x["locator"])
            if r["candidate"]:
                mark = " · compartida" if r["conflicts"] else " · variante"
                location = locator(r["candidate"]) + mark
            street = r["street_check"]
            check = locator(street) + " · " + str(p["roadReview"][1]) + " m" if street else "—"
            b.append(
                f"| {ident} | {name} | {plain(p['local'])} · {chr(96)}{k}{chr(96)} | {location} | {check} |"
            )
        if n == 150:
            b += [
                "",
                "### Llanos de Curundú",
                "",
                "La fila `b2-2688` del INEC contiene dos variantes del nombre. El contorno [r11719060](https://www.openstreetmap.org/relation/11719060/history/1) contiene 138 geometrías lineales o cerradas con la etiqueta de localidad Llanos de Curundú en el extracto de diciembre. Los dos indicios provienen de OSM. Comprueba la correspondencia del barrio en otra fuente antes de asignarle un perímetro. La cifra no representa viviendas.",
            ]
        b += [
            "",
            section(overview, "## Qué aparece en las etiquetas", "## Archivos de trabajo"),
            "",
            "## Elegir la primera manzana",
            "",
            f"Filtra [blocks.csv](blocks.csv) por `first_task`. Hay {steps.get('check_roofs', 0):,} unidades con posibles cubiertas, {steps.get('survey_perimeter', 0):,} que requieren un recorrido de borde, {steps.get('verify_land_use', 0):,} para revisar el uso de suelo y {steps.get('review_frontage', 0):,} para estudiar los frentes edificados. Consulta el [criterio de cada tarea](../README.md#tareas-por-manzana).",
            "",
            "Usa el identificador completo que comienza con `B` en el atlas. Si la columna `reviewed_features` tiene identificadores, búscalos en [la revisión de imágenes](VISUAL.md) y comprueba qué observación se pudo sostener.",
            "",
            "## Detalle de calle",
            "",
            "[Cruces](crossings.csv) · [Ramales](ramps.csv) · [Transporte](transit.csv) · [Equipos vecinos](shared-edges.csv) · [Directorio público](public-places.csv)",
            "",
            f"Los puntos de referencia se guardan en [objects.csv](objects.csv). Para ver el trazado exacto, los cortes cada 125 m, los contactos entre edificios, los perfiles y los vacíos de cobertura, abre el [paquete completo]({ZIP}).",
            "",
            "Las etiquetas indican qué datos hay. Un campo vacío significa que falta comprobarlo. Cada objeto tiene un responsable, aunque toque más de un corregimiento.",
            foot,
        ]
        put(here / "README.md", "\n".join(b))
        for title in ("VISUAL.md", "GREEN.md"):
            if not (root / title).is_file():
                continue
            body = contents(root / title).split("\n---\n")[0].split("\n", 1)[-1]
            put(here / title, f"[{a['name']}](README.md) · {github(n)}\n" + body + foot)

    require([totals[k] for k in FILES] == TARGETS, "Unexpected table sizes")
    require(sum(bool(r["candidate"]) for r in info.values()) == 52, "Variant inventory")
    require(sum(bool(r["conflicts"]) for r in info.values()) == 5, "Variant conflicts")
    require(
        totals["leads"] == 582 and (draft or totals["photos"] == 1131), "Check leads and photos"
    )
    require(
        sum(action_counts.values()) == 5673
        and action_counts["survey_perimeter"] == 905
        and action_counts["check_roofs"] == 3649,
        "Block coverage",
    )
    result = dict(
        revision=TAG,
        steps=dict(action_counts),
        zones=dict(sorted(by_zone.items())),
        totals=dict(totals),
        districts=directories,
    )
    put(out / "inventory.json", json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    for filename in ("CLAIM.md", "WORKFLOW.md", "SOURCES.md", "parks.csv", "planting.csv"):
        value = contents(base / filename)
        if filename == "WORKFLOW.md":
            value = value.replace("](DATA.md)", "](" + ZIP + ")")
        if filename == "SOURCES.md":
            value = value.replace("](data/plan.sqlite)", "](" + ZIP + ")").replace(
                "](field.py)", "](" + ZIP + ")"
            )
        put(out / filename, value)
    for src in sorted((base / "sources").iterdir()):
        if src.is_file() and src.name in (
            "datasets.json",
            "datasets.csv",
            "project-files.csv",
            "earlier-evidence.csv",
            "reviewed-views.csv",
            "Source-Sans-3-OFL.txt",
            "CDLA-Permissive-2.0.txt",
            "tag-rules.json",
            "level-comparisons.json",
        ):
            put(out / "sources" / src.name, contents(src).rstrip() + "\n")
    b = [
        "[Find your block](../README.md) · " + github(132),
        "",
        "# Investigación por corregimiento",
        "",
        f"[Atlas interactivo]({ATLAS}) · [Paquete de investigación]({ZIP}) · [Barrios y localidades](locations.csv) · [Método](WORKFLOW.md) · [Fuentes](SOURCES.md)",
        "",
        "Elige una fila y abre su plan. Busca el número de la tarea, un nombre o el código de OpenStreetMap en el atlas. Los dos archivos se descargan para trabajar sin conexión. Descomprime el ZIP para consultar los perfiles del terreno y las fichas de calle, barrio y manzana.",
        "",
        "El inventario contiene 1,394 tareas. Hay 582 ubicaciones que se pueden investigar y 812 que necesitan una referencia geográfica. El censo cuenta viviendas ocupadas y la cartografía describe formas. Mantén las dos medidas separadas.",
        "",
        "En 52 de las 812 filas pendientes hay una variante de nombre con un candidato local. Cinco de las 52 comparten una referencia con otra fila. En la tabla de ubicaciones aparecen en las columnas `candidate`, `method` y `conflicts`. Mantén separadas las fases, los homónimos y las filas parciales.",
        "",
        *(
            ["![Cobertura de la investigación y evidencia de alturas](maps/zones/132.png)", ""]
            if 132 in maps
            else []
        ),
        "[Mapa de calles](maps/street-evidence.png) · Comprueba ancho, superficie y carriles. De 38,102 trazas, 30,133 carecen de los tres datos, 5,619 tienen uno, 2,341 tienen dos y nueve tienen los tres.",
        "",
        "## Elegir una tarea",
        "",
        "1. Busca el lugar en [locations.csv](locations.csv). Si faltan las coordenadas, verifica la ubicación antes de asignar edificios.",
        "2. Abre la ficha del corregimiento. Sigue las referencias de calle, identifica los edificios que comparten base y comprueba el relieve en ambos extremos.",
        "3. Acota una manzana, una intersección o una fachada. Indica el código en la tarea del barrio y usa la [plantilla de entrega](CLAIM.md).",
        "",
        "Los puntos son referencias de trabajo. Una toma de calle confirma solo lo que se ve en esa dirección y fecha. Las notas en inglés conservan la observación y la crítica independiente. Las cifras miden el inventario investigado. El estado del modelo aparece por separado.",
        "",
    ]
    for z in sorted(by_zone):
        group = [a for a in directories if a["epic"] == z]
        zone = {
            133: "Panamá Centro",
            134: "Casco Antiguo",
            135: "Canal y Oeste",
            136: "Panamá Este",
            137: "San Miguelito",
            138: "Panamá Norte",
        }[z]
        b += [
            f"## {zone} · {github(z)}",
            "",
            *([f"[Mapa de {zone}](maps/{maps[z]})"] if z in maps else []),
            "",
            "| Corregimiento | Tarea | Con pista / total | Puntos | Edificios | Manzanas | Fotos |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for a in group:
            n = a["issue"]
            b.append(
                f"| [{a['name']}]({n}/) | {github(n)} | {a['leads']} / {a['places']} | [{a['objects']:,}]({n}/objects.csv) | {a['buildings']:,} | [{a['blocks']:,}]({n}/blocks.csv) | [{a['photos']}]({n}/VISUAL.md) |"
            )
        b += [""]
    b += [
        "## Tareas por manzana",
        "",
        "Abre la tabla `blocks.csv` de un corregimiento. Filtra por `first_task` y pega el código completo de la manzana en el atlas. Las calles de borde con nombre figuran en `perimeter_names`. Los identificadores en `reviewed_features` enlazan por código con una observación de un objeto asignado o de una vía de borde. La foto puede mostrar solo una parte de la vía.",
        "",
        "| Primera tarea | Unidades | Qué hacer |",
        "| --- | ---: | --- |",
        f"| `check_roofs` | {action_counts['check_roofs']:,} | Contrasta las detecciones automáticas con los contornos y dos tomas fechadas. Descarta anexos y duplicados antes de dibujar. |",
        f"| `survey_perimeter` | {action_counts['survey_perimeter']:,} | Sin elementos asignados ni cubiertas pendientes. Recorre las esquinas, comprueba terreno y accesos y evita suponer que es un lote vacío. |",
        f"| `verify_land_use` | {action_counts['verify_land_use']:,} | Hay objetos asignados, sin edificios principales. Verifica el uso de suelo y los accesos. |",
        f"| `review_frontage` | {action_counts['review_frontage']:,} | Contrasta las plantas bajas, medianeras, podios y desniveles de los edificios asignados. |",
        "",
        "Por ejemplo, busca `B16d3c0f5d4dd` para investigar 15 posibles cubiertas o `Bfc145020f368` para comenzar por un recorrido del perímetro. De las 3,280 manzanas sin elementos asignados, 2,375 tienen posibles cubiertas. Las demás necesitan inspección. Una detección puede corresponder a parte de una estructura, un objeto desmontado o un error.",
        "",
        "**Formas estrechas e irregulares.** La columna `strip_check` marca 753 unidades en las que conviene comprobar primero si se trata de una mediana, isleta, canal o sendero. La señal se activa si P² ≥ 25A y 2A/P ≤ 12 m. P es el perímetro en metros y A el área en metros cuadrados. Es una regla de inspección geométrica. No permite asignar un uso ni medir el ancho real de una vía.",
        "",
        "## Cómo leer las tablas",
        "",
        "En cada carpeta, abre la tabla de objetos y busca el identificador OSM o el código de manzana. Las coordenadas usan WGS84, en grados decimales. Las cotas se expresan en metros. Se conservan los negativos y los campos en blanco. Consulta las [reglas de etiquetas](sources/tag-rules.json) y el [recuento por distrito](inventory.json).",
        "",
        "| Archivo | Qué comprobar |",
        "| --- | --- |",
        "| `objects.csv` | Versión de OSM, referencia geográfica, etiquetas, evidencia de altura, calle próxima y estado del modelo. El punto de referencia puede quedar lejos del acceso. |",
        "| `blocks.csv` | Vías de borde, objetos asignados y posibles cubiertas. Son unidades propuestas, sin función catastral. |",
        "| `streets.csv` | Sentido, extremos, tipo de vía y longitud. Incluye recorridos sin nombre y conserva el identificador original. |",
        "| `crossings.csv` y `ramps.csv` | Dos geometrías que se cruzan pueden tener cotas distintas. Revisa el nodo común y las aproximaciones al enlace. |",
        "| `shared-edges.csv` | Tareas entre equipos vecinos. Identifica la misma pieza por su código antes de contar o editar. |",
        "| `transit.csv` y `public-places.csv` | Paradas, referencias a pie y comparaciones con registros de distintas fechas. Verifica el servicio actual. |",
        "",
        "La superficie de Copernicus incluye edificios y vegetación. El terreno de escena es una estimación antes de los ajustes locales. Faltan muestras de escena al norte de Caimitillo. Mantén esos vacíos abiertos.",
        "",
        "Consulta [SOURCES.md](SOURCES.md) para conservar los avisos de elevación, cobertura y fuentes públicas. Los créditos de imagen se consultan en [vistas del estudio](sources/reviewed-views.csv) y [referencias previas](sources/earlier-evidence.csv).",
        "",
        FOOT,
    ]
    b += [
        "La síntesis integra mediciones automáticas, revisión de tomas fechadas y control de calidad con agentes de OpenAI. Los grupos de GPT-6.2 Sol prepararon las notas por corregimiento, los controles de acera y las comparaciones locales. GPT-6.3 Astra realizó la revisión independiente de las fichas principales y los casos de borde. Los veredictos de alcance limitado describen una parte de la vista. Las observaciones en espera indican qué falta comprobar. Estos registros describen la investigación y no adjudican la autoría de los modelos anteriores.",
        "",
        "[Reutilización](../../LICENSING.md) · [Créditos de las contribuciones](../../credits/) · [Versión de los datos](../snapshot.json)",
    ]
    put(out / "README.md", "\n".join(b))
    print("Built", out, len(directories), "districts", dict(totals))


if __name__ == "__main__":
    require(len(sys.argv) in (3, 4), "python3 scripts/field_index.py Open-PTY new-folder")
    snapshot(Path(sys.argv[1]), Path(sys.argv[2]), "--draft" in sys.argv[3:])
