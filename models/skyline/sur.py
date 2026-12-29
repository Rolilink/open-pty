"""Load the Calidonia south building plans into the shared Avenida Balboa writer.

The building sites use the metric frames in sur.plan.json.
OpenStreetMap contributors, ODbL 1.0. See sur.md and the individual registers.
"""
import json
from balboa import ROOT, SITES, Part, ring, build, wall, outward, mix, edges

_parcels = json.loads((ROOT / "sur.plan.json").read_text(encoding="utf-8"))["sites"]
assert set(SITES).isdisjoint(_parcels)
SITES.update(_parcels)
