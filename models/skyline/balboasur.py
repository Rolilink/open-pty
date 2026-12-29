"""Inland walk, Avenida Ecuador to Calle 31 Este, Calidonia.

.venv-blender/bin/python -B models/skyline/balboasur.py
Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
Grade from the processed Copernicus GLO-30 surface via cinta_ground.mjs.
Nearby context only: edward, Mapillary 1133897431414147 and 1484397109574722,
2025-08-27, Commons revisions 1316631934 and 1316631774, CC BY-SA 4.0.
Concrete, amber edges, silver lights and short posts informed by context.
All sidewalk dimensions, grading, detail, planting and furniture estimated.
No photographic material used in the mesh. See balboasur.sources.json.
"""
from bisect import bisect_right
from math import ceil, cos, sin
import json
from pathlib import Path

import cinta as lib
from cinta import Part, Spine, bar, blend, disk, kit, left, shift, unit

ROOT = Path(__file__).resolve().parent
SITE = "balboasur"
PLAN = json.loads((ROOT/"balboasur.plan.json").read_text())
X,Z = PLAN["base"]
COLLECTIONS = ("Ecuador to Calle 33", "Rivage to Calle 32 Este",
               "Atalaya to Calle 31 Este", "Flush approaches and tactile paving",
               "Drainage and control joints", "Avenue lights and posts", "Pocket planting")
COLORS = {
    "Road": ("Concrete","707b80"), "Zebra": ("Paint","f9f6e6"),
    "Shell": ("Concrete","ded8ca"), "Sand": ("Concrete","d5ccba"),
    "Linen": ("Concrete","e4dfd1"), "Flint": ("Concrete","aba79f"),
    "Joint": ("Concrete","938e84"), "Biscuit": ("Concrete","c5b399"),
    "Clay": ("Concrete","b07b61"), "Basalt": ("Concrete","79878a"),
    "Ochre": ("Concrete","bb935f"), "Earth": ("Concrete","625244"),
    "Amber": ("Paint","edb339"), "Honey": ("Paint","f5c757"),
    "Grip": ("Paint","ffe096"), "Stem": ("Paint","387455"),
    "Palm": ("Paint","5b935a"), "Sprout": ("Paint","95b854"),
    "Hollow": ("Metal","24363b"), "Iron": ("Metal","516469"),
    "Silver": ("Metal","c7cfce"), "Steel": ("Metal","899799"),
    "Opal": ("Glass","fff0ce"),
}


def feature(key):
    return PLAN["features"][key]["p"]


def way(n):
    return [(x-X,Z-z) for x,z in feature("w"+str(n))]


ROAD = Spine(way(1422723353)[4:])
JUNCTIONS = (way(384060298)[::-1],way(28878225),way(28878221)[::-1],way(380227012))
STOPS = [ROAD.project(r[0]) for r in JUNCTIONS]
FOOT = way(264349667)
CROSS = ROAD.project(FOOT[1])
cx,cz = feature("n2700381799")
assert FOOT[1] == ROAD.p[-2] == (cx-X,Z-cz)
BLOCKS = [(a+10,b-9.15) for a,b in zip(STOPS,STOPS[1:])]
ACCENTS = ("Clay","Basalt","Ochre")
# Use a true mitre at each OSM bend so both adjacent kerb segments
# remain parallel to the lane, including the bend at the footway.
T = [unit(p,q) for p,q in zip(ROAD.p,ROAD.p[1:])]
N = [(y,-x) for x,y in T]


def mitre(a,b):
    scale = 1+a[0]*b[0]+a[1]*b[1]
    return tuple((s+t)/scale for s,t in zip(a,b))


NORMALS = [N[0]]+[mitre(a,b) for a,b in zip(N,N[1:])]+[N[-1]]


def along(s,v):
    i = bisect_right(ROAD.d,s)-1
    a,b = ROAD.d[i:i+2]
    return shift(ROAD.at(s),blend(NORMALS[i],NORMALS[i+1],(s-a)/(b-a)),v)


def skew(i):
    # Skew each end parallel to its own side street.
    d = unit(*JUNCTIONS[i][:2])
    j = (0,2,4,5)[i]
    return sum(x*y for x,y in zip(d,T[j]))/sum(x*y for x,y in zip(d,N[j]))


