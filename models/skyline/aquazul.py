"""C1 · P.H. Aquazul. Run with .venv-blender/bin/python -B.
Plan © OpenStreetMap contributors ODbL-1.0. See aquazul.plan.json for
the pinned ways, relief notices and estimated dimensions.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    pause = ROOT.parents[1] / '.cache/PAUSE'
    for p in (pause, Path(getenv('OPEN_PTY_PAUSE', pause))):
        if p.exists() or p.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from shapely.geometry import Polygon, MultiPoint

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
ID = PLAN['id']
D = PLAN['design']
X, Z = PLAN['base']
STEP, DECK, ROOF = D['floorPitchM'], D['podiumHeightM'], D['roofM']
SILL = D['foundationDepthM']
LOBBY = SILL + D['lobbyHeightM']
CORNERS = (0, 9, 10, 19)
COLLECTIONS = ('Basamento', 'Galería y entrada', 'Celosías', 'Losas y pretiles',
               'Fachadas y aletas', 'Terrazas', 'Cubierta y servicios')
PALETTE = {
    'Arena': ('Paint', 'e7d2ad'), 'Cal': ('Paint', 'fff9eb'),
    'Duna': ('Paint', 'ceaf87'), 'Mar': ('Paint', '13618c'),
    'Azul': ('Paint', '2585aa'), 'Fondo': ('Paint', '103e59'),
    'Travertino': ('Concrete', 'cabba5'), 'Piedra': ('Concrete', '978675'),
    'Techo': ('Concrete', 'b0aca2'), 'Umbría': ('Concrete', '73685b'),
    'Bahía': ('Glass', '416777'), 'Cielo': ('Glass', '587c89'),
    'Zaguán': ('Glass', '1b3440'), 'Turquesa': ('Glass', '699ea8'),
    'Reja': ('Metal', '31444a'), 'Bronce': ('Metal', '806448'),
    'Champán': ('Metal', 'caa771'), 'Aluminio': ('Metal', 'd1d6ce'),
    'Grafito': ('Metal', '24343b')
}


def ring(key):
    return [(x-X, Z-z) for x, z in PLAN['features'][PLAN[key]]['p'][:-1]]


LOT, TOWER = ring('baseFeature'), ring('towerFeature')
assert LOT == ring('podiumFeature') and Polygon(LOT).contains(Polygon(TOWER))


class Edge:
    """Stations along a counterclockwise face. Positive depths go inward."""
    def __init__(self, a, b):
        self.a, self.length = a, dist(a, b)
        self.u, self.v = ((q-p)/self.length for p, q in zip(a, b))

    def at(self, s, d=0):
        return self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d

    def panel(self, part, mat, l, r, d, lo, hi):
        assert l < r and lo < hi
        kit.wall(part, mat, self.at(l, d), self.at(r, d), lo, hi)

    def block(self, part, mat, l, r, front, back, lo, hi, cap=None):
        assert l < r and front < back
        part.prism(mat, [self.at(l, front), self.at(r, front),
                         self.at(r, back), self.at(l, back)], lo, hi, cap)


def sides(poly):
    return [Edge(a, b) for _, (a, b) in kit.edges(poly)]


def inset(poly, d):
    # Intersect adjacent offset planes, keeping original edge indices at returns.
    lines = sides(poly)
    result = []
    for i, e in enumerate(lines):
        prev = lines[i-1]
        shift = d/(1+prev.u*e.u+prev.v*e.v)
        x, y = e.a
        result.append((x-shift*(prev.v+e.v), y+shift*(prev.u+e.u)))
    return result


def bevel(poly, west, east):
    pts = []
    for i, e in enumerate(sides(poly)):
        if i in CORNERS:
            size = west if i in (0, 19) else east
            pts.append(Edge(e.a, poly[i-1]).at(size))
            pts.append(e.at(size))
        else:
            pts.append(e.a)
    return pts


def parapet(part, poly, width, lo, hi):
    inside = inset(poly, width)
    for (_, (a, b)), (_, (p, q)) in zip(kit.edges(poly), kit.edges(inside)):
        kit.wall(part, 'Cal', a, b, lo, hi)
        kit.wall(part, 'Travertino', q, p, lo, hi)
        part.face('Cal', (*a, hi), (*b, hi), (*q, hi), (*p, hi))


def podium():
    plinth = kit.Part(1, 'Huella y forjados de la base')
    wall = kit.Part(1, 'Machones de esquina')
    entry = D['entrance']
    hall = inset(LOT, entry['insetM'])
    plinth.prism('Piedra', LOT, 0, SILL, 'Travertino')
    plinth.prism('Zaguán', hall, SILL, LOBBY-.28)
    plinth.prism('Grafito', inset(LOT, .68), LOBBY, DECK-.87)
    for h in (LOBBY, LOBBY+STEP, DECK-.62):
        plinth.prism('Cal', LOT, h-.28, h, 'Techo')
    parapet(plinth, inset(LOT, .035), .21, DECK-.62, DECK)
    front = sides(LOT)[4]
    door = front.length-entry['stationM']
    x, y = front.at(door, entry['insetM'])
    assert dist((x+X, Z-y), entry['xz']) < .00008
    for i, e in enumerate(sides(LOT)):
        length = e.length
        bays = max(1, round(length/4.35))
        pitch = length/bays
        # Keep both legs past the inner mitre even at the acute rear corner.
        corner = [r[i] for r in (inset(LOT, .10), inset(LOT, .64))]
        prev = sides(LOT)[i-1]
        wall.prism('Arena', [corner[0], e.at(.98, .10), e.at(.98, .64),
                   corner[1], prev.at(prev.length-.98, .64),
                   prev.at(prev.length-.98, .10)], SILL, DECK-.91)
        gallery = kit.Part(2, f'Galería {i} | pilares y dintel')
        frame = kit.Part(2, f'Mid Galería {i} | paños de vidrio')
        details = kit.Part(2, f'Near Galería {i} | tapajuntas')
        screens = kit.Part(3, f'Celosía {i} | bandas')
        fins = kit.Part(3, f'Mid Celosía {i} | lamas')
        mesh = kit.Part(3, f'Near Celosía {i} | montantes y pliegues')
        e.block(gallery, 'Duna', .73, length-.73, .41, 1.74, 4.22, 4.65)
        for j in range(1, bays):
            s = j*pitch
            e.block(gallery, 'Arena', s-.23, s+.23, .14, 1.01, SILL, DECK-.90)
            e.panel(frame, 'Travertino', s-.235, s+.235, .12, SILL, 1.62)
            e.panel(details, 'Bronce', s-.06, s+.06, .131, 1.65, 4.2)
        # The recessed lobby line has its own, narrower module.
        g = sides(hall)[i]
        for j in range(round(g.length/1.24)):
            s = (j+.5)*g.length/round(g.length/1.24)
            if i == 4 and dist(g.at(s), (x, y)) < 1.5:
                continue
            g.block(frame, 'Bronce', s-.04, s+.04, -.12, .01, SILL+.01, 4.63)
            g.panel(details, 'Champán', s-.014, s+.014, -.124, 1.06, 4.58)
        for h in (1.12, 3.55, 4.12):
            g.block(details, 'Bronce', .03, g.length-.03, -.09, .02, h, h+.055)
        for level in range(2):
            lo = LOBBY+STEP*level
            hi = (LOBBY+STEP-.28 if not level else DECK-.90)
            e.panel(screens, 'Reja', .48, length-.48, .54, lo, hi)
            for j in range(9):
                h = lo+.12+(hi-lo-.24)*j/9
                target = screens if j%3 == 1 else fins
                e.block(target, 'Duna' if j%3 == 1 else 'Travertino',
                        .53, length-.53, .27, .58, h, h+.103, 'Cal')
                e.panel(mesh, 'Champán', .54, length-.54, .26, h+.071, h+.105)
            for j in range(bays*3):
                s = (j+.5)*pitch/3
                e.block(mesh, 'Bronce', s-.028, s+.028, .205, .55, lo+.01, hi-.01)
        for part in (gallery, frame, details, screens, fins, mesh):
            part.finish()
    plinth.finish()
    wall.finish()
    portal(front, door)


def portal(e, c):
    p = kit.Part(2, 'Pórtico azul de Calle 42')
    m = kit.Part(2, 'Mid Puertas y plafón')
    n = kit.Part(2, 'Near Jambas y tiradores')
    e.block(p, 'Mar', c-3.53, c+3.53, .045, 1.75, 3.98, 4.31)
    e.block(p, 'Cal', c-3.6, c+3.6, .025, 1.77, 4.31, 4.43)
    e.panel(p, 'Bahía', c-1.38, c+1.38, 1.67, SILL, 3.79)
    for sign in (-1, 1):
        s = c+sign*1.45
        e.block(p, 'Mar', s-.12, s+.12, .62, 1.74, SILL, 3.98)
        e.panel(m, 'Azul', s-.075, s+.075, .61, 1.05, 3.95)
        s = c+sign*.14
        e.block(n, 'Champán', s-.024, s+.024, 1.52, 1.57, 1.79, 2.59)
        for h in (1.83, 2.51):
            e.block(n, 'Bronce', s-.017, s+.017, 1.57, 1.68, h, h+.035)
    for j in range(-2, 3):
        s = c+j*.66
        e.block(m, 'Bronce', s-.03, s+.03, 1.59, 1.69, SILL+.01, 3.96)
    for h in (1.02, 3.29, 3.73):
        e.block(m, 'Champán', c-1.32, c+1.32, 1.58, 1.68, h, h+.055)
    for j in range(-15, 16):
        s = c+j*.21
        e.block(n, 'Bronce', s-.04, s+.04, .13, 1.52, 3.925, 3.99)
    for part in (p, m, n):
        part.finish()


def terraces():
    # Deep diagonal cuts into the rooms behind shallower, wraparound slab lips.
    slab = bevel(inset(TOWER, .025), .79, 1.04)
    rooms = bevel(inset(TOWER, .43), 2.03, 3.12)
    guard = sides(inset(slab, .12))
    body = kit.Part(5, 'Volumen retranqueado')
    body.prism('Bahía', rooms, DECK-.62, ROOF-.24)
    body.finish()
    for j in range(D['levels']-D['podiumLevels']+1):
        active()
        h = round(DECK+j*STEP, 3)
        label = f'Piso {j+D["podiumLevels"]+1:02}'
        floor = kit.Part(4, label+' | borde de losa' if h < ROOF else 'Losa de cubierta')
        floor.prism('Cal', slab, h-.24, h, 'Techo' if h == ROOF else 'Travertino')
        floor.finish()
        if h == ROOF:
            break
        rails = kit.Part(6, label+' | antepechos en chaflán')
        caps = kit.Part(6, 'Mid '+label+' | pasamanos')
        studs = kit.Part(6, 'Near '+label+' | soportes')
        for idx in (0, 10, 12, 22):
            run = 1.62 if idx in (0, 22) else 2.43
            for k in (-1, 0, 1):
                e = guard[idx+k]
                l = e.length-run if k == -1 else 0
                r = run if k == 1 else e.length
                e.panel(rails, 'Turquesa', l, r, 0, h+.04, h+1.04)
                e.panel(caps, 'Aluminio', l, r, -.01, h+1.04, h+1.105)
                e.panel(studs, 'Reja', l, r, -.009, h+.035, h+.095)
                if k:
                    # Close the end of each guard against the recessed wall.
                    a, b = (e.at(l, .31), e.at(l)) if k < 0 else (e.at(r), e.at(r, .31))
                    kit.wall(rails, 'Turquesa', a, b, h+.04, h+1.04)
                    kit.wall(caps, 'Aluminio', a, b, h+1.04, h+1.105)
                for t in (.025, .50, .975):
                    s = l+(r-l)*t
                    e.panel(studs, 'Aluminio', s-.021, s+.021, -.014, h, h+1.055)
        for part in (rails, caps, studs):
            part.finish()
    elevations(rooms)
    crown(slab)


def elevations(rooms):
    # The four corner walls face the recessed terraces. The blue blades stand
    # on opposite sides of the narrow waist in the mapped plan.
    for i, e in enumerate(sides(rooms)):
        w = e.length
        main = kit.Part(5, f'Paño {i:02} | jambas y petos')
        mid = kit.Part(5, f'Mid Paño {i:02} | parteluces')
        near = kit.Part(5, f'Near Paño {i:02} | travesaños y perfiles')
        diagonal = i in (0, 10, 12, 22)
        spine = i in (5, 17)
        if spine:
            e.block(main, 'Mar', w*.27, w*.73, -.34, .06, DECK+.01, ROOF-.05)
            e.block(main, 'Fondo', w*.43, w*.57, -.37, -.30, DECK+.02, ROOF-.06)
            for t in (.29, .42, .58, .71):
                s = t*w
                e.block(mid, 'Azul', s-.045, s+.045, -.38, -.29, DECK+.03, ROOF-.07)
        elif not diagonal:
            if w < 1.6:
                e.panel(main, 'Arena', 0, w, -.01, DECK, ROOF-.22)
                main.finish()
                continue
            count = max(1, round(w/4))
            for j in range(count+1):
                s = .19+(w-.38)*j/count
                e.block(main, 'Arena', s-.162, s+.162, -.282, .02, DECK+.01, ROOF-.1)
                if 0 < j < count:
                    e.block(mid, 'Cal', s-.083, s+.083, -.37, -.24, DECK+.02, ROOF-.11)
        for j in range(D['levels']-D['podiumLevels']):
            h = DECK+j*STEP
            low = h+(.12 if diagonal else .78)
            head = h+STEP-.52
            if not diagonal:
                e.panel(main, 'Arena', .005, w-.005, -.048, h, low)
                e.panel(mid, 'Umbría', .005, w-.005, -.04, head, h+STEP-.24)
                e.panel(near, 'Cal', .005, w-.005, -.066, low-.036, low+.028)
            if spine:
                e.panel(near, 'Azul', w*.29, w*.71, -.355, head-.09, head)
            panes = max(2, round(w/1.24))
            for k in range(panes):
                s, r = w*k/panes, w*(k+1)/panes
                if spine and .27*w < (s+r)/2 < .73*w:
                    continue
                if (k+j//3+i)%3 == 1:
                    e.panel(mid, 'Cielo', s+.02, r-.02, -.012, low, head)
                if k:
                    e.panel(mid, 'Aluminio', s-.036, s+.036, -.078, low, head)
                    e.panel(near, 'Reja', s-.014, s+.014, -.084, low, head)
                    if 12 <= i <= 22:
                        for sign in (-1, 1):
                            a = s+sign*.036
                            pts = (e.at(a, -.078), e.at(a))
                            kit.wall(near, 'Reja', *pts[::sign], low, head)
                e.panel(near, 'Grafito', s+.01, r-.01, -.045, head-.37, head-.32)
            if diagonal:
                e.panel(near, 'Reja', 0, w, -.038, h+.04, low)
        for part in (main, mid, near):
            if part.faces:
                part.finish()


def crown(slab):
    roof = kit.Part(7, 'Pretil y casetón')
    grilles = kit.Part(7, 'Mid Sombreretes y rejillas')
    trim = kit.Part(7, 'Near Ventilación y juntas')
    parapet(roof, inset(slab, .065), .18, ROOF, ROOF+D['parapetM'])
    axis = sides(LOT)[4]
    # Work in a local frame parallel to Calle 42, north towards the viewer.
    e = Edge((0, 0), (-axis.u, -axis.v))
    top = D['heightM']
    e.block(roof, 'Arena', -4, 3.4, -5.3, .86, ROOF, top-.19)
    e.block(roof, 'Cal', -4.2, 3.6, -5.49, 1.05, top-.19, top, 'Techo')
    e.block(roof, 'Mar', -3.6, -1.3, -5.41, -5.25, ROOF+.01, top-.2)
    for i in range(9):
        h = ROOF+.36+.17*i
        e.block(grilles, 'Reja', -.7, 2.95, -5.43, -5.27, h, h+.085)
    for s in (-7.48, 6.84):
        for d in (-.25, -3.6, -6.95):
            e.block(roof, 'Travertino', s-1, s+1, d-1.22, d+1.22, ROOF, ROOF+1.34)
            e.block(grilles, 'Reja', s-.86, s+.86, d-1.06, d+1.06, ROOF+1.34, ROOF+1.45)
            for k in range(-4, 5):
                t = d+.22*k
                e.block(trim, 'Aluminio', s-.88, s+.88, t-.03, t+.03, ROOF+1.45, ROOF+1.51)
    for part in (roof, grilles, trim):
        part.finish()


def audit(tris):
    counts, bounds = [], []
    for tier in range(3):
        subset = [row for row in tris if row[3] <= tier]
        pts = {p for tri,*_ in subset for p in tri}
        counts.append(len(subset))
        bounds.append([(min(v), max(v)) for v in zip(*pts)])
        assert {row[1] for row in subset} == set(kit.GROUPS)
    print('Triangles', counts)
    assert bounds[0] == bounds[1] == bounds[2]
    assert abs(DECK+(D['levels']-D['podiumLevels'])*STEP-ROOF) < 1e-6
    assert abs(ROOF+D['serviceRiseM']-D['heightM']) < 1e-6
    assert bounds[0][2][0] == 0 and abs(bounds[0][2][1]-D['heightM']) < .00001
    assert Polygon(LOT).buffer(.000005).covers(MultiPoint({p[:2] for p in pts}))
    outline = Polygon(TOWER)
    for tri, *_ in tris:
        if max(p[2] for p in tri) > DECK+.00001:
            assert outline.contains(Polygon([p[:2] for p in tri]).convex_hull), tri
    assert counts[0] < counts[1] < counts[2]
    assert all(n <= limit for n, limit in zip(counts, (5500, 11000, 23000)))
    return counts


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = ROOT/f'{ID}.blend', ROOT/f'{ID}.glb'
    kit.LAT, kit.LON = 8.97-Z/110601, -79.52+X/109967
    kit.TITLE, kit.ANGLE, kit.PALETTE = PLAN['title'], 0, PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'], PLAN['terrain']['credit'], PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'], 'See aquazul.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w146802051 v4, w1568657970 v2, w1568657972 v1 | 3 of 20 levels in podium'
    scene['Origin'] = f'{X}, {Z} | {D["groundM"]} m EGM2008 | X east, Y north, Z up'
    scene['BaseMetres'] = D['groundM']
    scene['Estimates'] = 'Ground, height, façades, roof services and Calle 42 entrance'
    for i, name in enumerate(COLLECTIONS, 1):
        kit.COLS[i].name = f'{i:02} {name}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (0, 0, 31), 102
    podium()
    terraces()
    assert all(c.objects for c in kit.COLS.values())
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = audit(tris)
    kit.export(tris)
    xs, zs = zip(*PLAN['features'][PLAN['baseFeature']]['p'])
    print('PLACEMENT', json.dumps(dict(id=ID, x=X, z=Z, groundM=D['groundM'],
          heightM=D['heightM'], foundationDepthM=SILL, bounds=[min(xs), min(zs), max(xs), max(zs)],
          triangles=counts)))


if __name__ == '__main__':
    build()
