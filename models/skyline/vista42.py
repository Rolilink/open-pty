"""P.H. Bella Vista · Calle 42 · projected OSM footprint and original, editable detail."""
# SPDX-License-Identifier: CC0-1.0
from balboa_kit import Tower


def frontage(tower):
    tower.street(bank=False)


def build():
    tower = Tower(__file__)
    tower.setup()
    tower.structure()
    tower.facade()
    frontage(tower)
    tower.plant()
    tower.finish()


if __name__ == '__main__':
    build()