SKEW = list(map(skew,range(4)))


def clamp(t):
    return max(0,min(1,t))


def section(k,s):
    a,b = BLOCKS[k]
    end = min(s-a,b-s)
    # Curved noses, lowered entries, and a reveal along the inland edge.
    inset = .79*(1-clamp(end/.97)**.5)**2
    rear = (9.49,9.42,9.47)[k]-.18*(1-clamp(end/.72))
    if k == 1:
        rear -= .21*clamp((s-109)/7)
    skewing = (SKEW[k]*clamp(1-(s-a)/4)+SKEW[k+1]*clamp(1-(b-s)/4))
    ramp = clamp((end-.32)/2.48)
    apron = 1-clamp((abs(s-CROSS)-1.25)/1.95)
    row = []
    for i,v in enumerate((5.16,5.215,5.42,6.00,6.48,8.86,9.0,rear)):
        v += inset*clamp((6.48-v)/1.32)
        p = along(s+(v-7.68)*skewing,v)
        h = .608-.013*(v-5.16)
        # Keep the through course level across the park approach.
        h += (.478-h)*(1-ramp)
        h += (.477-h)*apron*clamp((7.32-v)/1.96)
        if i == 0:
            h -= .034*ramp*(1-apron)
        row.append((*p,ground(p)+h))
    return row


def stations(k):
    a,b = BLOCKS[k]
    # Include the actual mitres and the boundaries of all seven warning mats.
    tips = (0,.09,.31,.87,1.72,2.80)
    knots = [a+x for x in tips]+[b-x for x in tips]
    knots += [s for s in ROAD.d if a<s<b]
    if k == 2:
        knots.remove(b-2.80)
        knots += [CROSS+x for x in (-3.2,-1.25,1.25)]
    knots = sorted(knots)
    result = [a]
    for p,q in zip(knots,knots[1:]):
        n = ceil((q-p)/(1.82,1.99,1.88)[k])
        result.extend(p+(q-p)*i/n for i in range(1,n))
        result.append(q)
    return result


def lowered(p):
    return (*p[:2],p[2]-.73)


def edge(part,color,p,q):
    part.face(color,lowered(p),lowered(q),q,p)


def close_end(obj,row):
    # The top edge is almost straight. A supported fan avoids slivers
    # from triangulating those eight neighbouring points as an n-gon.
    loop = [lowered(row[0]),lowered(row[-1]),*reversed(row)]
    centre = blend(row[0],lowered(row[-1]),.5)
    for _,(p,q) in kit.edges(loop):
        obj.face("Flint",centre,p,q)


def patch(obj,color,p,q,r,t):
    # Fixed diagonal also used to interpolate embedded paving details.
    obj.face(color,p,q,r)
    obj.face(color,r,t,p)


def surface(A,B,i,u,v,add=0):
    p,q,r,t = A[i],A[i+1],B[i+1],B[i]
    if u < v:
        pt = tuple((1-v)*x+(v-u)*y+u*z for x,y,z in zip(p,q,r))
    else:
        pt = tuple((1-u)*x+(u-v)*y+v*z for x,y,z in zip(p,t,r))
    return (*pt[:2],pt[2]+add)


def ribbon(part,color,A,B,i,a,b,l,r,h):
    part.face(color,*(surface(A,B,i,u,v,h) for u,v in ((a,l),(a,r),(b,r),(b,l))))


def warning(grip,A,B,i,across):
    # Short raised chamfered bars set into the ochre warning slabs.
    for j in range(14):
        for k in range(2):
            x,y = (j+.5)/14,(k+.5)/2
            u,v = (y,x) if across else (x,y)
            du,dv = (.151,.023) if across else (.023,.151)
            def rim(scale,h):
                return [surface(A,B,i,u+s*du*scale,v+t*dv*scale,h)
                        for s,t in ((-1,-1),(-1,1),(1,1),(1,-1))]
            lo,hi = rim(1,-.003),rim(.82,.012)
            grip.face("Grip",*hi)
            for n in range(4):
                grip.face("Honey",lo[n-1],lo[n],hi[n],hi[n-1])


