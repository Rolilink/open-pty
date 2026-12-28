"""Western Sur tubes and the El Dorado interchange from the dated Panama extract."""
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from centenario import terrain, envelope
from city import OUT, PBF
from routes import Network
from shapely import Point
from woodland import sample_woods, extract, CACHE

TRACES = {
    'surOut': (290300933, 290301215),
    'surBack': (290303141, 5393062376),
    'norteOut': (324232919, 324229968),
    'norteBack': (324229862, 324234435),
    'brostella': (1650120067, 7372843405),
    'amistad': (634563304, 5950116404),
    'southExit': (957233583, 634563520),
    'southEntry': (10280878636, 634563257),
}
BORES = {26488072, 386415590}
NORTE = {82220753, 82220767}
SUR = {557454118, 559111184, 82306584, 26488139}
# Two side connections at the west portal and remaining toll plaza branches.
FEEDERS = {176099323, 1126499083, 1124250390, 1124258347}
# Estimated upper limits on the ground below the overpasses. The side
# ramps and toll plazas follow the same inferred grade as the main lines.
PLAZAS = {476518180:41., 1124250389:41., 476845375:40.5}


def build(net):
    routes = {}
    ids = set(FEEDERS)
    for name, ends in TRACES.items():
        info, edges = net.trace(ends)
        assert all(a not in net.blocked and b not in net.blocked for a,b,_,_ in edges)
        routes[name] = dict(**info, edges=len(edges))
        ids.update(info['ways'])
    raw = terrain()
    roads, graph, targets, fixed = [], defaultdict(list), {}, {}
    for ref in sorted(ids):
        tags, ns = net.ways[ref]
        assert tags.get('oneway') == 'yes', ref
        bridge = tags.get('bridge') == 'yes'
        tunnel = tags.get('tunnel') == 'yes'
        assert bridge == (ref in SUR | NORTE) and tunnel == (ref in BORES)
        points = []
        for a,b in zip(ns,ns[1:]):
            p,q = net.nodes[a], net.nodes[b]
            steps = math.ceil(math.dist(p,q) / (4 if tunnel else 7))
            points.extend(p if j==0 else tuple(x+(y-x)*j/steps for x,y in zip(p,q)) for j in range(steps))
        points.append(net.nodes[ns[-1]])
        for i,p in enumerate(points):
            if i:
                q = points[i-1]
                delta = math.dist(p,q)*.065
                graph[p].append((q,delta))
                graph[q].append((p,delta))
            x,z = p
            targets[p] = raw(x,z)+.76
            if tunnel:
                fixed[p] = 6.55
            elif ref in NORTE:
                fixed[p] = 40.5
            elif ref in SUR:
                # Open the Balboa crossing under both directions. Fall
                # towards the west cut after the last lower carriageway.
                fixed[p] = 16.9-max(0,-z-994)*.059
            elif ref in PLAZAS:
                fixed[p] = PLAZAS[ref]
            if math.dist(p,net.nodes[634563304])<27:
                fixed[p] = 40.5
            # Hold a common plane over the overlapping pavement on the
            # inside of each merge. Preserve the descent into the tunnel.
            if ref in (82220761,49933117) and math.dist(p,net.nodes[634563257])<34:
                fixed[p] = 43.9
            if ref in (1307789573,152178380) and math.dist(p,net.nodes[1650120067])<48:
                fixed[p] = 43.7
            if ref in (29419208,82220751) and math.dist(p,net.nodes[957233583])<48:
                fixed[p] = 34.
            if ref in (1126499083,82306610,630792032) and math.dist(p,net.nodes[290301420])<(13 if ref==630792032 else 30):
                fixed[p] = 9.45
            if ref in (630792031,176099323,82306567) and math.dist(p,net.nodes[633472165])<26:
                fixed[p] = 9.85
        link = tags['highway']!='motorway'
        lanes = int(tags.get('lanes',1 if link else 2))
        width = 5.15 if link else (8.2 if x>0 else 9.6)
        entry = dict(id=ref, nodes=[ns[0],ns[-1]], width=width,lanes=lanes,
                     bridge=bridge,tunnel=tunnel,points=points)
        if bridge:
            entry['piers'] = []
        roads.append(entry)
    for _ in range(10):
        targets = {p:.5*(targets[p]+sum(targets[q] for q,_ in adj)/len(adj)) for p,adj in graph.items()}
    targets.update(fixed)
    high = envelope(graph,{p:-y for p,y in targets.items()})
    y = envelope(graph,{p:fixed.get(p,-v) for p,v in high.items()})
    for p,v in fixed.items():
        assert abs(y[p]-v)<.001,(p,v,y[p])
    for road in roads:
        road['points'] = [[round(x,3),round(y[x,z],3),round(z,3)] for x,z in road['points']]
    return routes,roads


if __name__=='__main__':
    if Path('.cache/PAUSE').exists():
        raise SystemExit('Paused')
    meta = json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256(PBF.read_bytes()).hexdigest()==meta['sha256']
    routes,ways = build(Network((-79.59,8.94,-79.47,9.07)))
    source = {k:meta[k] for k in ('timestamp','sha256','license','datedSource')}
    if not CACHE.exists():
        extract()
    wood = sample_woods(ways,Point(-2338,-3957).buffer(405))
    print('Norte crowns',sum(map(len,wood['tiles'].values())))
    path = OUT.parent/'west.json'
    path.write_text(json.dumps(dict(source=source,routes=routes,ways=ways,wood=wood),separators=(',',':'))+'\n')
    print(len(ways),'ways,',sum(r['edges'] for r in routes.values()),'directed edge visits')
    for name,r in routes.items():
        print(name,r['lengthM'],r['ways'])
