"""Disjoint work packages in the northern Centro study window.

The hand-drawn scope is a selection mask, never a source for geometry.
Coordinates are integer metres east and south of 8.97 N, 79.52 W in the
same projection as the city layer. Keep whole buildings on both sides of
a boundary. Classify the cached city outline's representative point so a
centimetre of rounding cannot move an outline from one batch to another.
"""
# SPDX-License-Identifier: CC0-1.0
from shapely import Polygon, prepare, STRtree

OUTLINE = (
    (-3104, -1366), (-3104, -2507), (-3050, -2983), (-2901, -3485),
    (-2792, -4069), (-2683, -4273), (-2289, -4681), (-1895, -5183),
    (-1393, -5700), (-1189, -5985), (-972, -6202), (-646, -6447),
    (-170, -6718), (101, -6800), (631, -6868), (1161, -6895),
    (1555, -6976), (2044, -6976), (2424, -6786), (2737, -6759),
    (3117, -6623), (3511, -6419), (3851, -6093), (3987, -5903),
    (4150, -5564), (4150, -5224), (3987, -4898), (3824, -4681),
    (3402, -4341), (3076, -4110), (1555, -4110), (1080, -4069),
    (482, -3893), (-129, -3594), (-455, -3580), (-618, -3254),
    (-1026, -2589), (-1379, -1869), (-1556, -1651), (-2058, -1312),
    (-2561, -1312), (-2982, -1312),
)
MASK = Polygon(OUTLINE)
prepare(MASK)

BOUNDARIES = {
    11382004: "Curundú", 11382233: "Ancón", 11385188: "Bethania",
    11385357: "Pueblo Nuevo", 8389112: "Victoriano Lorenzo",
    8389284: "Mateo Iturralde", 11385307: "Río Abajo", 11380922: "Parque Lefevre",
    11381324: "Bella Vista", 11381034: "San Francisco",
}
# Two community council offices are inside inner rings of the district
# boundaries. Assign the lots to their named office's work package only.
OFFICES = {"w1287452841": "Bethania", "w1349655774": "Victoriano Lorenzo"}
AREAS = {
    "curundu-ancon": ("Curundú", "Ancón"),
    "betania-sur": ("Bethania",),
    "el-dorado": ("Bethania",),
    "betania-centro": ("Bethania",),
    "betania-norte": ("Bethania",),
    "condado-sur": ("Ancón",),
    "pueblo-nuevo": ("Pueblo Nuevo",),
    "victoriano-lorenzo": ("Victoriano Lorenzo", "Mateo Iturralde"),
    "rio-abajo-oeste": ("Río Abajo",),
    "rio-abajo-este": ("Río Abajo",),
    "parque-lefevre": ("Parque Lefevre",),
}
# Exclude every asset from the earlier lower-city release, even where it
# crossed the current window. Later packages use disjoint partitions here.
EARLIER = ("centro", "calidonia", "bella-vista", "francisco", "costa-este")


def package(name, x, z):
    if name == "Bethania":
        if z >= -4000:
            return "betania-sur"
        if x < -1000:
            return "el-dorado"
        return "betania-centro" if z >= -5100 else "betania-norte"
    if name == "Río Abajo":
        return "rio-abajo-oeste" if x < 2190 else "rio-abajo-este"
    if name == "Ancón":
        return "curundu-ancon" if z >= -4700 else "condado-sur"
    if name in ("San Francisco", "Bella Vista"):
        return None
    return next(k for k, names in AREAS.items() if name in names)


def select(anchors, districts):
    names = list(districts)
    index = STRtree(list(districts.values()))
    for key, (_, _, _, paths) in anchors.items():
        if not (-3800 < paths[0][0][0] < 4900 and -7900 < paths[0][0][1] < -600):
            continue
        point = Polygon(paths[0], paths[1:]).representative_point()
        if not MASK.covers(point):
            continue
        hits = [names[i] for i in index.query(point, predicate="covered_by")]
        if not hits and key in OFFICES:
            hits = [OFFICES[key]]
        if len(hits) != 1:
            raise ValueError((key, "check district ownership", hits))
        district = hits[0]
        yield key, district, package(district, point.x, point.y), point
