"""Check source masks, crown setbacks and placement for the northern sample."""
import json
import unittest

import numpy as np
from shapely import LineString, Polygon, STRtree, contains_xy, distance, from_wkb, points, unary_union

from north import CACHE
from worldcover import SOURCE, tree_cover
from city import OUT, SIZE


def polygon(rings):
    return Polygon(rings[0],rings[1:])


class NorthernChecks(unittest.TestCase):
    region='north'
    cache=CACHE
    frame=None
    count=27481

    def test_cover_and_clearance(self):
        data=json.loads((OUT.parent/(self.region+'.json')).read_text())
        self.assertEqual(data['cover'],SOURCE)
        sha,rows=json.loads(self.cache.read_text())
        self.assertEqual(sha,data['source']['sha256'])
        wood=data['wood']
        trees=[]
        for key,count in wood['tiles'].items():
            tile=json.loads((OUT.parent/self.region/(key+'.json')).read_text())
            self.assertEqual(len(tile),count)
            self.assertTrue(all(key==f'{x//SIZE}_{z//SIZE}' for x,z,r,h in tile))
            trees.extend(tile)
        x,z,r,h=np.array(trees).T
        self.assertEqual(len(set(zip(x,z))),len(trees))
        self.assertEqual(len(trees),self.count)
        self.assertTrue(np.all((r>=35)&(r<=59)&(h>r)))
        axes=points(x,z)
        index=STRtree(axes)

        def clear(g,width=0):
            near=index.query(g,predicate='dwithin',distance=width/2+6)
            if near.size:
                gaps=distance(g,axes[near])-r[near]/10-width/2
                self.assertGreaterEqual(gaps.min(),0)

        trees=tree_cover(self.frame)
        osm=unary_union([from_wkb(g) for kind,ref,g in rows if kind=='wood' and ref in wood['sources']])
        allowed=osm.union(trees)
        self.assertTrue(np.all(contains_xy(allowed,x,z)))
        print('OSM woodland centres',int(contains_xy(osm,x,z).sum()),
              'WorldCover centres',int(contains_xy(trees,x,z).sum()))
        for kind,ref,g in rows:
            if kind=='clear':
                clear(from_wkb(g))
        streams=[] if self.region=='avenidas' else [data['stream']] if 'stream' in data else data['streams'].values()
        for stream in streams:
            clear(LineString(stream['points']),stream['width']+6)
        for way in data['ways']:
            clear(LineString([(u,v) for u,_,v in way['points']]),way.get('deckWidth',way['width']))
        for tile in json.loads((OUT/'manifest.json').read_text())['tiles']:
            content=json.loads((OUT/tile['file']).read_text())
            for _,width,_,path in content['roads']:
                clear(LineString(path),width)
            for _,_,_,rings in content['buildings']:
                clear(polygon(rings))
            for rings in content['water']:
                clear(polygon(rings))
        for items in json.loads((OUT.parent/'corridors.json').read_text()).values():
            for _,_,width,path in items:
                clear(LineString(path) if width else polygon(path),width)

    def test_no_ownership_collisions(self):
        keys=set(json.loads((OUT.parent/(self.region+'.json')).read_text())['wood']['tiles'])
        for name,k in [('north','wood'),('pacora','wood'),('west','wood'),('crossings','wood'),('centenario','forest')]:
            if name==self.region:
                continue
            prior=json.loads((OUT.parent/(name+'.json')).read_text())
            self.assertTrue(keys.isdisjoint(prior[k]['tiles']))


if __name__=='__main__':
    unittest.main()
