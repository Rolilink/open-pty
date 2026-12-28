"""C3 and S3 have a separate tree resource, merged with earlier inline trees."""
import json
import unittest

from shapely import LineString, Point, Polygon, STRtree, points
import test_north
from city import OUT
from avenidas import CACHE, FRAME


class AvenueChecks(test_north.NorthernChecks):
    region='avenidas'
    cache=CACHE
    frame=FRAME
    count=3058

    def test_offset_supports(self):
        rows=json.loads((OUT.parent/'avenidas.json').read_text())['ways']
        refs={w['id'] for w in rows}
        obstacles=[]
        for tile in json.loads((OUT/'manifest.json').read_text())['tiles']:
            content=json.loads((OUT/tile['file']).read_text())
            for ref,width,_,coords in content['roads']:
                if ref not in refs:
                    obstacles.append((LineString(coords),width/2))
            for _,_,_,rings in content['buildings']:
                obstacles.append((Polygon(rings[0],rings[1:]),0))
        index=STRtree([g for g,r in obstacles])
        axes={w['id']:LineString([(x,z) for x,y,z in w['points']]) for w in rows}
        count=0
        for w in rows:
            g=axes[w['id']]
            for s,o in w.get('singlePiers',[]):
                a,b,c=[g.interpolate(s+t) for t in (-.5,0,.5)]
                pt=Point(b.x-(c.y-a.y)*o,b.y+(c.x-a.x)*o)
                for k in index.query(pt,predicate='dwithin',distance=24):
                    shape,r=obstacles[k]
                    self.assertGreater(shape.distance(pt)-r,1.3)
                for other in rows:
                    if other!=w:
                        self.assertGreater(axes[other['id']].distance(pt)-other['width']/2,1.3)
                count+=1
        self.assertEqual(count,19)

    def test_no_ownership_collisions(self):
        files=json.loads((OUT.parent/'avenidas.json').read_text())['wood']['tiles']
        for name,key in [('north','wood'),('pacora','wood'),('centenario','forest'),('crossings','wood')]:
            layer=json.loads((OUT.parent/(name+'.json')).read_text())
            self.assertTrue(set(files).isdisjoint(layer[key]['tiles']))
        inline=json.loads((OUT.parent/'west.json').read_text())['wood']['tiles']
        def centers(groups):
            return points([(x,z) for trees in groups for x,z,_,_ in trees])
        index=STRtree(centers(inline.values()))
        fresh=centers(json.loads((OUT.parent/'avenidas'/(key+'.json')).read_text()) for key in files)
        self.assertEqual(index.query(fresh,predicate='dwithin',distance=12).size,0)


if __name__=='__main__':
    unittest.main()
