"""Build provisional city and Canal districts one at a time with Blender."""
# SPDX-License-Identifier: GPL-3.0-or-later
import json
import subprocess
from argparse import ArgumentParser
from math import dist

from centro_blender import ROOT, check, run
from casco_fronts import Casco
from pacific_fronts import Pacific
from port_fronts import PortFront
from balboa_fronts import BalboaFront
from chorrillo_fronts import ChorrilloFront

BUILDERS = {
    "san-felipe": Casco, "santa-ana": Casco,
    "saber": Pacific, "santa-maria": Pacific,
    "perico-flamenco": PortFront, "amador-sur": PortFront, "riberas": PortFront,
    "balboa-puerto": BalboaFront, "gamboa-sur": BalboaFront,
    "el-chorrillo": ChorrilloFront,
}


def fit_entries(area, kind):
    """Keep the roof profile level, fitting its datum at the main entrance.

    The perimeter pass still supplies the buried toe and an uphill limit.
    Only the six provisional Canal passes use this rule. Doors describe the
    generated geometry. A clear threshold here does not prove site access.
    """
    group = "blocks/" + area
    plan = json.loads((ROOT / f".cache/{group}-plan.json").read_text())
    data = {}
    for ref, row in plan["buildings"].items():
        check()
        if row["model"] or ref in plan["nested"]:
            continue
        model = kind(ref, row)
        model.build()
        doors = []
        for slot, face in zip(model.faces_meta, model.faces):
            if slot != 6:
                continue
            points = [model.vertices[i] for i in face]
            sill = min(p[2] for p in points)
            lintel = max(p[2] for p in points)
            if sill > .15 or lintel < 1.7:
                continue
            ends = [(model.x+x, model.z-z) for x, z, y in points if y == sill]
            if len(ends) == 2 and dist(*ends) >= .6:
                doors.append([*ends, sill, lintel])
        if doors:
            # Include both sides of the low sill and its apron. The
            # generator shares these vertices across jambs and returns.
            sills = [[i, model.x+x, model.z-z]
                     for i, (x, z, y) in enumerate(model.vertices) if y == .05]
            data[ref] = [doors, sills]

    command = ["node", "scripts/canal_entries.mjs", area]
    response = subprocess.run(command, cwd=ROOT, input=json.dumps(data),
                              text=True, stdout=subprocess.PIPE, check=True)
    levels = json.loads(response.stdout)
    if levels.keys() != data.keys():
        raise ValueError("Incomplete entrance grade results")

    class Fitted(kind):
        def build(self):
            result = super().build()
            for i, y in levels.get(self.ref, (None, []))[1]:
                x, z, old = self.vertices[i]
                if old != .05 or not y:
                    raise ValueError((self.ref, "stale sill"))
                self.vertices[i] = x, z, y
            return result

        def bake(self, ground, toe):
            datum, _ = levels.get(self.ref, (ground, []))
            return super().bake(datum, toe)

    return Fitted


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("area", choices=BUILDERS)
    parser.add_argument("--write", action="store_true", help="Write the public tiles and local ledger")
    parser.add_argument("--save", action="store_true", help="Save and reopen editable local tiles")
    args = parser.parse_args()
    builder = BUILDERS[args.area]
    if builder in (PortFront, BalboaFront, ChorrilloFront):
        builder = fit_entries(args.area, builder)
    run(args.write, args.save, "blocks/" + args.area, builder)
