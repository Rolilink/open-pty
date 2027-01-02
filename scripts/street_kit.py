# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared street section, surfaces and export for the centre's street scenes.

Coordinates are local metres, east and south, with height up. A colour is
(family, hex) or (family, hex, finish). The Ground and Foliage families carry
a finish code in the vertex alpha and metre UVs. src/street_finish.js reads
both to draw joints, grain, grass and leaves without texture files. Other
viewers show the same geometry in flat colours.

Part, colour batching and export adapted from peatonal.py (GPL-3.0-or-later).
"""
from collections import Counter, defaultdict
import json
from math import ceil, cos, dist, hypot, sin, tau
from os import environ
from pathlib import Path
from random import Random
import struct
import subprocess

import bpy
from shapely import (LineString, Point, Polygon, STRtree, box,
                     constrained_delaunay_triangles, get_parts, line_merge, union_all)

ROOT = Path(__file__).resolve().parents[1]
PIN = '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55'
# Tenths survive every export format. Keep in step with src/street_finish.js.
GROUND = dict(plain=1, asphalt=.9, slab=.8, paver=.7, block=.6, broom=.5,
              grass=.4, soil=.3, tactile=.2, grate=.1, lane=0,
              # Half steps: herringbone brick, clay tiles, corrugated sheet and rubble masonry.
              brick=.65, teja=.55, zinc=.45, stone=.35)
FOLIAGE = dict(plain=1, leaf=.9, feather=.8, palm=.7, blade=.6, bark=.5)
# Above the viewer's street ribbons, which sit .35 to .43 m over the grade.
ROAD, WALK = .47, .61


def guard():
    for p in (ROOT/'.cache/PAUSE', Path(environ.get('OPEN_PTY_PAUSE', '.cache/PAUSE'))):
        if p.exists() or p.is_symlink():
            raise SystemExit('Paused')


def shift(p, a, along, across=0):
    return p[0]+a[0]*along-a[1]*across, p[1]+a[1]*along+a[0]*across


def axis(a, b):
    d = dist(a, b)
    return (b[0]-a[0])/d, (b[1]-a[1])/d


def polar(angle):
    return cos(angle), sin(angle)


def tone(code):
    return tuple(((int(code[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4))


def blend(a, b, t):
    """Mix two hex colours in display space."""
    return ''.join(f'{round(int(a[i:i+2], 16)*(1-t)+int(b[i:i+2], 16)*t):02x}' for i in (0, 2, 4))


def smooth(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


def polygons(shape):
    return [g for g in get_parts(shape) if g.geom_type == 'Polygon' and g.area > 1e-4]


def lines(shape):
    if shape.is_empty:
        return []
    parts = [g for g in get_parts(shape) if g.geom_type in ('LineString', 'LinearRing') and g.length > .02]
    return [g for g in get_parts(line_merge(union_all(parts))) if g.length > .02] if parts else []


def newell(points):
    n = [0, 0, 0]
    for p, q in zip(points, points[1:]+points[:1]):
        for k in range(3):
            i, j = (k+1) % 3, (k+2) % 3
            n[k] += (p[i]-q[i])*(p[j]+q[j])
    size = hypot(*n) or 1
    return [v/size for v in n]


def planar(points):
    """Metre UVs in the plane of a face. Vertical faces keep v upright."""
    nx, nz, ny = newell(list(points))
    flat = hypot(nx, nz)
    if flat < .05:
        return [(x, z) for x, z, _ in points]
    a = -nz/flat, nx/flat
    b = -ny*a[1], ny*a[0], flat
    return [(x*a[0]+z*a[1], x*b[0]+z*b[1]+y*b[2]) for x, z, y in points]


class Part:
    """Named editable part. Built in east, south, up and reflected on save."""
    def __init__(self, collection, name):
        self.collection, self.name, self.faces = collection, name, []

    def face(self, color, *points, uv=None):
        self.faces.append((color, points, uv))

    def solid(self, color, lo, hi, foot=True):
        if foot:
            self.face(color, *reversed(lo))
        self.face(color, *hi)
        for i in range(len(lo)):
            self.face(color, lo[i-1], lo[i], hi[i], hi[i-1])

    def post(self, color, p, q, bottom, top, r, tip, sides=6, foot=True):
        """Round or tapered member from p at bottom to q at top."""
        def section(c, h, radius):
            return [(*shift(c, polar(tau*i/sides), radius), h) for i in range(sides)]
        self.solid(color, section(p, bottom, r), section(q, top, tip), foot)

    def bar(self, color, p, a, length, width, bottom, top):
        """Box centred on p, with its length along the unit vector a."""
        corners = [shift(p, a, i*length/2, j*width/2)
                   for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.solid(color, [(*q, bottom) for q in corners], [(*q, top) for q in corners])

    def tube(self, color, path, r, sides=5):
        """Pipe through 3D points (x, z, h). Good for rails, hoops and limbs.
        r is one radius or a list with one radius per point."""
        radii = r if isinstance(r, (list, tuple)) else [r]*len(path)
        rings, side = [], None
        for i, p in enumerate(path):
            a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]
            size = dist(a, b)
            d = [(v-u)/size for u, v in zip(a, b)]
            # Carry the previous side along so bends never flip or pinch.
            if side is None:
                side = (1, 0, 0) if abs(d[0]) < .8 else (0, 1, 0)
            lean = sum(u*v for u, v in zip(side, d))
            side = [u-lean*v for u, v in zip(side, d)]
            size = hypot(*side)
            side = [v/size for v in side]
            up = [d[1]*side[2]-d[2]*side[1], d[2]*side[0]-d[0]*side[2], d[0]*side[1]-d[1]*side[0]]
            rings.append([tuple(p[k]+radii[i]*(cos(tau*j/sides)*side[k]+sin(tau*j/sides)*up[k])
                                for k in range(3)) for j in range(sides)])
        for a, b in zip(rings, rings[1:]):
            for j in range(sides):
                self.face(color, a[j-1], a[j], b[j], b[j-1])
        self.face(color, *reversed(rings[0]))
        self.face(color, *rings[-1])


class Scene:
    """One plan, its terrain, footprints and named parts."""
    def __init__(self, file, seed):
        guard()
        self.file = Path(file).resolve()
        self.id = self.file.stem
        self.plan = json.loads(self.file.with_suffix('.plan.json').read_bytes())
        assert self.plan['pin'] == PIN and self.plan['scene'] == self.id
        self.east, self.south = self.plan['base']
        self.data = self.plan['features']
        self.window = self.plan['window']
        self.frame = box(*self.window)
        self.rng = Random(seed)
        self.parts, self.counts = [], Counter()
        self.ramps, self.tables, self.detail = [], [], None
        # Halo so a sidewalk can finish just outside the survey window.
        west, north, east, south = self.window
        self.lattice = json.loads(subprocess.check_output(
            ['node', 'scripts/centro_grade.mjs', '--lattice',
             *map(str, (west-30, north-30, east+30, south+30))], cwd=ROOT))
        self.footprints, self.roads = {}, []
        for name in self.plan['tiles']:
            tile = json.loads((ROOT/f'public/city/{name}.json').read_bytes())
            for ref, height, _, rings, *_ in tile['buildings']:
                shape = Polygon(rings[0], rings[1:]).buffer(0)
                if shape.intersects(self.frame):
                    self.footprints[ref] = shape
            for way, width, _, pts in tile['roads']:
                line = LineString(pts)
                if line.intersects(self.frame):
                    self.roads.append((f'w{way}', width, line))
        self.buildings = union_all(list(self.footprints.values()))

    def part(self, collection, name):
        part = Part(collection, name)
        self.parts.append(part)
        return part

    # Terrain and finished levels ------------------------------------------
    def ground(self, x, z):
        """Viewer grade. Each 5 m cell is split from north-east to south-west."""
        g = self.lattice
        u, v = (x-g['west'])/5, (z-g['north'])/5
        i, j = int(u), int(v)
        a, b = u-i, v-j
        top, bottom = g['heights'][j:j+2]
        if a+b < 1:
            return top[i]*(1-a-b)+top[i+1]*a+bottom[i]*b
        return bottom[i+1]*(a+b-1)+top[i+1]*(1-b)+bottom[i]*(1-a)

    def ramp(self, p, flat=.9, fade=1.3):
        """Lower the sidewalk to the road around p."""
        self.ramps.append((p, flat, fade))

    def table(self, shape, fade=1.6):
        """Raise the road to the sidewalk inside a shape."""
        self.tables.append((shape, fade))

    def road_y(self, x, z):
        rise = max((1-smooth(s.distance(Point(x, z))/f) for s, f in self.tables), default=0)
        return self.ground(x, z)+ROAD+(WALK-ROAD-.015)*rise

    def walk_y(self, x, z):
        drop = max((1-smooth((dist(p, (x, z))-r)/f) for p, r, f in self.ramps), default=0)
        return self.ground(x, z)+WALK-(WALK-ROAD-.02)*drop

    # Surfaces -------------------------------------------------------------
    def sheet(self, part, color, shape, height, along=None, fine=None, offset=0, size=5):
        """Drape a polygon on the terrain facets.

        height is a function (x, z). along is a LineString that sets the
        paving direction, otherwise joints follow the map grid. fine is a
        geometry near which cells shrink to 1.25 m, e.g. around ramps.
        size is the cell in metres. Use multiples of 5 for distant levels only.
        """
        path = Frame(along) if along is not None else None
        for poly in polygons(shape):
            west, north, east, south = poly.bounds
            for i in range(int(west//size), int(east//size)+1):
                for j in range(int(north//size), int(south//size)+1):
                    cell = box(i*size, j*size, i*size+size, j*size+size)
                    if not poly.intersects(cell):
                        continue
                    n = 4 if fine is not None and fine.intersects(cell) else 1
                    for a in range(n):
                        for b in range(n):
                            s, x, z = size/n, (i+a/n)*size, (j+b/n)*size
                            for tri in ([(x, z), (x+s, z), (x, z+s)], [(x+s, z), (x+s, z+s), (x, z+s)]):
                                for piece in polygons(Polygon(tri).intersection(poly)):
                                    self._facets(part, color, piece, height, path, offset)

    def _facets(self, part, color, piece, height, path, offset):
        for tri in get_parts(constrained_delaunay_triangles(piece)):
            p, q, r = tri.exterior.coords[:3]
            cross = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if abs(cross) < 4e-4:
                continue
            ring = (p, q, r) if cross > 0 else (p, r, q)
            uv = path.unwrap(ring) if path else [(x-self.east, z-self.south) for x, z in ring]
            part.face(color, *[(x, z, height(x, z)+offset) for x, z in ring], uv=uv)

    def riser(self, part, color, shape, low, high, step=2.5):
        """Vertical face along lines, e.g. a kerb. Visible from both sides."""
        for line in lines(shape):
            n = max(1, ceil(line.length/step))
            stops = sorted({line.length*i/n for i in range(n+1)} |
                           {line.project(Point(p)) for p in line.coords[1:-1]})
            pts = [line.interpolate(s).coords[0] for s in stops]
            if line.is_ring:
                pts[-1] = pts[0]
            for s, t, p, q in zip(stops, stops[1:], pts, pts[1:]):
                a, b, c, d = low(*p), low(*q), high(*q), high(*p)
                if dist(p, q) < .015 or max(c-b, d-a) < .004:
                    continue
                c, d = max(c, b+.002), max(d, a+.002)
                part.face(color, (*p, a), (*q, b), (*q, c), (*p, d), uv=[(s, 0), (t, 0), (t, c-b), (s, d-a)])

    def zebra(self, part, center, a, length, width, color=('Ground', 'e9e6da', 'plain'),
              stripe=.45, gap=.55, height=None):
        """Crossing bars. a points along the walking direction, width is the
        extent along the traffic direction. Bars run with the traffic."""
        height = height or self.road_y
        n = int((length+gap)//(stripe+gap))
        start = -(n*(stripe+gap)-gap)/2
        for i in range(n):
            u = start+i*(stripe+gap)
            bar = Polygon([shift(center, a, u+s, v) for s, v in
                           ((0, -width/2), (stripe, -width/2), (stripe, width/2), (0, width/2))])
            self.sheet(part, color, bar, height, offset=.012)

    # Export ---------------------------------------------------------------
    def _distant_ground(self):
        """Coarse street and sidewalk surfaces for area floors, hidden below the near paving."""
        layout, count = self.plan.get('layout') or {}, 0
        for key, name, code, height in (('road', 'Base de calzadas', '8a5a4c', self.road_y), ('walk', 'Base de aceras', 'a8a49a', self.walk_y)):
            shape = union_all([Polygon(rings[0], rings[1:]).buffer(0) for rings in layout.get(key, [])])
            if shape.area > 1:
                part = self.part('Base lejana', name)
                self.sheet(part, ('Concrete', code), shape.simplify(.35).buffer(-.02), height, offset=-.22, size=10)
                count += len(part.faces)
        return count

    def _merge_shades(self, near=6):
        """Fold rare colours into a common one of the same finish within `near` of 255 per channel."""
        uses = Counter(face[0] for part in self.parts for face in part.faces)
        kept, fold = defaultdict(list), {}
        for color, _ in sorted(uses.items(), key=lambda row: (-row[1], row[0])):
            rgb = tuple(int(color[1][i:i+2], 16) for i in (0, 2, 4))
            group = kept[color[0], color[2:]]
            same = next((c for v, c in group if max(abs(a-b) for a, b in zip(v, rgb)) <= near), None)
            fold[color] = same or color
            if not same:
                group.append((rgb, color))
        for part in self.parts:
            part.faces = [(fold[face[0]], *face[1:]) for face in part.faces]

    def build(self, scope, limit=90000, far_limit=6000, distant=0):
        """Save the scene. distant: how many of the tallest middle parts also stay in the far mesh."""
        guard()
        self._merge_shades()
        # The shared street base comes on top of the scene's own budget.
        far_limit += self._distant_ground()
        tops = {p.name: max(q[2] for f in p.faces for q in f[1]) for p in self.parts if p.faces}
        if not any(p.faces and p.name.startswith('Mid ') for p in self.parts):
            # A scene without middle parts shows its lightest close detail there.
            light = min((p for p in self.parts if p.faces and p.name.startswith('Near ')), key=lambda p: len(p.faces))
            tops['Mid '+light.name[5:]] = tops.pop(light.name)
            light.name = 'Mid '+light.name[5:]
        middle = sorted((p for p in self.parts if p.faces and p.name.startswith('Mid ')), key=lambda p: -tops[p.name])
        # Keep the lightest part back, so the middle mesh always adds something.
        light = min(middle, key=lambda p: len(p.faces))
        middle.remove(light)
        middle.append(light)
        reach = max(h for name, h in tops.items() if not name.startswith(('Near ', 'Mid ')))
        for i, part in enumerate(middle):
            # The far silhouette ends within a metre of the real top.
            if i >= min(distant, len(middle)-1) and reach > max(tops.values())-1:
                break
            reach = max(reach, tops[part.name])
            part.name = part.name[4:]
        assert reach > max(tops.values())-1, 'The tallest near part needs a middle part under it'
        credit = (f'Open PTY • {self.plan["title"]} CC BY 4.0 • '
                  '© OpenStreetMap contributors ODbL 1.0')
        families = sorted({face[0][0] for part in self.parts for face in part.faces})
        assert len(families) <= 4, families
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.unit_settings.system = 'METRIC'
        scene['credit'], scene['scope'], scene['base'] = credit, scope, self.plan['base']
        bpy.context.preferences.filepaths.save_version = 0
        bpy.context.preferences.filepaths.file_preview_type = 'NONE'
        # Factory workspaces include a file browser with a machine-specific path.
        for screen in bpy.data.screens:
            for panel in screen.areas:
                for space in panel.spaces:
                    if space.type == 'FILE_BROWSER' and space.params:
                        space.params.directory = b'/' * len(space.params.directory)
                        space.params.directory = b'//'
        blend, export = self.file.with_suffix('.blend'), self.file.with_suffix('.glb')
        assert not blend.is_symlink() and not export.is_symlink()
        heights = [p[2] for part in self.parts for _, face, _ in part.faces for p in face]
        datum = min(heights)
        scene['groundM'], scene['heightM'] = datum, max(heights)-datum
        materials, collections, lod = {}, {}, Counter()
        batches = defaultdict(list)
        names = set()
        # Parts may share a hidden face, e.g. a party wall. The part that stays longest keeps it.
        owned = set()
        for part in sorted(self.parts, key=lambda p: (p.name.startswith('Near '), p.name.startswith('Mid '))):
            kept = []
            for color, face, uv in part.faces:
                key = color[0], frozenset(struct.pack('3f', *p) for p in face)
                if key not in owned:
                    owned.add(key)
                    kept.append((color, face, uv))
            part.faces = kept
        for part in self.parts:
            if not part.faces:
                continue
            assert part.name not in names, 'Duplicate part '+part.name
            names.add(part.name)
            if part.collection not in collections:
                collections[part.collection] = bpy.data.collections.new(part.collection)
                scene.collection.children.link(collections[part.collection])
            vertices, faces, slots, kept = {}, [], {}, {}
            for color, face, uv in part.faces:
                corners = [(x-self.east, self.south-z, h-datum) for x, z, h in reversed(face)]
                # Abutting boxes share a hidden end face. Keep one copy, and no stray corners.
                if len(set(corners)) == len(corners) and frozenset(corners) not in kept:
                    kept[frozenset(corners)] = color, face, uv
                    slots.setdefault(color, len(slots))
                    faces.append([vertices.setdefault(c, len(vertices)) for c in corners])
            part.faces = list(kept.values())
            mesh = mesh_object(part.name, collections[part.collection], list(vertices), faces)
            for key in slots:
                if key not in materials:
                    materials[key] = material(' '.join(key), (*tone(key[1]), 1))
                mesh.materials.append(materials[key])
            for polygon, (key, _, _) in zip(mesh.polygons, part.faces):
                polygon.material_index = slots[key]
            mesh.calc_loop_triangles()
            loops = mesh.loops
            for tri in mesh.loop_triangles:
                color, points, uv = part.faces[tri.polygon_index]
                assert tri.area > 1e-7, part.name
                family, finish = color[0], 1
                maps = None
                if family in ('Ground', 'Foliage'):
                    finish = (GROUND if family == 'Ground' else FOLIAGE)[color[2] if len(color) > 2 else 'plain']
                    flat = list(reversed(uv or planar(points)))
                    first = mesh.polygons[tri.polygon_index].loop_start
                    maps = [flat[i-first] for i in tri.loops]
                batches[family].append((tuple(tuple(mesh.vertices[loops[i].vertex_index].co) for i in tri.loops),
                                        (*tone(color[1]), finish), maps))
            n = len(mesh.loop_triangles)
            lod['near'] += n
            if not part.name.startswith('Near '):
                lod['mid'] += n
                if not part.name.startswith('Mid '):
                    lod['far'] += n
        print(self.id, 'triangles', dict(lod), dict(self.counts))
        heavy = Counter({p.name: sum(len(f[1])-2 for f in p.faces) for p in self.parts}).most_common(7)
        print('largest', *[f'{name} {n},' for name, n in heavy])
        assert lod['near'] <= limit and lod['far'] <= far_limit, 'Triangle budget'
        guard()
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=False, copy=True)
        # Near GLB: one primitive per family with linear vertex colours.
        bpy.ops.wm.read_factory_settings(use_empty=True)
        repeated = 0
        for family, triangles in sorted(batches.items()):
            vertices, faces, colors, maps, seen = {}, [], [], [], set()
            for points, rgba, uv in triangles:
                ids = [vertices.setdefault(p, len(vertices)) for p in points]
                if frozenset(ids) in seen:
                    # Two outlines can meet in one triangle. Give the second its own corners.
                    repeated += 1
                    ids = [vertices.setdefault((*p, repeated), len(vertices)) for p in points]
                seen.add(frozenset(ids))
                faces.append(ids)
                colors.extend(rgba*3)
                if uv:
                    maps.extend(v for pair in uv for v in pair)
            mesh = mesh_object(family, bpy.context.scene.collection, [p[:3] for p in vertices], faces)
            mesh.materials.append(material(family, (1, 1, 1, 1)))
            attr = mesh.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='CORNER')
            attr.data.foreach_set('color', colors)
            mesh.color_attributes.active_color = attr
            if maps:
                mesh.uv_layers.new(name='UVMap').data.foreach_set('uv', maps)
        guard()
        bpy.ops.export_scene.gltf(filepath=str(export), export_format='GLB', export_copyright=credit,
                                  export_vertex_color='ACTIVE', export_texcoords=True,
                                  # Viewers shade faces without normals flat, so vertices can be shared.
                                  export_normals=False,
                                  export_animations=False, export_yup=True)
        raw = export.read_bytes()
        doc = json.loads(raw[20:20+int.from_bytes(raw[12:16], 'little')])
        primitives = [p for m in doc['meshes'] for p in m['primitives']]
        assert len(primitives) == len(families) and all('COLOR_0' in p['attributes'] for p in primitives)
        assert not doc.get('images') and not doc.get('textures')
        assert sum(doc['accessors'][p['indices']]['count'] for p in primitives) == lod['near']*3
        assert repeated < 120, f'{repeated} repeated triangles'
        result = dict(groundM=datum, heightM=round(max(heights)-datum, 5), triangles=dict(lod))
        cache = ROOT/'.cache'
        cache.mkdir(exist_ok=True)
        (cache/f'{self.id}-built.json').write_text(json.dumps(result)+'\n')
        print(self.id, json.dumps(result), f'{len(raw)/1e6:.1f} MB')
        return result


class Frame:
    """Distance along and across a street axis, for paving that follows it."""
    def __init__(self, line):
        self.line = line
        pts = list(line.coords)
        self.segments = [(p, q, axis(p, q), dist(p, q)) for p, q in zip(pts, pts[1:]) if dist(p, q) > .01]
        self.starts = [sum(s[3] for s in self.segments[:i]) for i in range(len(self.segments))]
        self.tree = STRtree([LineString(s[:2]) for s in self.segments])

    def unwrap(self, ring):
        # One segment per face keeps joints straight across the whole face.
        x, z = (sum(p[k] for p in ring)/len(ring) for k in (0, 1))
        i = int(self.tree.nearest(Point(x, z)))
        p, _, a, _ = self.segments[i]
        return [(self.starts[i]+(u-p[0])*a[0]+(v-p[1])*a[1], (v-p[1])*a[0]-(u-p[0])*a[1]) for u, v in ring]

    def at(self, s, across=0):
        """Point and direction at a distance along the axis."""
        for start, (p, _, a, size) in zip(self.starts, self.segments):
            if s <= start+size or (p, a) == (self.segments[-1][0], self.segments[-1][2]):
                return shift(p, a, s-start, across), a

    @property
    def length(self):
        return self.starts[-1]+self.segments[-1][3]


def material(name, rgba):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    mat.diffuse_color = rgba
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = rgba
    shader.inputs['Roughness'].default_value = .2 if name.startswith('Glass') else .5 if name.startswith('Metal') else .85
    mat.use_backface_culling = False
    return mat


def mesh_object(name, collection, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    assert not mesh.validate(), name
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return mesh
