"""Edificio Saloon, C1. Build offline with .venv-blender/bin/python -B.
Plan © OpenStreetMap contributors, ODbL 1.0. See saloon.plan.json for
terrain terms and assumptions. Original architectural details CC0 1.0.
"""
import json
from math import cos, sin, dist, tau
from os import getenv
from pathlib import Path

HERE = Path(__file__).resolve()


def active():
    local = HERE.parents[2] / '.cache/PAUSE'
    for file in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if file.exists() or file.is_symlink():
            raise SystemExit('Paused')


active()
import shapely as sh
import point as kit
from point import Part, wall, edges

PLAN = json.loads(HERE.with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
G, B, FIRST, PITCH, ROOF, TOP = (D[k] for k in (
    'groundM', 'foundationDepthM', 'podiumHeightM', 'pitchM', 'roofCapM', 'heightM'))
E = D['entrance']
RUN, DOOR = E['rampLengthM'], E['doorDepthM']
assert abs(FIRST+(D['levels']-1)*PITCH-ROOF) < 1e-8
assert abs(TOP-ROOF-D['roofScreenM']) < 1e-8 and TOP-ROOF <= 2.8
assert abs(G+B-E['landingM']) < 1e-8
RING = PLAN['features'][PLAN['baseFeature']]['p']
LOT = [(round(x-X, 4), round(Z-z, 4)) for x, z in RING[:-1]]
# Run from the eastern end of Calle Basilica toward Avenida Central.
A = LOT[6]
W = dist(A, LOT[5])
U, V = ((b-a)/W for a, b in zip(A, LOT[5]))
DX, DY = (b-a for a, b in zip(A, LOT[0]))
DEPTH = DY*U-DX*V
SKEW = (DX*U+DY*V)/DEPTH
C = W/2
L, R = C-E['widthM']/2, C+E['widthM']/2
assert dist(E['inwardXZ'], (-V, -U)) < 1e-8
assert dist(E['xz'], (X+A[0]+C*U, Z-A[1]-C*V)) < 1e-8
M = .018
BACK = DEPTH-.085
CEIL = FIRST-.38
NAMES = ('Basamento y rampa', 'Arcada de Calle Basilica', 'Vestíbulo y escaparates',
         'Forjados y medianeras', 'Celosías de fachada', 'Testeros y patio', 'Azotea técnica')
COLORS = {
    'Pórfido': ('Concrete', '635950'), 'Travertino': ('Concrete', 'd6bf9d'),
    'Pavimento': ('Concrete', 'b9a68e'), 'Techo': ('Concrete', 'e6e2e0'),
    'Cal': ('Paint', 'fff1ce'), 'Crema': ('Paint', 'f0d5ab'),
    'Ladrillo': ('Paint', 'a4432e'), 'Arcilla': ('Paint', 'd6784c'),
    'Teja': ('Paint', 'bf5936'), 'Umbría': ('Paint', '74382b'),
    'Café': ('Paint', '52342c'), 'Avena': ('Paint', 'c49872'),
    'Bronce': ('Metal', 'ab7744'), 'Latón': ('Metal', 'dba765'),
    'Acero': ('Metal', '879897'), 'Reja': ('Metal', '244044'),
    'Laguna': ('Glass', '376065'), 'Profundo': ('Glass', '1d3840'),
    'Vaho': ('Glass', '5f8180'), 'Verde': ('Glass', '447276'),
}


def xy(s, d):
    s += d*SKEW
    return A[0]+U*s-V*d, A[1]+V*s+U*d


def normal(s, d):
    return xy(s-SKEW*d, d)


class Face:
    """Station increases counterclockwise, depth inward."""
    def __init__(self, project):
        self.pt = project

    def panel(self, p, col, l, r, d, z, h):
        assert l < r and z < h
        wall(p, col, self.pt(l, d), self.pt(r, d), z, h)

    def block(self, p, col, l, r, a, b, z, h, omit='', shift=0):
        # Omit faces touching the host or adjoining members.
        assert l < r and a < b and z < h
        q = [self.pt(l, a), self.pt(r, a), self.pt(r+shift, b), self.pt(l+shift, b)]
        for key, (x, y) in zip('frbl', zip(q, q[1:]+q[:1])):
            if key not in omit:
                wall(p, col, x, y, z, h)
        if 'u' not in omit:
            p.face(col, *((*v, h) for v in q))
        if 'd' not in omit:
            p.face(col, *((*v, z) for v in reversed(q)))


F = Face(xy)
WEST = Face(lambda s, d: xy(W-d, s))
REAR = Face(lambda s, d: xy(W-s, DEPTH-d))
EAST = Face(lambda s, d: xy(d, DEPTH-s))


def group(k, name):
    return [Part(k, t+name) for t in ('', 'Mid ', 'Near ')]


def finish(*parts):
    for p in parts:
        if p.faces:
            p.finish()


def cap(p, color, q, h, down=False):
    shape = sh.Polygon(q)
    assert shape.is_valid
    for t in sh.constrained_delaunay_triangles(shape).geoms:
        vs = list(t.exterior.coords)[:-1]
        p.face(color, *((*v, h) for v in (vs[::-1] if t.exterior.is_ccw == down else vs)))


def outline():
    # Keep both shallow changes of bearing along the adjoining properties.
    return [xy(M, M), xy(W-M, M), xy(W-M, BACK-.00014),
            *((x+.085*V, y-.085*U) for x, y in LOT[3:0:-1]), xy(M, BACK)]


OUT = outline()


def foundation():
    p = Part(1, 'Zócalo · losa, pendiente y descansillo')
    cap(p, 'Pórfido', OUT, 0, True)
    for i, (a, b) in edges(OUT):
        if i:
            wall(p, 'Pórfido', a, b, 0, B)
    q = [normal(s, M) for s in (L, C, R)]
    end = [normal(s, RUN) for s in (L, C, R)]
    wall(p, 'Pórfido', OUT[0], q[0], 0, B)
    wall(p, 'Pórfido', q[-1], OUT[1], 0, B)
    cap(p, 'Travertino', [OUT[0], q[0], *end, q[-1], *OUT[1:]], B)
    lip = [round(row[2]-G+.018, 2) for row in PLAN['terrain']['apronXZHeightM'][:3]]
    for i in range(2):
        a, b = q[i:i+2]
        c, d = end[i:i+2]
        p.face('Pórfido', (*a, 0), (*b, 0), (*b, lip[i+1]), (*a, lip[i]))
        corners = [(*a, lip[i]), (*b, lip[i+1]), (*d, B), (*c, B)]
        for ids in (((0, 1, 2), (0, 2, 3)) if i == 0 else ((0, 1, 3), (1, 2, 3))):
            p.face('Pavimento', *(corners[j] for j in ids))
    for i in (0, 2):
        side = [(*q[i], lip[i]), (*end[i], B), (*q[i], B)]
        p.face('Pórfido', *(side if i == 0 else side[::-1]))
    finish(p)


def slab(p, z, h, color, top):
    for _, (a, b) in edges(OUT):
        wall(p, color, a, b, z, h)
    cap(p, 'Crema', OUT, z, True)
    cap(p, top, OUT, h)


def lintel(p, col, l, r, d, b, z, h):
    # A shallow splayed head. Extrude the angled underside into the arcade.
    q = [(l, z), (l+.54, z+.38), (r-.54, z+.38), (r, z), (r, h), (l, h)]
    for y, pts in ((d, q), (b, q[::-1])):
        p.face(col, *((*xy(s, y), t) for s, t in pts))
    for i in range(3):
        (a, u), (c, v) = q[i:i+2]
        p.face('Crema', (*xy(a, d), u), (*xy(a, b), u), (*xy(c, b), v), (*xy(c, d), v))


def arcade():
    p, m, n = group(2, 'Arcada · pilastras estriadas y cartelas')
    for j in range(12):
        x = C+(j-5.5)*4.2
        a, b = x-.27, x+.27
        F.block(p, 'Pórfido', a-.06, b+.06, .09, 1.11, B, 1.02, 'd')
        F.block(p, 'Ladrillo', a, b, .18, 1.02, 1.02, CEIL, 'du')
        F.block(m, 'Arcilla', a+.06, b-.06, .115, .18, 1.02, 3.82, 'bdu')
        for k in (-1, 0, 1):
            v = x+k*.105
            F.block(n, 'Crema', v-.025, v+.025, .076, .115, 1.02, 3.82, 'bdu')
        F.block(m, 'Travertino', a, b, .07, .18, 3.82, CEIL, 'bu')
        if j < 11:
            lintel(p, 'Teja' if j != 5 else 'Arcilla', b, a+4.2, .18, 1.02, 3.82, CEIL)
            F.block(m, 'Cal', b, a+4.2, .109, .18, 4.35, 4.49, 'blr')
            for k in (0, 1, 3, 4):
                s = x+.55+k*.76
                F.block(n, 'Avena', s, s+.085, 1.02, 2.56, 4.41, CEIL, 'fbu' if j != 5 else 'fu')
            F.block(n, 'Bronce', x+1.74, x+2.46, 1.62, 1.91, 4.44, CEIL, 'u')
    finish(p, m, n)


def lobby():
    p, m, n = group(3, 'Pórtico central · hojas, tiradores y montantes')
    a, b = C-2.1, C+2.1
    for l, r in ((a, a+.28), (b-.28, b)):
        F.block(p, 'Ladrillo', l, r, 2.56, DOOR, B, CEIL, 'dur' if l < C else 'dul')
        F.block(m, 'Latón', l+.06, r-.06, 2.49, 2.56, B, 3.9, 'bd')
    a, b = a+.28, b-.28
    for l, r, glass in ((a, C-1.12, 'Laguna'), (C-1.12, C, 'Profundo'),
                        (C, C+1.12, 'Profundo'), (C+1.12, b, 'Laguna')):
        F.panel(p, glass, l, r, DOOR, B, 3.25)
    for l, r in ((C-1.07, C-.084), (C+.084, C+1.07)):
        F.block(n, 'Bronce', l, r, DOOR-.045, DOOR, B, B+.195, 'bd'+('l' if l < C else 'r'))
        F.block(n, 'Latón', l, r, DOOR-.045, DOOR, 2.94, 3.05, 'bl' if l < C else 'br')
    F.block(n, 'Reja', C-.026, C+.026, DOOR-.058, DOOR, B, 3.16, 'bdu')
    F.panel(p, 'Verde', a, b, DOOR, 3.25, CEIL)
    F.block(p, 'Bronce', a, b, DOOR-.16, DOOR, 3.16, 3.34, 'blr')
    for j in (-1, 1):
        x = C+j*1.12
        F.block(p, 'Reja', x-.05, x+.05, DOOR-.12, DOOR, B, 3.16, 'bdu')
        x = C+j*.23
        F.block(n, 'Latón', x-.025, x+.025, DOOR-.21, DOOR-.15, 1.35, 2.28)
        for y in (1.45, 2.13):
            F.block(n, 'Bronce', x-.025, x+.025, DOOR-.15, DOOR, y, y+.05, 'fb')
        # Recessed side lights in the entrance passage.
        x = C+j*1.82
        side = Face(lambda s, d: xy(x+j*d, DOOR-s if j > 0 else 2.56+s))
        side.panel(p, 'Crema', 0, 2.74, 0, B, 1.06)
        side.panel(p, 'Laguna', 0, 2.74, 0, 1.06, 3.85)
        side.panel(p, 'Crema', 0, 2.74, 0, 3.85, CEIL)
        for i in range(8):
            t = .27+i*.31
            side.block(n, 'Bronce', t, t+.045, -.12, 0, 1.06, 3.85, 'b')
    for j in range(9):
        t = a+.16+j*.41
        F.block(m, 'Bronce', t, t+.045, DOOR-.13, DOOR, 3.34, CEIL, 'bdu')
    for j in range(6):
        d = 2.72+j*.43
        F.block(m, 'Arcilla', a, b, d, d+.13, 4.28, CEIL, 'lru')
    finish(p, m, n)

    p, m, n = group(3, 'Galería · antepechos, lunetos y rejería')
    for j in range(11):
        if j == 5:
            continue
        x = C+(j-5)*4.2
        l, r = x-2.1, x+2.1
        if not j:
            l = .81
        if j == 10:
            r = W-.81
        F.panel(p, 'Pavimento', l, r, 2.56, B, 1.18)
        F.panel(p, 'Laguna' if j%3 else 'Verde', l, r, 2.56, 1.18, 3.62)
        F.panel(p, 'Profundo', l, r, 2.56, 3.62, CEIL)
        F.block(p, 'Crema', l, l+.19, 2.28, 2.56, B, CEIL, 'bdu' if j in (0, 6) else 'bdul')
        F.block(p, 'Crema', r-.19, r, 2.28, 2.56, B, CEIL, 'bdu' if j in (4, 10) else 'bdur')
        l, r = l+.19, r-.19
        for z in (1.18, 3.55):
            F.block(m, 'Bronce', l, r, 2.36, 2.56, z, z+.08, 'blr')
        for k in (1, 2):
            s = l+(r-l)*k/3
            F.block(m, 'Reja', s-.04, s+.04, 2.42, 2.56, 1.26, 3.55, 'bdu')
        for k in range(12):
            s = l+(r-l)*(k+.5)/12
            F.block(n, 'Reja', s-.018, s+.018, 2.37, 2.42, 1.26, 3.55, 'du')
        for k in range(4):
            z = 3.74+k*.2
            F.block(n, 'Latón', l, r, 2.32, 2.56, z, z+.058, 'blr')
    finish(p, m, n)


def frame():
    p = Part(4, 'Forjado de la galería')
    slab(p, CEIL, FIRST, 'Cal', 'Pavimento')
    finish(p)
    for j in range(4):
        h = FIRST+(j+1)*PITCH
        p = Part(4, f'Forjado {j+2} · canto y vuelo')
        slab(p, h-.26, h, 'Cal', 'Techo' if j == 3 else 'Travertino')
        finish(p)


def window(face, parts, i, j, l, r, depth, z, h, style):
    """Independent jambs, deep sill, glazed reveal and solar control."""
    p, m, n = parts
    grille = style == 'frente' and i in (2, 5, 8)
    thick = {'frente': .24, 'oeste': .34, 'este': .55, 'patio': .42}[style]
    a, b = l+thick, r-thick
    low, high = (z+.2, h-.19) if grille else (z+.69, h-.34)
    tone = 'Arcilla' if (i//3+j//2)%2 else 'Teja'
    jamb = 'Ladrillo' if grille or style == 'oeste' else 'Crema'
    # No hidden planes behind the panes or across the aperture.
    face.panel(p, tone, a, b, depth, z, low)
    face.panel(p, 'Umbría', a, b, depth, high, h)
    face.panel(p, 'Profundo' if grille else ('Laguna', 'Verde', 'Vaho')[(i+2*j)%3],
               a, b, depth, low, high-.46)
    face.panel(p, 'Profundo', a, b, depth, high-.46, high)
    # Alternating flutes mark the structural rhythm between open bays.
    if style in ('frente', 'oeste'):
        for s in (l+.095, r-.095):
            face.block(n, 'Teja' if jamb == 'Crema' else 'Arcilla', s-.04, s+.04,
                       .12, .18, z, h, 'bdu')
    for s, t, side in ((l, a, 'l'), (b, r, 'r')):
        face.block(p, jamb, s, t, .18, depth, z, h, 'bdu'+side)
    face.block(p, 'Cal', a, b, .21, depth, low-.115, low, 'blr')
    face.block(m, 'Crema', a, b, .21, depth, high, high+.105, 'blr')
    face.block(m, 'Reja', a, b, depth-.097, depth, high-.49, high-.415, 'blr')
    for k in (1, 2):
        t = a+k*(b-a)/3
        face.block(m, 'Reja', t-.034, t+.034, depth-.085, depth, low, high-.49, 'bdu')
    if grille:
        # Stagger the rake across the three stair screens. Leave the shallow
        # rail in front of the louvers clear of the projecting cream courses.
        for k in range(9):
            t = a+.19+k*(b-a-.38)/8
            part = p if k%2 == 0 else m
            face.block(part, 'Arcilla' if (k+j)%3 else 'Teja', t-.07, t+.07,
                       .225, .66, low, high, 'du', .115 if i == 2 or (i == 5 and k < 4) else -.115)
        for k in range(4):
            y = low+.34+k*.68
            face.block(n, 'Bronce', a, b, .14, .225, y, y+.057, 'blr')
    elif style == 'frente':
        # Paired fins shift toward each outer end of the arcade.
        for k in (0, 1):
            t = (a+.27+k*.31 if i < 5 else b-.27-k*.31)
            face.block(m, 'Arcilla', t-.055, t+.055, .235, .7, low, high, 'du')
        for k in range(3):
            y = high-.39+.135*k
            face.block(n, 'Latón', a, b, .115, .235, y, y+.045, 'blr')
        face.block(n, 'Teja', a+.14, b-.14, .48, depth, z+.08, low-.17, 'b')
    elif style == 'oeste':
        for k in range(3):
            t = a+(k+1)*(b-a)/4
            face.block(m, 'Arcilla', t-.07, t+.07, .22, .49, low, high, 'du', -.135)
        for k in range(5):
            y = low+.23+k*.415
            face.block(n, 'Crema', a, b, .49, .69, y, y+.073, 'flr')
    else:
        face.block(m, 'Avena', a, b, .32, depth, z+.13, low-.18, 'blr')
        for k in range(5):
            t = a+(k+1)*(b-a)/6
            face.block(n, 'Bronce', t-.022, t+.022, .32, .4, low, high, 'du')
        face.block(n, 'Reja', a, b, .25, .32, low+.86, low+.935, 'blr')


def elevations():
    for j in range(4):
        active()
        z = FIRST+j*PITCH
        h = z+PITCH-.26
        parts = group(5, f'Calle Basilica · nivel {j+2}')
        for i in range(11):
            l = C+(i-5.5)*4.2
            window(F, parts, i, j, max(l, .81), min(l+4.2, W-.81), .92, z, h, 'frente')
        finish(*parts)
        for side, name, count in ((WEST, 'oeste', 5), (EAST, 'este', 4)):
            parts = group(6, f'Testero {name} · nivel {j+2}')
            start, end = (.92, DEPTH-.81) if side is WEST else (.81, DEPTH-.92)
            for i in range(count):
                l = start+(end-start)*i/count
                r = start+(end-start)*(i+1)/count
                window(side, parts, i, j, l, r, .81, z, h, name)
            finish(*parts)
        parts = group(6, f'Vano del patio · nivel {j+2}')
        window(REAR, parts, 0, j, W-5.27, W-.81, .81, z, h, 'patio')
        finish(*parts)
        p, m, n = group(4, f'Medianera ciega y esquinas · nivel {j+2}')
        # A blank wall opposite edges 1, 2 and 3. The only rear window
        # faces the unshared first 5.48 metres at the southeast corner.
        breaks = [.81, W-26.24, W-21.84, W-5.27]
        for k, (a, b) in enumerate(zip(breaks, breaks[1:])):
            REAR.panel(p, 'Crema' if k != 1 else 'Travertino', a, b, .18, z, h)
            if k:
                REAR.block(m, 'Avena', a-.046, a+.046, .136, .18, z, h, 'bdu')
        for a in (.18, W-.81):
            F.block(p, 'Ladrillo', a, a+.63, .18, .92, z, h, 'du'+('rb' if a < 1 else 'lb'))
            F.block(p, 'Crema', a, a+.63, DEPTH-.81, DEPTH-.18, z, h, 'duf'+('r' if a < 1 else 'l'))
            F.block(m, 'Arcilla', a+.09, a+.54, .09, .18, z, h, 'bdu')
            for s in (a+.18, a+.4):
                F.block(n, 'Crema', s, s+.05, .046, .09, z, h, 'bdu')
        finish(p, m, n)

    p, m, n = group(6, 'Planta baja · ventilación y paños laterales')
    REAR.panel(p, 'Avena', .81, W-.81, .36, B, CEIL)
    for side, start, end in ((WEST, 2.56, DEPTH-.36), (EAST, .36, DEPTH-2.56)):
        for i in range(5):
            l = start+i*(end-start)/5
            r = start+(i+1)*(end-start)/5
            y = 1.39 if side is WEST else 2.36
            side.panel(p, 'Travertino', l, r, .81, B, y)
            side.panel(p, 'Laguna' if side is WEST else 'Profundo', l, r, .81, y, 3.93)
            side.panel(p, 'Teja', l, r, .81, 3.93, CEIL)
            side.block(p, 'Ladrillo', l, l+.42, .22, .81, B, CEIL, 'bdu')
            side.block(m, 'Cal', l+.42, r, .26, .81, y-.11, y, 'blr' if i < 4 else 'bl')
            for k in range(8):
                if side is WEST:
                    t = l+.55+k*.38
                    side.block(n, 'Reja', t, t+.06, .34, .61, y, 3.93, 'd', .1)
                else:
                    t = y+.08+k*.19
                    side.block(n, 'Bronce', l+.42, r, .31, .81, t, t+.08, 'blr' if i < 4 else 'bl')
    finish(p, m, n)


def rooftop():
    p, m, n = group(7, 'Pretil · vierteaguas y juntas')
    for side, width in ((F, W), (WEST, DEPTH), (REAR, W), (EAST, DEPTH)):
        a = .14 if side in (F, REAR) else .35
        omit = '' if a == .14 else 'lr'
        side.block(p, 'Teja', a, width-a, .14, .35, ROOF, ROOF+.68, 'du'+omit)
        t = .095 if side in (F, REAR) else .4
        side.block(p, 'Cal', t, width-t, .095, .4, ROOF+.68, ROOF+.79, omit)
        for j in range(2, int(width)-1, 4):
            side.block(m, 'Umbría', j, j+.085, .105, .14, ROOF, ROOF+.68, 'bdu')
    finish(p, m, n)

    p, m, n = group(7, 'Caseta · respiraderos y alero')
    F.block(p, 'Crema', C-3.7, C+3.7, 9, 14, ROOF, TOP-.19, 'du')
    F.block(p, 'Techo', C-3.92, C+3.92, 8.76, 14.24, TOP-.19, TOP)
    for a in (C-3.28, C+.38):
        F.block(p, 'Reja', a, a+2.9, 8.91, 9, ROOF+.39, TOP-.55, 'b')
        for k in range(8):
            y = ROOF+.44+k*.174
            F.block(m, 'Acero', a+.08, a+2.82, 8.78, 8.91, y, y+.07, 'b')
    finish(p, m, n)
    p, m, n = group(7, 'Baterías de condensadores · aspas y conductos')
    for x in (9, 12, W-12, W-9):
        F.block(p, 'Pórfido', x-1.14, x+1.14, 10.6, 13.4, ROOF, ROOF+.23, 'du')
        F.block(p, 'Acero', x-1.14, x+1.14, 10.6, 13.4, ROOF+.23, ROOF+1.38, 'd')
        ring = [xy(x+.93*cos(k*tau/16), 12+.93*sin(k*tau/16)) for k in range(16)]
        for _, (a, b) in edges(ring):
            wall(m, 'Reja', a, b, ROOF+1.38, ROOF+1.48)
        m.face('Reja', *((*v, ROOF+1.48) for v in ring))
        for k in range(8):
            t = k*tau/8
            q = [xy(x+a*cos(t)-b*sin(t), 12+a*sin(t)+b*cos(t))
                 for a, b in ((.17, -.04), (.73, -.23), (.83, .04), (.22, .07))]
            for _, (a, b) in edges(q):
                wall(n, 'Acero', a, b, ROOF+1.48, ROOF+1.55)
            n.face('Acero', *((*v, ROOF+1.55) for v in q))
        for k in range(6):
            y = ROOF+.33+k*.16
            F.block(n, 'Reja', x-.97, x+.97, 10.51, 10.6, y, y+.06, 'b')
    for a, b in ((13.14, C-3.7), (C+3.7, W-13.14)):
        F.block(m, 'Acero', a, b, 11.45, 12.3, ROOF+.33, ROOF+.99, 'lr')
        for i in range(4):
            t = a+.67+i*1.51
            F.block(n, 'Techo', t, t+.09, 11.42, 12.33, ROOF+.99, ROOF+1.07, 'd')
    finish(p, m, n)


def audit(tris):
    import numpy as np
    domain = sh.Polygon(LOT)
    sh.prepare(domain)
    counts, limits = [], []
    for tier in range(3):
        rows = [t for t in tris if t[3] <= tier]
        assert {t[1] for t in rows} == set(kit.GROUPS)
        counts.append(len(rows))
        pts = np.array([t[0] for t in rows])
        rounded = np.rint(pts*100)/100
        for q in (pts, rounded):
            assert sh.contains_xy(domain, q[:, :, 0], q[:, :, 1]).all()
            assert sh.covers(domain, sh.convex_hull(sh.multipoints(q[:, :, :2]))).all()
        def normals(q):
            return np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
        assert (np.sum(normals(pts)*normals(rounded), axis=1) > 0).all()
        assert len({tuple(sorted(face)) for face, *_ in rows}) == len(rows)
        q = rounded if tier < 2 else pts
        limits.append(np.array([q.min((0, 1)), q.max((0, 1))]))
    print('Cumulative triangles', counts)
    assert counts[0] < counts[1] < counts[2]
    assert all(n < limit for n, limit in zip(counts, (5400, 10800, 22700)))
    assert np.ptp(limits, axis=0).max() <= .02
    (a, b, lo), (c, d, hi) = limits[-1]
    assert lo == 0 and abs(hi-TOP) < .00001
    return dict(id=PLAN['id'], x=X, z=Z, groundM=G, heightM=TOP, foundationDepthM=B,
                triangles=counts, bounds=[round(float(v), 4) for v in (X+a, Z-d, X+c, Z-b)])


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = HERE.with_suffix('.blend'), HERE.with_suffix('.glb')
    kit.LAT, kit.LON = 8.97-Z/110601, -79.52+X/109967
    kit.TITLE, kit.ANGLE, kit.PALETTE = PLAN['title'], 0, COLORS
    kit.CREDIT = ' '.join((PLAN['credit'], PLAN['terrain']['credit'], PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'], 'See saloon.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w698721736 v3 | civic, 5 levels, flat roof | estimated height and facades'
    scene['Origin'] = f'{X}, {Z} | {G} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle Basilica threshold XZ ' + str(E['xz'])
    scene['BaseMetres'] = G
    for i, label in enumerate(NAMES, 1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (*xy(C, 6), 9), 44
                view.view_rotation = Vector((-V+.25*U, U+.25*V, -.16)).to_track_quat('-Z', 'Y')
    foundation()
    arcade()
    lobby()
    frame()
    elevations()
    rooftop()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris) == placement
    kit.export(tris)
    print('PLACEMENT', json.dumps(placement))


if __name__ == '__main__':
    build()
