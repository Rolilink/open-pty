"""Shared Blender loader for the Marañón blocks in Calidonia.

Plans derive from © OpenStreetMap contributors, ODbL 1.0.
See maranon.md and the site source registers for details.
"""
import json
from os import getenv
from pathlib import Path
from balboa import ROOT, SITES, Part, ring, build as _build, wall, outward, mix, edges

_parcels = json.loads((ROOT / "maranon.plan.json").read_text(encoding="utf-8"))["sites"]
assert set(SITES).isdisjoint(_parcels)
SITES.update(_parcels)


def build(site, palette, collections, model):
    local = ROOT.parents[1]/".cache/PAUSE"
    for pause in (local, Path(getenv("OPEN_PTY_PAUSE", local))):
        if pause.exists() or pause.is_symlink():
            raise SystemExit("Project pause")
    _build(site, palette, collections, model)
