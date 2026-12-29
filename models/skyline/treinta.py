"""Shared Blender loader for the Calle 30 and Calle 31 Este block.

The projected building outlines in treinta.plan.json derive from
© OpenStreetMap contributors, ODbL 1.0. See treinta.md and the site registers.
"""
import json
from os import getenv
from pathlib import Path
from balboa import ROOT, SITES, Part, ring, build as _build, wall, outward, mix, edges

_parcels = json.loads((ROOT / "treinta.plan.json").read_text(encoding="utf-8"))["sites"]
assert set(SITES).isdisjoint(_parcels)
SITES.update(_parcels)


def build(site, palette, collections, model):
    local = ROOT.parents[1]/".cache/PAUSE"
    for pause in (local, Path(getenv("OPEN_PTY_PAUSE", local))):
        if pause.exists() or pause.is_symlink():
            raise SystemExit("Project pause")
    _build(site, palette, collections, model)
