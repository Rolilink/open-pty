"""Extract the mapped stair network around the Samaria work point."""
import hashlib
import json
from math import dist
from pathlib import Path

import osmium as osm
from shapely import LineString, Point
from city import PBF, OUT, xy
from download import SHA256

CENTER = Point(xy(-79.494288, 9.051094))
RADIUS = 850


def pedestrian(tags):
    # Avoid access assumptions, including conditional and customer use.
    return (all(tags.get(k, 'yes') in ('yes', 'permissive', 'public', 'designated')
                and k + ':conditional' not in tags for k in ('access', 'foot'))
            and tags.get('barrier', 'no') == 'no'
            and all(tags.get(k, 'no') == 'no' for k in ('indoor', 'bridge', 'tunnel')))


def extract():
    if hashlib.sha256(PBF.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Expected the pinned regional snapshot')
    blocked = set()
    ways = []
    for obj in osm.FileProcessor(PBF).with_locations().with_filter(
            osm.filter.KeyFilter('highway', 'access', 'foot', 'barrier', 'access:conditional', 'foot:conditional')):
        if obj.is_node() and not pedestrian(obj.tags):
            blocked.add(obj.id)
        if not obj.is_way() or obj.tags.get('highway') != 'steps' or not pedestrian(obj.tags):
            continue
        if any(n.ref in blocked for n in obj.nodes):
            continue
        pts = []
        for n in obj.nodes:
            p = [round(v, 2) for v in xy(n.lon, n.lat)]
            if not pts or dist(pts[-1], p) > 0.01:
                pts.append(p)
        if len(pts) < 2 or LineString(pts).distance(CENTER) > RADIUS:
            continue
        count = obj.tags.get('step_count', '')
        ways.append(dict(id=obj.id, points=pts, count=int(count) if count.isdigit() else None))
    meta = json.loads((OUT / 'manifest.json').read_text())
    assert meta['sha256'] == SHA256 and ways
    return dict(source={k: meta[k] for k in ('sha256', 'timestamp', 'license', 'datedSource')},
                center=list(CENTER.coords[0]), radius=RADIUS, ways=ways)


if __name__ == '__main__':
    data = extract()
    Path('src/samaria.json').write_text(json.dumps(data, separators=(',', ':')) + '\n')
    ways = data['ways']
    print(len(ways), 'stairs,', sum(w['count'] is not None for w in ways), 'tagged counts,',
          round(sum(LineString(w['points']).length for w in ways), 2), 'm')
