"""Contraloría General de la República · projected OSM footprint and original, editable detail."""
# SPDX-License-Identifier: CC0-1.0
from waterfront_kit import Waterfront


def frontage(tower):
    tower.street()
    tower.public_office()


def build():
    tower = Waterfront(__file__)
    tower.setup()
    tower.structure()
    tower.facade()
    frontage(tower)
    tower.plant()
    tower.finish()


if __name__ == '__main__':
    build()
