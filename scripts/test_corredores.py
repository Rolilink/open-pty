"""Check the serialized outlet and crown setbacks across base tile boundaries."""
import json
import unittest

import numpy as np
from shapely import (LineString, Polygon, STRtree, contains_xy, distance,
                     from_wkb, points, unary_union)
from city import OUT, SIZE
from woodland import CACHE


def read(path):
    return json.loads(path.read_text())


def polygon(rings):
    return Polygon(rings[0],rings[1:])


data=read(OUT.parent/'crossings.json')
outlet=data['outlet']
river=unary_union([polygon(shape) for shapes in outlet['tiles'].values() for shape in shapes])


class Crossings(unittest.TestCase):
    def test_river(self):
        self.assertEqual(set(outlet['tiles']),{'1_-3','2_-3'})
        self.assertEqual(river.geom_type,'Polygon')
        self.assertTrue(river.is_valid)
        self.assertGreater(river.area,18000)
        self.assertEqual([f['id'] for f in outlet['flats']],[1478721556,1478721557])
        for flat in outlet['flats']:
            self.assertTrue(river.disjoint(polygon(flat['rings'])))

    def test_exclusions(self):
        self.check_woods(data,1028,-1402,-7640,325)

    def test_dorado(self):
        self.check_woods(read(OUT.parent/'west.json'),1015,-2338,-3957,405)

    def check_woods(self,data,count,cx,cz,radius):
        wood=data['wood']
        trees=[]
        for key,rows in wood['tiles'].items():
            self.assertTrue(all(key==f'{x//SIZE}_{z//SIZE}' for x,z,r,h in rows))
            trees.extend(rows)
        x,z,r,h=np.array(trees).T
        self.assertEqual(len(set(zip(x,z))),count)
        self.assertTrue(np.all((r>=35)&(r<=59)&(h>r)))
        self.assertTrue(np.all(np.hypot(x-cx,z-cz)+r/10<=radius))
        axes=points(x,z)
        index=STRtree(axes)

        def clear(shape,width=0):
            near=index.query(shape,predicate='dwithin',distance=width/2+6)
            if near.size:
                gaps=distance(shape,axes[near])-r[near]/10-width/2
                self.assertGreaterEqual(gaps.min(),0)

        sha,rows=read(CACHE)
        self.assertEqual(sha,data['source']['sha256'])
        domain=unary_union([from_wkb(g) for kind,ref,g in rows if kind=='wood' and ref in wood['sources']])
        self.assertTrue(np.all(contains_xy(domain,x,z)))
        clear(domain.boundary)
        for kind,ref,g in rows:
            if kind=='clear':
                clear(from_wkb(g))
        for road in data['ways']:
            clear(LineString([(x,z) for x,y,z in road['points']]),road['width'])
        for items in read(OUT.parent/'corridors.json').values():
            for _,ref,width,shape in items:
                clear(LineString(shape) if width else polygon(shape),width)
        for t in read(OUT/'manifest.json')['tiles']:
            tile=read(OUT/t['file'])
            for ref,width,bridge,coords in tile['roads']:
                axis=LineString(coords)
                clear(axis,width)
                if not bridge:
                    self.assertGreater(river.distance(axis),width/2,ref)
            for ref,_,_,rings in tile['buildings']:
                footprint=polygon(rings)
                self.assertTrue(river.disjoint(footprint),ref)
                clear(footprint)
            for shape in tile['water']:
                clear(polygon(shape))


if __name__=='__main__':
    unittest.main()
