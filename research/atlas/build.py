"""Build an offline atlas with the checked public data and this checkout's UI.

The versioned HTML is a convenient data container. This script does not execute
it. Only pinned data, fonts and the inert manifest are reused. No network is used.
"""

# SPDX-License-Identifier: MIT
import base64
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
MODULES = ("base", "map", "sheets", "details", "tools", "app")
PACKET = re.compile(
    r'<script type="application/octet-stream" id="p-([a-z0-9_-]+)">([a-zA-Z0-9+/=]+)</script>\n'
)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


def render(path, expected):
    src = path.read_bytes()
    check(hashlib.sha256(src).hexdigest() == expected, "Check the snapshot hash and edition")
    page = src.decode("utf-8")
    meta = re.findall(r'<script type="application/json" id="manifest">([^<]+)</script>', page)
    check(len(meta) == 1, "Missing or duplicate atlas manifest")
    cfg = json.loads(meta[0])
    check(
        cfg["release"] and not cfg["embeddedPhotos"] and cfg["approved"] == 1394,
        "Public snapshot required",
    )
    fonts = re.findall(r"data:font/ttf;base64,([a-zA-Z0-9+/=]+)", page)
    check(len(fonts) == 2, "Expected the two Source Sans 3 fonts")
    blobs = []
    known = set()
    for m in PACKET.finditer(page):
        key = m.group(1)
        check(key not in known and not re.fullmatch(r"photo[0-9]+", key), "Unexpected payload")
        known.add(key)
        base64.b64decode(m.group(2), validate=True)
        blobs.append(m.group())
    check(
        len(blobs) == cfg["packets"] and {"directory", "evidence", "licenses", "main"} <= known,
        "Incomplete payload",
    )
    style = read("atlas.css").replace("FONTREG", fonts[0]).replace("FONTBOLD", fonts[1])
    app = "\n\n".join(read("atlas-" + k + ".js") for k in MODULES)
    check("</script" not in app.lower(), "Script element closed early")
    shell = read("atlas.html")
    for marker, value in [
        ("/*STYLE*/", style),
        ("/*MANIFEST*/", meta[0]),
        ("/*APP*/", app),
        ("<!--PACKETS-->", "".join(blobs)),
    ]:
        check(shell.count(marker) == 1, "Missing shell marker " + marker)
        shell = shell.replace(marker, value)
    return shell.encode("utf-8")


if __name__ == "__main__":
    check(len(sys.argv) == 3, "python3 build.py open-pty-research-atlas.html output.html")
    edition = json.loads(read("../snapshot.json"))
    atlas = render(Path(sys.argv[1]), edition["files"]["open-pty-research-atlas.html"]["sha256"])
    with Path(sys.argv[2]).open("xb") as file:
        file.write(atlas)
    print("Built", len(atlas), "bytes", hashlib.sha256(atlas).hexdigest())
