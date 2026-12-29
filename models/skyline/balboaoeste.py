"""Avenida Balboa, four inland walks from Calle 27 Este to the service stub.

.venv-blender/bin/python -B models/skyline/balboaoeste.py
Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
Estimated ground from modified Copernicus WorldDEM-30. See adjacent plan
for notices, versioned observations and the separate design assumptions.
"""
import json
import subprocess
from os import getenv
from math import ceil, cos, dist, floor, sin, tau
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
SITE = "balboaoeste"


def active():
    for pause in (REPO/".cache/PAUSE", Path(getenv("OPEN_PTY_PAUSE", REPO/".cache/PAUSE"))):
        if pause.exists() or pause.is_symlink():
            raise SystemExit("Project pause")


active()
import point as kit  # Shared Blender writer used by cinta and balboasur.
from point import Part

PLAN = json.loads((ROOT/f"{SITE}.plan.json").read_text())
X, Z = PLAN["base"]
RENDER = PLAN["roadRendering"]
LABELS = ("Office Center", "Calle 26 a Calle 25", "Calle 25 a Calle 24A", "The Sands")
COLLECTIONS = (*LABELS, "Juntas y sumideros", "Faroles y bolardos", "Jardineras")
PALETTE = {
    "Oyster": ("Concrete", "e1dacc"), "Salt": ("Concrete", "ede6d6"),
    "Wheat": ("Concrete", "d6c9b5"), "Grain": ("Concrete", "b9afa0"),
    "Slate": ("Concrete", "808886"), "Sawcut": ("Concrete", "938d82"),
    "Fired": ("Concrete", "b96e4c"), "Buff": ("Concrete", "dea45e"),
    "Dot": ("Concrete", "f1c982"), "Sea": ("Paint", "327772"),
    "Ink": ("Metal", "273e42"), "Pewter": ("Metal", "506468"),
    "Nickel": ("Metal", "b4bdb7"), "Lens": ("Glass", "fff3cc"),
    "Bark": ("Concrete", "886047"), "Soil": ("Concrete", "57453b"),
    "Fern": ("Paint", "317051"), "Leaf": ("Paint", "569252"),
    "Tip": ("Paint", "87ae52"),
}


def terrain():
    # The regular cinta_ground window ends at -1850. Evaluate the same
    # engine on a small aligned window spanning both sides of that limit.
    script = """
    import {readFileSync} from 'node:fs'
    import {createHash} from 'node:crypto'
    import {makeTerrain} from './src/relief.js'
    import {cutTerrain} from './src/centenario.js'
    import {nativePads} from './src/metro.js'
    const data=readFileSync('public/relief/heights.bin')
    const info=JSON.parse(readFileSync('public/relief/grid.json'))
    const buf=data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength)
    const height=cutTerrain(makeTerrain(info,buf,nativePads()),[])
    const rows=[]
    for(let z=670;z<=1000;z+=5){
      const row=[]
      for(let x=-1880;x<=-1680;x+=5) row.push(height(x,z))
      rows.push(row)
    }
    console.log(JSON.stringify([createHash('sha256').update(data).digest('hex'),rows]))
    """
    digest, rows = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", script], cwd=REPO))
    assert digest == PLAN["terrain"]["releasedGridSha256"]

    def grade(p):
        u, v = (X+p[0]+1880)/5, (Z-p[1]-670)/5
        i, j = floor(u), floor(v)
        assert 0 <= i < len(rows[0])-1 and 0 <= j < len(rows)-1
        a, b = u-i, v-j
        north, south = rows[j:j+2]
        return (north[i]*(1-a-b)+north[i+1]*a+south[i]*b if a+b < 1 else
                south[i+1]*(a+b-1)+south[i]*(1-a)+north[i+1]*(1-b))
    return grade


def shift(p, d, r):
    return p[0]+d[0]*r, p[1]+d[1]*r


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def difference(a, b):
    return a[0]-b[0], a[1]-b[1]


