"""Audit the serialized corridor independently of tile ownership and rendering."""
import json
import unittest

import numpy as np
from shapely import (LineString, Polygon, STRtree, distance, from_wkb, get_parts,
                     points, contains_xy, unary_union)
from city import OUT, SIZE
from routes import public
from woodland import CACHE


def read(path):
    return json.loads(path.read_text())


data=read(OUT.parent/'centenario.json')


def line(w):
    return LineString([(x,z,y) for x,y,z in w['points']])


class CorridorChecks(unittest.TestCase):
    def test_access_filter(self):
        self.assertTrue(public({'highway':'primary'}))
        for key,value in [('access','private'),('vehicle','destination'),('motorcar','delivery'),
                          ('access','customers'),('motor_vehicle','no'),('service','loading_dock'),
                          ('motor_vehicle:conditional','no @ (Mo-Fr)'),('oneway','reversible')]:
            self.assertFalse(public({key:value}))

    def test_interchange_levels(self):
        crossings={}
        ways=data['ways']
        axes=[line(w) for w in ways]
        for i,a in enumerate(axes):
            for j,b in enumerate(axes[:i]):
                for pt in get_parts(a.intersection(b)):
                    if pt.is_empty:
                        continue
                    self.assertEqual(pt.geom_type,'Point')
                    gap=a.interpolate(a.project(pt)).z-b.interpolate(b.project(pt)).z
                    if abs(gap)<.01:
                        continue
                    top,bottom=(i,j) if gap>0 else (j,i)
                    self.assertTrue(ways[top]['bridge'])
                    self.assertFalse(ways[bottom]['bridge'])
                    self.assertGreater(abs(gap)-1.65,4.5)
                    crossings[ways[top]['id'],ways[bottom]['id']]=abs(gap)
        self.assertEqual(set(crossings),{
            (82586159,147614169),(160390030,1262721248),
            (147613382,620964324),(147613383,620964324),
            (147613382,1336586039),(147613383,1336586039)})

    def test_all_crowns(self):
        trees=[]
        for key,n in data['forest']['tiles'].items():
            rows=read(OUT.parent/'woodland'/(key+'.json'))
            self.assertEqual(n,len(rows))
            self.assertTrue(all(key==f'{x//SIZE}_{z//SIZE}' for x,z,r,h in rows))
            trees.extend(rows)
        x,z,r,h=np.array(trees).T
        self.assertEqual(len(set(zip(x,z))),40837)
        self.assertTrue(np.all((r<=59)&(r>=35)&(h>r)))
        axes=points(x,z)
        index=STRtree(axes)
        def check(shape,margin=0):
            ids=index.query(shape,predicate='dwithin',distance=margin+6)
            if ids.size:
                gaps=distance(shape,axes[ids])-r[ids]/10-margin
                k=ids[gaps.argmin()]
                self.assertGreaterEqual(gaps.min(),0,(x[k],z[k]))
        sha,rows=read(CACHE)
        self.assertEqual(sha,data['source']['sha256'])
        wood=[]
        for kind,ref,shape in rows:
            if kind=='clear':
                check(from_wkb(shape))
            elif ref in data['forest']['sources']:
                wood.append(from_wkb(shape))
        domain=unary_union(wood)
        self.assertTrue(np.all(contains_xy(domain,x,z)))
        check(domain.boundary)
        for w in data['ways']:
            check(line(w),w['width']/2)
        for t in read(OUT/'manifest.json')['tiles']:
            tile=read(OUT/t['file'])
            for ref,width,bridge,coords in tile['roads']:
                check(LineString(coords),width/2)
            for rings in tile['water']+[b[3] for b in tile['buildings']]:
                check(Polygon(rings[0],rings[1:]))
        for items in read(OUT.parent/'corridors.json').values():
            for _,ref,width,shape in items:
                check(LineString(shape) if width else Polygon(shape[0],shape[1:]),width/2)


if __name__=='__main__':
    unittest.main()
