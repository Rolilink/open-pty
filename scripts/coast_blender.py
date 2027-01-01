"""Build the four provisional coastal districts one at a time with Blender."""
# SPDX-License-Identifier: GPL-3.0-or-later
from argparse import ArgumentParser

from centro_blender import run
from casco_fronts import Casco
from pacific_fronts import Pacific

BUILDERS = {"san-felipe": Casco, "santa-ana": Casco, "saber": Pacific, "santa-maria": Pacific}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("area", choices=BUILDERS)
    parser.add_argument("--write", action="store_true", help="Write the public tiles and local ledger")
    parser.add_argument("--save", action="store_true", help="Save and reopen editable local tiles")
    args = parser.parse_args()
    run(args.write, args.save, "blocks/" + args.area, BUILDERS[args.area])