def unit(a, b):
    return tuple(c/dist(a,b) for c in difference(b,a))


def clamp(t):
    return min(1, max(0, t))


def local(p):
    return p[0]-X, Z-p[1]


def segment(key, indices):
    pts = PLAN["features"][key]["p"]
    return [local([round(c,2) for c in pts[i]]) for i in indices]


class Run:
    """s follows the avenue southwest, v points inland, both in metres."""
    def __init__(self, k, grade):
        self.k, self.grade = k, grade
        self.name = LABELS[k]
        a, b = segment("w265170931", RENDER["avenueSegments"][int(k == 3)])
        self.axis = unit(a,b)
        self.inland = self.axis[1], -self.axis[0]
        self.origin = a
        ends = ("w28878268","w28878300","w28878302","w563396145","w1590484269")[k:k+2]
        self.ends = []
        for key, sign in zip(ends, (1,-1)):
            c, d = segment(key, RENDER["sideSegments"][key])
            road = unit(c,d)
            normal = dot(road,self.inland)
            skew = dot(road,self.axis)/normal
            width = RENDER["widthM"][PLAN["features"][key]["t"]["highway"]]
            # Parallel to the actual street edge even at the oblique stub.
            s = self.station(c)-skew*dot(difference(c,a),self.inland)
            gap = .10 if key=="w28878302" else .008 if width==4 else .028
            s += sign*(width/2+gap)/normal
            self.ends.append((s,skew,.32+.015*width))
        self.start, self.end = (s+7*skew for s,skew,_ in self.ends)
        self.cross = self.station(local(PLAN["features"]["w300746748"]["p"][0]))
        self.tree = self.station(local(PLAN["features"]["n6545724489"]["p"]))
        self.lot = self.station(local(PLAN["features"]["w697814232"]["p"][5]))

    def station(self, p):
        return dot(difference(p,self.origin),self.axis)

    def xy(self, s, v):
        slope = (self.ends[0][1]*clamp(1-(s-self.start)/7) +
                 self.ends[1][1]*clamp(1-(self.end-s)/7))
        return shift(shift(self.origin,self.axis,s+(v-7)*slope),self.inland,v)

    def limits(self, s):
        # Circular return into each side street. Set back from the fence
        # and the mapped tree, leaving a continuous clear walking course.
        d = min(s-self.start,self.end-s)
        inset = .91-(.91**2-max(0,.91-d)**2)**.5 if d>0 else .91
        if self.k == 2:
            inset += .98*clamp((2.35-abs(s-self.tree))/1.55)
        rear = (8.06+1.85*clamp((self.lot-1-s)/8), 8.92, 8.77, 10.32)[self.k]
        return 5.21+inset, rear

    def lift(self, s, v):
        d = min(s-self.start,self.end-s)
        road = self.ends[int(s-self.start > self.end-s)][2]
        if road < .4:
            road += .027*clamp((9.88-v)/4.67)
        top = .61-.01*(v-5.21)
        # Keep the interior through route above the lowered avenue lip.
        if self.k == 2:
            f = clamp((3.65-abs(s-self.cross))/2.4)*clamp((7.55-v)/2.22)
            top += (.477-top)*f
        return road+.01+(top-road-.01)*clamp((d-.32)/3.52)

    def stations(self):
        tips = (0,.07,.23,.48,.91,1.78,2.83,3.84,7)
        cuts = [self.start+t for t in tips]+[self.end-t for t in tips]
        if self.k == 0:
            cuts += [self.lot-9,self.lot-1]
        if self.k == 2:
            cuts += [self.cross+i for i in (-3.65,-1.25,0,1.25,3.65)]
            cuts += [self.tree+i for i in (-2.35,-.8,.8,2.35)]
        cuts.sort()
        yield cuts[0]
        for a,b in zip(cuts,cuts[1:]):
            n = ceil((b-a)/2.35)
            yield from (a+(b-a)*i/n for i in range(1,n+1))

    def row(self, s):
        front, rear = self.limits(s)
        row = []
        for v in (front,front+.19,front+.77,rear-.44,rear-.32,rear):
            p = self.xy(s,v)
            row.append((*p,self.grade(p)+self.lift(s,v)))
        return row


