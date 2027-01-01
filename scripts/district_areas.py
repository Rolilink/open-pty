"""Stable issue partitions for San Miguelito and Panamá Norte.

Use the rounded building geometry already owned by the city mesh. Resolve a
boundary tie once, in issue code order. A study area is not a source of streets
or buildings. The loaded city rectangle clips the far north of Caimitillo.
"""
# SPDX-License-Identifier: CC0-1.0
from shapely import STRtree

RELATIONS = {
    "amelia": {8389112: "Victoriano Lorenzo", 8389284: "Mateo Iturralde", 11482516: "Amelia Denis de Icaza"},  # S1
    "zaita": {11480386: "Las Cumbres"},  # N1
    "samaria": {10583752: "Belisario Frías", 11482888: "Belisario Porras"},  # S2
    "gonzalillo": {11403433: "Ernesto Córdoba Campos"},  # N2
    "andes": {10583798: "Omar Torrijos", 11483078: "Arnulfo Arias"},  # S3
    "chilibre": {11479515: "Alcalde Díaz", 11480533: "Chilibre"},  # N3
    "lucre": {11482967: "José Domingo Espinar", 11483091: "Rufina Alfaro"},  # S4
    "caimitillo": {11479836: "Caimitillo"},  # N4
}
AREAS = {k: tuple(v.values()) for k, v in RELATIONS.items()}
BOUNDARIES = {k: v for group in RELATIONS.values() for k, v in group.items()}
PACKAGES = {v: k for k, names in AREAS.items() for v in names}
WINDOW = (-15500, -59500, 31500, -5500)
FEATURES = ("amenity", "shop", "leisure", "tourism", "office", "sport",
            "roof:material", "building:architecture", "public_transport")


def classifier(districts):
    names = sorted(districts)
    index = STRtree([districts[k] for k in names])

    def lookup(pt):
        hits = sorted(names[i] for i in index.query(pt, predicate="intersects"))
        return hits[0] if hits else None
    return lookup
