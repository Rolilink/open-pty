"""Install the owner's Mapillary client token without putting it in a command."""
# SPDX-License-Identifier: CC0-1.0
import getpass
import os
from pathlib import Path
import re
import sys
import warnings


def configure(home, prompt, display=print):
    if os.environ.get("MAPILLARY_ACCESS_TOKEN", "").strip():
        display("Ya hay una clave en el entorno. No se hizo ningún cambio.")
        return 0
    parent = Path(home) / ".config"
    folder = parent / "open-pty"
    target = folder / "mapillary.token"
    if parent.is_symlink() or folder.is_symlink() or target.is_symlink():
        display("La ruta contiene un enlace. No se hizo ningún cambio.")
        return 1
    if target.exists():
        display("Ya existe una clave local. Se conservó sin leerla ni reemplazarla.")
        return 0
    if os.name != "posix":
        display("Esta guía usa Mac o Linux. En Windows usa una terminal personal de WSL.")
        return 1
    # Fail closed if the terminal cannot suppress echo. A script console,
    # remote chat, log or agent tool is not a place to enter credentials.
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        value = prompt("Pega tu Client Access Token y pulsa Enter. No se verá al pegarlo. ").strip()
    if not re.fullmatch(r"MLY\|[0-9]+\|[A-Za-z0-9_-]+", value):
        display("Formato incorrecto. Busca Client Access Token en Mapillary. No se guardó nada.")
        return 1
    parent.mkdir(mode=0o700, exist_ok=True)
    folder.mkdir(mode=0o700, exist_ok=True)
    status = folder.stat()
    if status.st_uid != os.getuid() or status.st_mode & 0o022:
        display("Otra cuenta podría modificar la carpeta. Usa una carpeta personal protegida.")
        return 1
    # Exclusive creation also protects a token created after the check above.
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(value.encode("ascii") + b"\n")
    except (OSError, KeyboardInterrupt):
        target.unlink(missing_ok=True)
        raise
    display("Clave guardada en tu perfil, fuera del proyecto. Ahora comprueba la búsqueda.")
    return 0


def main():
    if len(sys.argv) != 1 or not sys.stdin.isatty() or not sys.stderr.isatty():
        print("Abre tu propia Terminal. Ejecuta el programa sin argumentos ni redirecciones.")
        return 1
    try:
        return configure(Path.home(), getpass.getpass)
    except (EOFError, KeyboardInterrupt, OSError, getpass.GetPassWarning):
        print("\nSe canceló la configuración. Revisa el acceso a tu carpeta personal.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