def surface(a,b,i,u,v,h):
    # Interpolate on the same two triangles as the slab below the trim.
    p,q,r,t = a[i],a[i+1],b[i+1],b[i]
    if u <= v:
        pt = tuple((1-v)*x+(v-u)*y+u*z for x,y,z in zip(p,q,r))
    else:
        pt = tuple((1-u)*x+(u-v)*y+v*z for x,y,z in zip(p,t,r))
    return (*pt[:2],pt[2]+h)


def strip(part,color,a,b,i,u,w,l,r,h):
    part.face(color,*(surface(a,b,i,x,y,h) for x,y in ((u,l),(u,r),(w,r),(w,l))))


def foundation(run, obj, stations, rows, joins):
    # Close the perimeter over the existing lower shoulder ribbons. A
    # recessed supporting skirt starts beyond the shoulder and meets soil.
    ring = [(s,row[-1]) for s,row in zip(stations,rows)]
    ring += [(run.end,rows[-1][i]) for i in (4,3,2,1)]
    ring += [(s,row[0]) for s,row in zip(stations[::-1],rows[::-1])]
    ring += [(run.start,rows[0][i]) for i in (1,2,3,4)]
    bands = []
    for s,p in ring:
        front,rear = run.limits(s)
        v = dot(difference(p,run.origin),run.inland)
        u = s+1.10*clamp(1-(s-run.start)/7)
        u -= (.045 if run.k==3 else 1.10)*clamp(1-(run.end-s)/7)
        q = run.xy(u,v+.74*(rear-v)/(rear-front)-.045*(v-front)/(rear-front))
        def bottom(x):
            depth = dot(difference(x,run.origin),run.inland)
            stub = clamp((depth-5.94)/.64) if run.k==3 and s>run.end-4 else 0
            return run.grade(x)+.406-.050*stub
        bands.append([p,(*p[:2],bottom(p)),(*q,bottom(q)),(*q,run.grade(q)-.065)])
    for i,b in enumerate(bands):
        a = bands[i-1]
        for j,tone in enumerate(("Grain","Slate","Slate")):
            if j==0 and (a[0],b[0]) in joins:
                obj.face(tone,a[1],b[1],b[0])
                chain = [b[0],*reversed(joins[a[0],b[0]]),a[0]]
                for p,q in zip(chain,chain[1:]):
                    obj.face(tone,a[1],p,q)
            else:
                obj.face(tone,a[j],a[j+1],b[j+1],b[j])
    # Close underground with strips between corresponding skirt vertices.
    n = len(rows)
    for j in range(n-1):
        left = [j,2*n+3-j]
        right = [2*n+2-j,j+1]
        if j == 0:
            left = [0,-1,-2,-3,-4,-5]
        if j == n-2:
            right = list(range(n+4,n-2,-1))
        pts = [bands[idx][-1] for idx in left+right]
        if len(pts)==4:
            obj.face("Slate",*pts)
        else:
            centre = tuple(sum(coords)/len(pts) for coords in zip(*pts))
            for k,p in enumerate(pts):
                obj.face("Slate",centre,pts[k-1],p)


LIGHTS = ((13,47),(13,45),(18,49),(14,43,72,101))
POTS = ((23,), (28,), (39,), (28,57,87))


