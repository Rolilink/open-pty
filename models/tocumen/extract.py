"""Regenerate survey.js from the project's dated Geofabrik extract, offline."""
import json
import math
from pathlib import Path

import osmium

HERE = Path(__file__).resolve().parent
PBF = HERE.parents[1] / '.cache/panama-latest.osm.pbf'
GATE_NODES = range(12231786763, 12231786786)
BRIDGES = range(1341578322, 1341578342)
WAYS = {'terminal': 553554329, 'annex': 1311648675, 'curb': 883757255}
angle = math.radians(29.6)
s, c = math.sin(angle), math.cos(angle)


def project(location):
    east = (location.lon + 79.391) * 109967
    south = (9.063 - location.lat) * 110601
    return [round(east*s - south*c, 2), round(east*c + south*s, 2)]


def select(kind, ids):
    return osmium.FileProcessor(PBF, kind).with_filter(osmium.filter.IdFilter(ids))


def main():
    stamp = osmium.io.Reader(PBF).header().get('osmosis_replication_timestamp')
    if stamp != '2026-12-26T21:21:21Z':
        raise ValueError('Recheck gate assignments and shared boundaries for this snapshot')
    wanted = [*WAYS.values(), *BRIDGES]
    paths = {w.id: [n.ref for n in w.nodes] for w in select(osmium.osm.WAY, wanted)}
    ids = set().union(*paths.values())
    points, gates = {}, {}
    ids.update(GATE_NODES)
    for n in select(osmium.osm.NODE, ids):
        points[n.id] = project(n.location)
        if n.tags.get('aeroway') == 'gate':
            gates[n.id] = int(n.tags['ref'])

    def coords(way):
        return [json.dumps(points[i], separators=(',', ':')) for i in paths[way]]

    lines = ['// © OpenStreetMap contributors, ODbL 1.0. See README.md.',
             f'// {stamp} via extract.py. Metres along and across the terminal.']
    for key, way in WAYS.items():
        pairs = coords(way)
        if pairs[0] == pairs[-1]:
            pairs.pop()
        lines.append(f'export const {key} = [ // w{way}')
        for i in range(0, len(pairs), 5):
            lines.append('  ' + ', '.join(pairs[i:i+5]) + ',')
        lines.append(']\n')
    lines.append('// Gate, way, path from terminal to stand. Gate refs matched by proximity.')
    lines.append('export const bridges = [')
    used = set()
    for way in BRIDGES:
        start = points[paths[way][0]]
        node = min(gates, key=lambda n: math.dist(start, points[n]))
        if node in used or math.dist(start, points[node]) > 6:
            raise ValueError(f'Recheck gate for way {way}')
        used.add(node)
        lines.append(f'  [{gates[node]}, {way}, [{", ".join(coords(way))}]], // n{node}')
    lines.append(']\n')
    (HERE / 'survey.js').write_text('\n'.join(lines))


if __name__ == '__main__':
    main()