def paving(k):
    label = ("Destiny and Boulevard","Rivage","Atalaya and Element")[k]
    deck = Part(k+1,label+" | slab courses")
    cut = Part(k+1,label+" | kerb returns and foundation")
    tactile = Part(4,label+" | lowered warning mats")
    grip = Part(4,"Near "+label+" | tactile relief")
    joints = Part(5,"Mid "+label+" | cross joints")
    lines = Part(5,"Near "+label+" | longitudinal reveals")
    drains = Part(5,"Mid "+label+" | iron drain seats")
    slots = Part(5,"Near "+label+" | slot grilles")
    a,b = BLOCKS[k]
    knots = stations(k)
    A = section(k,a)
    close_end(cut,A)
    for j,(s,t) in enumerate(zip(knots,knots[1:])):
        B = section(k,t)
        end = min((s+t)/2-a,b-(s+t)/2)
        park = abs((s+t)/2-CROSS)<1.26
        accent = ACCENTS[k]
        field = ("Shell","Sand","Linen")[(j//3+k)%3] if j%4==1 else "Shell"
        colors = ["Amber","Honey","Biscuit","Flint" if j%3 else "Biscuit",
                  field,accent,"Sand"]
        if park:
            colors[:4] = ["Flint","Sand","Honey","Linen"]
        if end<.88:
            colors[5] = "Sand"
        for i,color in enumerate(colors):
            warn = (i==4 and .31<end<.87) or (i==2 and park)
            obj = tactile if warn else (cut if i<=1 else deck)
            patch(obj,"Honey" if warn else color,A[i],A[i+1],B[i+1],B[i])
            if warn:
                warning(grip,A,B,i,i==4)
        edge(cut,"Amber" if not park else "Flint",B[0],A[0])
        edge(cut,"Flint",A[-1],B[-1])
        cut.face("Flint",lowered(A[0]),lowered(B[0]),lowered(B[-1]),lowered(A[-1]))
        if end>1 and not park:
            f = .024/(t-s)
            for i in (1,2,3,4,5,6):
                ribbon(joints,"Joint",A,B,i,0,f,0,1,.008)
            for i,v,w in ((2,.1,.04),(4,.5,.009),(6,.066,.054)):
                ribbon(lines,"Joint",A,B,i,f,1,v,v+w,.009)
            # Shorter blocks on the furniture side of the expansion joint.
            if t-s>1:
                for u in (.25,.5,.75):
                    ribbon(lines,"Joint",A,B,3,u,u+.015/(t-s),0,1,.009)
        if j in (8,18,28) and t-s>1 and end>4:
            ribbon(drains,"Iron",A,B,2,.23,.77,.20,.91,.014)
            for n in range(9):
                u = .26+n*.055
                ribbon(slots,"Hollow",A,B,2,u,u+.031,.26,.85,.025)
        A = B
    close_end(cut,A[::-1])
    for obj in (deck,cut,tactile,grip,joints,lines,drains,slots):
        obj.finish()


def loft(part,rows,finishes,cap):
    part.face(finishes[0],*reversed(rows[0]))
    for low,high,color in zip(rows,rows[1:],finishes):
        for j in range(len(low)):
            part.face(color,low[j-1],low[j],high[j],high[j-1])
    part.face(cap,*rows[-1])


def turned(part,p,z,n,profile,finishes,cap):
    loft(part,[[(*q,z+h) for q in disk(p,r,n)] for h,r in profile],finishes,cap)


def lights():
    shafts = Part(6,"Silver standards | short outreach over kerb")
    lamps = Part(6,"Mid Opal lenses and mast collars")
    fixings = Part(6,"Near Mounting feet and inspection covers")
    posts = Part(6,"Mid Short concrete corner posts")
    for s in (14.4,43,62,89.6,118.8,138.4,165.4,194):
        p = along(s,6.19)
        z = ground(p)+.59
        turned(shafts,p,z,8,[(-.13,.173),(.29,.173),(.39,.108),(7.87,.051)],
               ["Steel","Steel","Silver"],"Silver")
        bar(shafts,"Silver",p,along(s,5.72),.09,z+7.48,z+7.58)
        bar(shafts,"Steel",along(s,5.25),along(s,5.86),.324,z+7.40,z+7.55,"Silver")
        bar(lamps,"Opal",along(s,5.30),along(s,5.76),.261,z+7.355,z+7.43)
        lamps.prism("Iron",disk(p,.115,8),z+.415,z+.466)
        fixings.prism("Iron",disk(p,.211,8),z-.065,z+.068)
        bar(fixings,"Steel",along(s-.06,6.284),along(s+.06,6.284),.037,z+.58,z+.86)
    for s in (12.9,60.5,87.9,136.8,163.94,211.8):
        p = along(s,5.83)
        turned(posts,p,ground(p)+.59,8,[(-.145,.145),(.50,.133),(.55,.099)],
               ["Flint","Sand"],"Shell")
    for part in (shafts,lamps,fixings,posts):
        part.finish()


def planting():
    troughs = Part(7,"Chamfered aggregate troughs and soil")
    shrubs = Part(7,"Low evergreen rosettes")
    coping = Part(7,"Mid Pale planter lips")
    blades = Part(7,"Near Folded blade clusters")
    for n,s in enumerate((29,56.9,97,124.9,183.6,201.15)):
        p = along(s,5.96)
        z = ground(p)+.59
        tangent = ROAD.tangent(s)
        normal = left(tangent)
        length = (.84,1.03,.91)[n%3]
        def boundary(d,h):
            l,w = length+d,.391+d
            corners = [(-l+.14,-w),(l-.14,-w),(l,-w+.14),(l,w-.14),
                       (l-.14,w),(-l+.14,w),(-l,w-.14),(-l,-w+.14)]
            return [(*shift(shift(p,tangent,x),normal,y),z+h) for x,y in corners]
        loft(troughs,[boundary(-.09,-.105),boundary(0,.37),boundary(-.083,.39)],
             ["Flint","Sand"],"Earth")
        lip = [boundary(.005,.316),boundary(.014,.407),
               boundary(-.072,.407),boundary(-.072,.369)]
        for a,b in zip(lip,lip[1:]):
            for i in range(8):
                coping.face("Linen",a[i-1],a[i],b[i],b[i-1])
        for j in range(3):
            phase = 2.71*(n+j)
            q = shift(shift(p,tangent,(j-1)*length*.61),normal,.057*sin(phase))
            high = z+.715+.081*cos(phase)
            ring = disk(q,.268,6,phase)
            for i in range(6):
                a,b = (*ring[i-1],z+.505),(*ring[i],z+.505)
                shrubs.face("Palm" if i%2 else "Stem",a,b,(*q,high))
                shrubs.face("Stem",b,a,(*q,z+.303))
            for i in range(9):
                angle = phase+i*2.4
                axis = cos(angle),sin(angle)
                r = .24+.126*sin(i*1.74)**2
                h = high+.106-(r-.24)*1.47
                v = shift(q,axis,.67*r)
                low = (*q,z+.404+.002*i)
                tip = (*shift(q,axis,r),h)
                top = (*v,h+.057)
                bottom = (*v,h-.032)
                outline = [low,(*shift(v,left(axis),-.068),h),tip,
                           (*shift(v,left(axis),.068),h)]
                for _,(a,b) in kit.edges(outline):
                    blades.face("Palm" if i%3 else "Sprout",a,b,top)
                    blades.face("Stem",b,a,bottom)
    for part in (troughs,shrubs,coping,blades):
        part.finish()


def crossing():
    """Join the lowered kerb to the park via both mapped crossing nodes."""
    assert FOOT[2] in way(82306606)
    u,v = feature("n2700381790")
    assert FOOT[2] == (u-X,Z-v)
    # Carry the join 1.6 m around the turn. Ending at the vertex would
    # leave a wedge between two rectangular ends almost at right angles.
    tangent = unit(FOOT[5],FOOT[7])
    path = Spine(FOOT[:6]+[shift(FOOT[5],tangent,1.6)])
    # The original first point lies inside the asphalt. Stitch to the
    # two actual kerb vertices either side of the lowered apron.
    row = [section(2,CROSS+d)[0] for d in (1.25,-1.25)]
    dirs = [left(unit(p,q)) for p,q in zip(path.p,path.p[1:])]
    joins = [dirs[0]] + [mitre(a,b) for a,b in zip(dirs,dirs[1:])]
    # The tile simplifies the next bend directly from node six to eight.
    joins.append(dirs[-1])
    crossing = Part(4,"Balboa | two crosswalks and island")
    returns = Part(4,"Balboa | tapered landing edges")
    # Paint pitch, edge clearance and the raised island are estimates.
    # Each stripe is part of the mesh, with no duplicate paint overlay.
    marks = [(i+.03,i+.52) for i in range(9)]
    marks += [(14.22+i,14.71+i) for i in range(12)]
    cuts = set(path.d+[9.58,13.62,27.4])
    for a,b in marks:
        cuts.update((a,b))
    for i in range(1,7):
        cuts.add(path.d[4]+(path.d[5]-path.d[4])*i/7)
    prev = -.75
    for d in sorted(cuts):
        j = max(0,bisect_right(path.d,d)-1)
        j = min(j,len(path.d)-2)
        t = (d-path.d[j])/(path.d[j+1]-path.d[j])
        normal = blend(joins[j],joins[j+1],t)
        h = .557+.056*clamp((d-9.5)/4)-.263*clamp((d-27.4)/(path.length-27.4))
        radius = 1.25-.25*clamp((d-path.d[3])/(path.length-path.d[3]))
        nxt = []
        for sign in (-1,1):
            p = shift(path.at(d),normal,sign*radius)
            nxt.append((*p,ground(p)+h))
        centre = (prev+d)/2
        tone = "Shell" if 9.58<centre<13.62 or centre>27.4 else "Road"
        if any(a<centre<b for a,b in marks):
            tone = "Zebra"
        if d==0:
            # The two curb slabs meet at a mitre inside the crossing.
            middle = section(2,CROSS)[0]
            crossing.face(tone,row[0],nxt[0],middle)
            crossing.face(tone,middle,nxt[0],nxt[1])
            crossing.face(tone,middle,nxt[1],row[1])
        else:
            patch(crossing,tone,row[0],nxt[0],nxt[1],row[1])
        for p,q in ((row[0],nxt[0]),(nxt[1],row[1])):
            returns.face("Flint",(*p[:2],p[2]-.24),(*q[:2],q[2]-.24),q,p)
        row,prev = nxt,d
    crossing.finish()
    returns.finish()


def build():
    global ground
    assert kit.bpy.app.background and kit.bpy.app.version[:3] == (5,3,1)
    kit.active()
    ground = lib.environment(dict(base=PLAN["base"],id=SITE)).ground
    kit.TITLE = "Avenida Balboa · Ecuador a Calle 31 Este"
    kit.BLEND,kit.GLB = ROOT/(SITE+".blend"),ROOT/(SITE+".glb")
    kit.LAT,kit.LON,kit.ANGLE = 8.97-Z/110601,-79.52+X/109967,0
    kit.PALETTE = COLORS
    kit.CREDIT = ("Plan © OpenStreetMap contributors, ODbL 1.0. Grade from Copernicus GLO-30. "
                  "Mapillary context © edward, CC BY-SA 4.0. See balboasur.sources.json.")
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = ("w1422723353 inland side, w264349667 footway approach. "
                       "Estimated slab profiles, kerbs, lamps and planting.")
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,3),278
    for k in range(3):
        paving(k)
    lights()
    planting()
    crossing()
    assert len(kit.COLS)==7 and all(c.objects for c in kit.COLS.values())
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["Origin"] = f"{base:.5f} m EGM2008 | X east | Y north | Z up"
    scene["BaseMetres"] = base
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = []
    height = max(p[2] for tri,_,_,_ in tris for p in tri)
    for i in range(3):
        z = [p[2] for tri,_,_,lod in tris if lod<=i for p in tri]
        counts.append(len(z)//3)
        assert abs(min(z))<.001 and abs(max(z)-height)<.001
    kit.export(tris)
    print("PLACEMENT",json.dumps(dict(id=SITE,groundM=round(base,5),
          heightM=round(height,5),triangles=counts,length=round(sum(b-a for a,b in BLOCKS),2))))


if __name__ == "__main__":
    build()