def paving(run):
    k = run.k
    deck = Part(k+1, run.name+" | concrete panels")
    curb = Part(k+1, run.name+" | returns and recessed plinth")
    pads = Part(k+1, run.name+" | dropped landings")
    tactile = Part(k+1, "Near "+run.name+" | tactile studs")
    seams = Part(5, "Mid "+run.name+" | transverse joints")
    reveals = Part(5, "Near "+run.name+" | fine joints")
    grates = Part(5, "Mid "+run.name+" | drain frames")
    slots = Part(5, "Near "+run.name+" | iron slots")
    ss = list(run.stations())
    rows = [run.row(s) for s in ss]
    # Split only the rear course and its fascia at the connection vertices.
    # The deck, kerb and seam stations otherwise keep their original layout.
    site = {0:"officecenter",3:"sands"}.get(k)
    joins = approach(run,site,rows) if site else {}
    foundation(run,curb,ss,rows,joins)
    last = run.start-7
    for j,(s,t) in enumerate(zip(ss,ss[1:])):
        a,b = rows[j:j+2]
        mid = (s+t)/2
        d = min(mid-run.start,run.end-mid)
        apron = k==2 and abs(mid-run.cross)<1.25
        field = ("Oyster","Salt","Oyster","Wheat","Oyster")[j%5]
        border = ("Fired","Slate","Fired","Slate")[k]
        tones = ["Salt","Grain" if j%3 else "Wheat",field,border,"Wheat"]
        if d < .23:
            tones = ["Salt"]*5
        def clear(position):
            return (all(abs(position-run.start-o)>.52 for o in POTS[k]) and
                    all(abs(position-run.start-o)>.20 for o in LIGHTS[k]))
        for i,color in enumerate(tones):
            warn = (i==2 and .23<d<.91) or (apron and i==1)
            part = pads if warn else curb if i==0 or d<.23 else deck
            if warn:
                color = "Buff"
                count = 6 if apron else 10
                for m in range(count):
                    for l in (.29,.71):
                        u,v = ((m+.5)/count,l) if apron else (l,(m+.5)/count)
                        p = surface(a,b,i,u,v,.005)
                        tactile.face("Dot",*((p[0]+.043*cos(r*tau/6),
                                              p[1]+.043*sin(r*tau/6),p[2]) for r in range(6)))
            chain = [a[i+1],*joins.get((a[i+1],b[i+1]),()),b[i+1]]
            for p,q in zip(chain,chain[1:]):
                part.face(color,a[i],p,q)
            part.face(color,a[i],b[i+1],b[i])
            if d>1 and not apron and (i>2 or clear(s)):
                # Stop applied joints 32 mm short of the two flush joins.
                stop = .9 if i==4 and site and (a[-1],b[-1]) in joins else 1
                strip(seams,"Sawcut",a,b,i,0,.021/(t-s),0,stop,.006)
        # Omit fine strips where angled panels bend at the approach.
        bend = k==2 and (abs(mid-run.cross)<4 or abs(mid-run.tree)<3)
        if d>3 and not bend and t-s>.9:
            strip(reveals,"Sawcut",a,b,2,.021/(t-s),1,.495,.505,.008)
            open_bay = all(abs(mid-run.start-o)>1.6 for o in LIGHTS[k]+POTS[k])
            if open_bay and mid-last>18 and t-s>1.4 and (k!=2 or abs(mid-run.tree)>3):
                last = mid
                strip(grates,"Pewter",a,b,1,.27,.73,.11,.89,.009)
                for m in range(8):
                    u = .298+m*.052
                    strip(slots,"Ink",a,b,1,u,u+.037,.2,.80,.016)
            else:
                for u in (.33,.66):
                    if clear(s+u*(t-s)):
                        strip(reveals,"Sawcut",a,b,1,u,u+.017/(t-s),0,1,.007)
    for obj in (deck,curb,pads,tactile,seams,reveals,grates,slots):
        obj.finish()


def approach(run, site, paving_rows):
    """Fit a narrow sloping panel to the existing rear polyline and plinth."""
    data = PLAN["approaches"][site]
    part = Part(run.k+1,run.name+" | estimated landing connection")
    a,b = [local(p) for p in data["walkEdge"]]
    c,d = [local(p) for p in data["thresholdEdge"]]
    landing = data["modelBaseM"]+data["localLandingM"]
    start,end = run.station(a),run.station(b)
    assert start>end
    # Keep each original paving vertex across the mouth. The rear edge
    # heights between vertices follow the slab triangles, not fresh DEM taps.
    rear = [row[-1] for row in paving_rows]
    axis = [run.station(p) for p in rear]
    cuts = [0,.5,1]+[(s-start)/(end-start) for s in axis if end<s<start]

    def mix(p,q,f):
        return tuple(x+f*(y-x) for x,y in zip(p,q))

    cuts.sort()
    centre = cuts.index(.5)
    joins = {}
    columns = []
    for f in cuts:
        s = start+(end-start)*f
        i = next(j for j in range(1,len(axis)) if axis[j]>=s)
        edge = mix(rear[i-1],rear[i],(s-axis[i-1])/(axis[i]-axis[i-1]))
        if abs(s-axis[i])<1e-6:
            edge = rear[i]
        elif abs(s-axis[i-1])<1e-6:
            edge = rear[i-1]
        else:
            joins.setdefault((rear[i-1],rear[i]),[]).insert(0,edge)
        tip = mix(c,d,f)
        assert dist(edge[:2],mix(a,b,f))<.00001
        columns.append((edge,tip))

    # Inset the underside at both contacts. Only the top arrises touch
    # the adjoining vertical faces, avoiding coincident end caps.
    rows = []
    for distance,x,z,y in data["centerline"]:
        u = distance/data["runLengthM"]
        v = (data["walkCenter"][2]-y)/(data["walkCenter"][2]-landing)
        top,base = [],[]
        for edge,tip in columns:
            p = mix(edge,tip,u)
            q = mix(edge,tip,min(.995,max(.005,u)))
            top.append((*p,edge[2]+v*(landing-edge[2])))
            base.append((*q,run.grade(q)-.035))
        assert dist(top[centre],(*local((x,z)),y))<.00001
        rows.append((top,base))

    tones = ("Grain","Wheat","Oyster","Oyster","Wheat","Grain")
    for (a,low),(b,high),tone in zip(rows[:-1],rows[1:],tones,strict=True):
        for i in range(1,len(a)):
            part.face(tone,a[i-1],a[i],b[i])
            part.face(tone,a[i-1],b[i],b[i-1])
            part.face("Slate",low[i-1],high[i-1],high[i],low[i])
        part.face("Grain",b[0],high[0],low[0],a[0])
        part.face("Grain",a[-1],low[-1],high[-1],b[-1])
    for top,base in (rows[0],(rows[-1][0][::-1],rows[-1][1][::-1])):
        for i in range(1,len(top)):
            part.face("Grain",top[i-1],base[i-1],base[i],top[i])
    part.finish()
    return joins


def lathe(part,p,z,n,sections,colors,cap):
    rings = [[(p[0]+r*cos(i*tau/n),p[1]+r*sin(i*tau/n),z+h)
              for i in range(n)] for h,r in sections]
    part.face(colors[0],*reversed(rings[0]))
    for low,high,color in zip(rings[:-1],rings[1:],colors,strict=True):
        for i in range(n):
            part.face(color,low[i-1],low[i],high[i],high[i-1])
    part.face(cap,*rings[-1])


def furniture(runs):
    poles = Part(6,"Tapered teal lanterns")
    trim = Part(6,"Near Lantern ribs and base collars")
    posts = Part(6,"Mid Cast stone bollards")
    pots = Part(7,"Flared ceramic planters")
    foliage = Part(7,"Saplings | bough and crown")
    leaf = Part(7,"Near Saplings | side growth")
    for run in runs:
        for s in (run.start+5.7,run.end-5.7):
            p = run.xy(s,5.61)
            lathe(posts,p,run.grade(p)+run.lift(s,5.61),8,
                  [(-.035,.139),(.48,.115),(.53,.115),(.58,.085)],
                  ["Slate","Salt","Grain"],"Wheat")
        for offset in LIGHTS[run.k]:
            s = run.start+offset
            p = run.xy(s,5.69)
            z = run.grade(p)+run.lift(s,5.69)
            lathe(poles,p,z,8,[(-.024,.135),(.26,.135),(.35,.085),(3.28,.048),
                  (3.37,.184),(3.37,.147),(3.67,.182),(3.67,.23),(3.727,.23),(3.81,.066)],
                  ["Pewter","Ink","Sea","Ink","Ink","Lens","Ink","Ink","Sea"],"Nickel")
            lathe(trim,p,z,8,[(.34,.09),(.395,.09)],["Nickel"],"Nickel")
            for a in (0,tau/3,2*tau/3):
                q = shift(p,(cos(a),sin(a)),.17)
                lathe(trim,q,z,4,[(3.367,.018),(3.68,.018)],["Ink"],"Ink")
        for j,offset in enumerate(POTS[run.k]):
            s = run.start+offset
            p = run.xy(s,6.05)
            z = run.grade(p)+run.lift(s,6.05)
            lathe(pots,p,z,10,[(-.036,.362),(.08,.37),(.49,.51),(.55,.515),(.55,.465),(.492,.46)],
                  ["Slate","Fired","Wheat","Salt","Grain"],"Soil")
            h = 2.2+.13*((run.k+j)%3)
            lathe(foliage,p,z,6,[(.47,.071),(h-.37,.04)],["Bark"],"Bark")
            lathe(foliage,p,z,7,[(h-.55,.21),(h-.18,.62),(h+.32,.54),(h+.62,.19)],
                  ["Fern","Leaf","Tip"],"Tip")
            for m in range(3):
                a = 2.13*m+run.k+j
                q = shift(p,(cos(a),sin(a)),.43)
                lathe(leaf,q,z+h-.24+.14*m,5,[(-.3,.09),(.04,.308),(.39,.127)],
                      ["Fern","Leaf" if m!=2 else "Tip"],"Tip")
    for obj in (poles,trim,posts,pots,foliage,leaf):
        obj.finish()


def build():
    active()
    assert kit.bpy.app.background and kit.bpy.app.version[:3] == (5,3,1)
    grade = terrain()
    runs = [Run(k,grade) for k in range(4)]
    for samples in PLAN["gradeProfile"]["samples"]:
        for x,z,y in samples:
            assert abs(grade(local((x,z)))-y)<.001, "Recheck released terrain"
    kit.TITLE = "Avenida Balboa · Calidonia oeste"
    kit.BLEND,kit.GLB = ROOT/(SITE+".blend"),ROOT/(SITE+".glb")
    kit.LAT,kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.ANGLE,kit.PALETTE = 0,PALETTE
    kit.CREDIT = (PLAN["credit"]+" "+PLAN["terrain"]["credit"]+
                  " Estimated grade and details. See balboaoeste.plan.json.")
    active()
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = ("w265170931 v28 | inland only | original estimated paving, "
                       "returns, lighting, planting, drainage and two model landing connections")
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,2),321
    for run in runs:
        paving(run)
    furniture(runs)
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["BaseMetres"] = base
    scene["Origin"] = f"{base:.5f} m EGM2008 | X east | Y north | Z up"
    active()
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = []
    bounds = []
    height = max(p[2] for tri,_,_,_ in tris for p in tri)
    for i in range(3):
        coords = list(zip(*(p for tri,_,_,lod in tris if lod<=i for p in tri)))
        bounds.append([(min(c),max(c)) for c in coords])
        z = coords[2]
        counts.append(len(z)//3)
        assert abs(min(z))<.001 and abs(max(z)-height)<.001
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    active()
    kit.export(tris)
    active()
    print("PLACEMENT",json.dumps(dict(id=SITE,base=PLAN["base"],groundM=round(base,5),
          heightM=round(height,5),triangles=counts,
          lengths=[round(r.end-r.start,3) for r in runs])))


if __name__=="__main__":
    build()
