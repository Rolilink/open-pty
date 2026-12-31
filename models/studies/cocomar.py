"""Coco del Mar · Cincuentenario. Run after both district Blender bakes with --write --save.

All dimensions inside the mapped footprint are illustrative. Vertical intervals
describe visible rhythms and do not assign levels to uncounted buildings.
"""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
from math import cos, sin
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2] / "scripts"))
from shapely import Polygon, set_precision
from shapely.ops import orient
from block_study import library
from block_towers import inset, shelf, street_piers
from centro_blender import make_poly, number, pieces, surfaces
from facade_parts import crown, facing, fronts, plinth


def wings(b, shell, bottom, top, n, axis, *, width=3, gap=.32):
    for f in fronts(b,shell,3.5):
        if f.aspect(axis) > .76:
            continue
        count = max(1,round(f.length/width))
        f.glazing(.05,.95,bottom,top,n,count,gap=gap)
        if count > 4:
            f.strip(.43,.49,bottom,top,.44,2)


def planter(f, a, c, z, depth, count):
    # Approximate planting only where the reference shows a green edge.
    f.strip(a,c,z,z+.49,depth,1)
    for j in range(count):
        t = (j+.5)/count
        x = a+(c-a)*t
        centre = f.point(x,depth*.58)
        h = .91+.31*(j%3)
        radius = min(1.51-depth*.58,(c-a)*f.length/count*.57)
        f.strip(x-.006,x+.006,z+.43,z+h,depth*.78,12)
        for k in range(5):
            angle = 1.25664*k+j*.39
            def leaf(theta):
                return (centre[0]+radius*cos(theta),centre[1]+radius*sin(theta),z+h)
            f.b.face(9, [(*centre,z+.49),leaf(angle),leaf(angle+1.25664)])
            f.b.face(9+(j+k)%2,[(*centre,z+h+.53),leaf(angle+1.25664),leaf(angle)])


def baleares(b, lot, y, h):
    shell, f = plinth(b,lot,224,4.25,11.6,recess=6.6,drive=True)
    # Short, angled stone return beside the open vehicle access.
    wall = orient(Polygon([f.point(a,d) for a,d in
                           [(.54,-3.1),(.95,-3.1),(.95,1.12),(.68,1.12)]]),sign=1)
    shelf(b,wall,0,3.84,12)
    f.piers([(.013,.057),(.463,.524),(.925,.989)],0,4.25,.61)
    f.strip(.53,.986,3.79,4.19,1.38,1)
    for i in range(5):
        f.strip(.69,.933,.35+i*.59,.412+i*.59,1.15,5)
    f.piers([(.08,.32),(.68,.94)],4.64,11.25,.68)
    for i in range(8):
        f.strip(.723,.843,5.5+i*.41,5.67+i*.41,.79,6)
    f.strip(.09,.47,3.58,4.18,1.43,5)
    core = inset(lot,5.9)
    b.perimeter(core,11.6,h-3,7)
    wings(b,core,11.6,h-3,21,224,width=3.8,gap=.53)
    f = facing(b,core,224)
    f.gallery(.03,.276,11.6,h-3,21,1.78,rail=7)
    f.piers([(.287,.372),(.57,.64),(.85,.96)],11.6,h-1.25,1.48)
    for a in [.4,.665]:
        f.gallery(a,a+.146,11.6,h-3,21,1.92,bow=.76,rail=3)
    shelf(b,core,h-3,h-2.54,2)
    crown(b,core,h-2.54,h,depth=2.9)


def cocobay(b, lot, y, h):
    shell, f = plinth(b,lot,244,4,6.4,5)
    f.piers([(.183,.214),(.857,.908)],0,3.77,1.13,7)
    f.curve(.194,.877,3.72,6.36,.05,.72,.78,5,10)
    for i in range(5):
        f.strip(.04,.97,.54+i*.42,.63+i*.42,.96,2)
    b.podium_end = len(b.faces)
    core = inset(y,1.81)
    b.perimeter(core,6.4,h-3.3,7)
    for f in fronts(b,core,3):
        if f.aspect(244) < .91:
            f.glazing(.05,.95,6.4,h-3.3,21,max(1,round(f.length/3.05)),gap=.39)
            continue
        _,z = f.point(.5,0)
        if z > -3598:
            # Southern return. Window rank and a second stack of curved edges.
            f.gallery(.025,.46,6.4,h-3.3,21,1.39,bow=.5,rail=7)
            f.glazing(.5,.99,6.4,h-3.3,21,2,gap=.28)
        elif z < -3609:
            f.glazing(.02,.43,6.4,h-3.3,21,2,gap=.24)
            f.gallery(.48,.98,6.4,h-3.3,21,1.38,bow=.57,rail=2)
        else:
            f.piers([(.01,.293),(.7,.99)],6.4,h-.95,1.72,5)
            f.gallery(.3,.69,6.4,h-.76,22,.66,rail=6)
    shelf(b,inset(y,.54),h-3.3,h-2.98,2,True)
    crown(b,core,h-2.98,h,depth=1.13,shade=5)


def icon(b, lot, y, h):
    shell, f = plinth(b,lot,244,3.72,19.2)
    for t in [f,facing(b,shell,155)]:
        for i in range(5):
            a = 5.3+2.77*i
            for left,right in [(.023,.177),(.207,.375),(.407,.54),(.707,.97)]:
                t.strip(left,right,a,a+.79,.19,6)
                t.strip(left-.005,right+.005,a+.79,a+.97,.37,2)
        t.strip(.569,.672,4.13,18.87,.49,2)
    f.strip(.43,.84,3.37,3.9,1.41,7)
    planter(f,.024,.34,0,1.34,9)
    f.strip(.717,.967,0,3.3,.82,1)
    f.piers([(.406,.437),(.698,.719)],0,3.51,1.27)
    b.podium_end = len(b.faces)
    core = inset(y,1.52)
    b.perimeter(core,19.2,h-2.6,7)
    f = facing(b,core,246)
    f.gallery(.16,.49,19.2,h-2.72,35,1.45,rail=7)
    f.piers([(.01,.142),(.505,.592),(.88,.99)],19.2,h-1.48,1.33,2)
    f.glazing(.608,.868,19.2,h-2.72,35,3,gap=.09)
    for i in [0,11,23,35]:
        a = 19.2+(h-21.92)*i/35
        f.strip(.02,.985,a,a+.89,1.47,2)
    for t in fronts(b,core):
        if t.aspect(246) > .8:
            continue
        t.glazing(.03,.97,19.2,h-2.61,35,round(t.length/2.5),gap=.18)
        t.piers([(.04,.11),(.43,.51),(.91,.96)],19.2,h-2.61,.5)
    shelf(b,inset(y,.32),h-2.61,h-2.16,2,True)
    crown(b,core,h-2.16,h)


def dalmare(b, lot, y, h):
    shell, f = plinth(b,lot,245,4.7,14.9,7,recess=7.45,drive=True)
    f.piers([(.015,.067),(.898,.952)],0,4.69,.54,6)
    f.strip(.036,.951,4.13,4.37,1.32,8)
    f.strip(.054,.207,0,4.13,.69,1)
    f.strip(.836,.955,0,4.13,.76,6)
    # The blue fascia is suspended above an open, shaded vehicle bay.
    f.pane(.21,.826,.025,4.2,-4.16,8)
    planter(f,.15,.83,14.9,1.31,16)
    f.curve(.04,.96,4.35,14.7,.09,.74,.72,5,12)
    for i in range(3):
        f.curve(.045,.955,5.65+i*2.87,5.76+i*2.87,.52,.79,.72,3,12)
    f.piers([(.005,.046),(.96,.995)],4.5,14.9,1.03,1)
    core = inset(lot,4.53)
    b.perimeter(core,14.9,h-2.32,7)
    wings(b,core,14.9,h-2.4,24,245,gap=.16)
    f = facing(b,core,245)
    for a,c in [(.028,.184),(.292,.407),(.813,.976)]:
        f.gallery(a,c,14.9,h-2.36,24,1.93,rail=3)
    f.piers([(.209,.274),(.437,.499),(.751,.798)],14.9,h-.86,1.61)
    f.glazing(.51,.744,14.9,h-2.36,24,5,gap=.09)
    for j in range(1,25):
        a = 14.9+(h-17.26)*j/24
        f.strip(.5,.748,a-.34,a,.62,2)
    shelf(b,inset(lot,3.31),h-2.32,h-1.94,2,True)
    crown(b,core,h-1.94,h,depth=3.6)

def victory(b, lot, y, h):
    shell, f = plinth(b,lot,63,4.76,19.2,1,recess=6.85,drive=True)
    f.piers([(.027,.094),(.877,.952)],0,4.56,.83,1)
    f.strip(.087,.952,3.92,4.39,1.31,8)
    f.curve(.029,.978,4.23,18.92,.06,.61,.83,5,12)
    # Stagger seams in elevation, with an open entry beneath the brushed screen.
    for i in range(24):
        a = 4.39+i*.6
        f.curve(.035,.971,a,a+.148,.48,.667,.83,11,12)
    for j in range(40):
        a = .044+j*.0228
        t = (a-.029)/.949
        f.strip(a,a+.0037,4.37,18.89,.699+.83*sin(t*3.14159),11 if j%5 else 1)
    f.piers([(.001,.032),(.977,.999)],4.56,19.2,.71,7)
    b.podium_end = len(b.faces)
    core = inset(y,1.54)
    b.perimeter(core,19.2,h-5.36,3)
    for f in fronts(b,core):
        if abs(f.aspect(63)) > .8:
            f.gallery(.035,.264,19.2,h-5.36,24,1.44)
            f.gallery(.743,.96,19.2,h-5.36,24,1.44)
            f.piers([(.269,.33),(.56,.595),(.68,.738)],19.2,h-5.15,.98)
        else:
            f.piers([(.019,.25),(.37,.45),(.86,.98)],19.2,h-5.15,.75)
        for i in range(1,25):
            z = 19.2+(h-24.56)*i/24
            f.strip(.02,.98,z-.24,z,.43,2)
    shelf(b,inset(y,.19),h-5.36,h-4.91,2,True)
    street_piers(b,core,h-4.91,h-.59,6.7,.78,.78,7)
    shelf(b,inset(core,4.3),h-4.91,h-2.1,1)
    shelf(b,inset(y,.06,8.5),h-.64,h,2,True)


def puntarenas(b, lot, y, h):
    shell, f = plinth(b,lot,243,3.9,16,6)
    for t in [f,facing(b,shell,154)]:
        t.piers([(.03,.094),(.399,.454),(.788,.83)],4.31,15.68,.62,7)
        for i in range(4):
            z = 4.61+i*2.825
            t.curve(.02,.981,z,z+1.53,.15,.91,.44,5,7)
            t.curve(.022,.979,z+1.49,z+1.61,.38,.96,.44,1,7)
    f.strip(.307,.365,0,16,1.51,7)
    f.strip(.01,.288,0,3.26,.59,7)
    planter(f,.392,.876,0,1.21,13)
    b.podium_end = len(b.faces)
    core = inset(y,1.54)
    b.perimeter(core,16,h-3.61,7)
    wings(b,core,16,h-3.61,30,244,gap=.54)
    for t in fronts(b,core,3):
        if t.aspect(244) < .89:
            continue
        if t.length > 9:
            t.gallery(.01,.55,16,h-3.61,30,1.49,rail=7)
            t.glazing(.608,.86,16,h-3.61,30,gap=.41)
            t.strip(.86,.98,16,h-.88,.67,2)
        else:
            t.strip(.27,.89,16,h-10,.25,3)
            for i in range(28):
                z = 16+i*(h-26)/28
                t.strip(.21,.911,z,z+.29,.64,2)
            t.glazing(.01,.19,16,h-10,28,gap=.38)
    shelf(b,inset(y,.17),h-3.61,h-3.04,2,True)
    crown(b,core,h-3.04,h)


def tropical(f, centre, depth, scale=1, baseline=0):
    # Geometry stays inside the setback, including each tapered leaf tip.
    b = f.b
    x,z = f.point(centre,depth)
    h = baseline+1.52*scale
    for j in range(11):
        theta = 2.4*j
        r = scale*(.65+.29*(j%2))
        def node(d,u,y):
            return (x+d*cos(theta)-u*sin(theta),z+d*sin(theta)+u*cos(theta),y)
        low = (x,z,baseline+.23)
        shoulder = node(r*.54,0,h+.18)
        tip = node(r,0,h+.45*(j%3)-.42)
        a,c = node(r*.43,.18*scale,h-.08),node(r*.43,-.18*scale,h-.08)
        for v in [low,tip]:
            b.face(9+(j%2),[v,a,shoulder])
            b.face(9+((j+1)%2),[v,shoulder,c])
    f.strip(centre-.005,centre+.005,baseline+.14,h,.49,9)


def a19(b, lot, y, h):
    # The planned 100 m does not describe the visible A19 pavilion.
    edge = inset(lot,1.7)
    shelf(b,edge,0,.18,9)
    f = facing(b,edge,61)
    for t in fronts(b,edge):
        if t.aspect(61) < .7:
            t.strip(.006,.994,.17,2.16,.11,1)
    f.piers([(.006,.169),(.78,.994)],.18,2.54,.26,7)
    for i in range(15):
        x = .787+i*.0136
        f.strip(x,x+.004,.18,2.64,.36,9)
    f.strip(.17,.347,.18,.23,1.45,11)
    # Fine vertical bars over the north driveway, clear of the pavilion.
    for j in range(17):
        x = .171+j*.0072
        f.strip(x,x+.0019,.23,2.47,.37,9)
    f.strip(.168,.297,2.41,2.5,.42,9)
    for a in [.07,.117,.812,.885,.954]:
        tropical(f,a,-.54,1.62,.16)
    planter(f,.022,.14,.17,1.23,4)
    planter(f,.792,.976,.17,1.44,6)
    def box(a, c, front, back):
        return orient(Polygon([f.point(x,d) for x,d in
                               [(a,front),(a,back),(c,back),(c,front)]]),sign=1)
    shelf(b,box(.33,.787,-.39,-10),.17,4.65,7)
    shelf(b,box(.283,.809,.76,-10.36),4.32,4.83,2,True)
    f.pane(.368,.685,.26,4.29,-.35,3)
    f.strip(.696,.771,.18,4.91,.83,7)
    for i in range(7):
        f.strip(.362+i*.054,.369+i*.054,.24,4.32,.07,6)
    f.strip(.361,.463,4.78,h,.48,7)
    for i in range(3):
        f.strip(.378+i*.018,.39+i*.018,4.93,5.53,.58,6)
    f.strip(.338,.694,3.89,4.27,.95,5)
    f.strip(.342,.684,.18,.31,1.32,1)
    planter(f,.7,.78,.18,1.44,3)


def riviera(b, lot, y, h):
    shell, f = plinth(b,lot,243,3.84,16,6)
    f.strip(.29,.716,4.23,15.8,.62,5)
    f.strip(.046,.286,0,3.8,.72,5)
    for j in range(11):
        f.strip(.05,.28,.16+.31*j,.25+.31*j,.78,6)
    f.glazing(.356,.672,.01,3.86,1,4,gap=.052,depth=.28,apron=.01)
    for i in range(19):
        a = 4.34+i*.6
        f.strip(.301,.699,a,a+.167,.79,2)
    for a,c in [(.016,.28),(.724,.979)]:
        for j in range(4):
            z = 4.31+j*2.83
            f.strip(a,c,z,z+.78,1.43,1)
            planter(f,a+.023,c-.021,z+.775,1.22,6)
    f.strip(.26,.73,3.38,4.16,1.49,6)
    b.podium_end = len(b.faces)
    core = inset(y,1.34)
    b.perimeter(core,16,h-1.5,7)
    wings(b,core,16,h-1.5,20,243,width=2.44,gap=.39)
    f = facing(b,core,243)
    for a in [.029,.721]:
        f.glazing(a,a+.25,16,h-1.5,20,4,gap=.32)
    for a in [.301,.516]:
        f.gallery(a,a+.18,16,h-1.5,20,1.13,rail=3)
    f.piers([(.28,.297),(.489,.508),(.704,.72)],16,h-.8,.91)
    shelf(b,inset(y,.37),h-1.5,h-1.1,2,True)
    crown(b,core,h-1.1,h,depth=1.38)

def vision(b, lot, y, h):
    shell, f = plinth(b,lot,282,4.22,18.4,1,drive=True)
    # Light horizontal ventilation bands and a low timber screen at the sign.
    f.piers([(.02,.12),(.763,.854),(.934,.995)],0,4.22,.84,7)
    f.strip(.53,.974,3.91,7.03,1.18,12)
    for i in range(19):
        a = .54+i*.022
        f.strip(a,a+.006,3.91,7.03,1.29,5)
    f.strip(.024,.529,4.12,4.55,1.22,7)
    planter(f,.021,.286,0,1.43,4)
    tropical(f,.137,-.28,1.32)
    f.strip(.023,.979,4.84,18.11,.16,1)
    for i in range(23):
        f.strip(.024,.978,4.93+i*.566,5.425+i*.566,.26,7)
    f.piers([(.015,.053),(.184,.221),(.921,.991)],4.84,18.22,.5,7)
    f.strip(.089,.174,4.64,18.19,.29,3)
    for side in [191,12]:
        t = facing(b,shell,side)
        t.strip(.1,.385,5.06,17.59,.19,1)
        for i in range(17):
            t.strip(.09,.406,5.31+.71*i,5.92+.71*i,.26,7)
    core = inset(lot,3.12)
    b.perimeter(core,18.4,h-2.61,7)
    f = facing(b,core,282)
    f.glazing(.06,.39,18.4,h-2.75,23,2,gap=.25)
    f.gallery(.416,.733,18.4,h-2.75,23,1.02,rail=13)
    f.piers([(.011,.056),(.382,.41),(.748,.8),(.929,.989)],18.4,h-.94,.79)
    f.strip(.808,.916,17.94,h,1.47,5)
    for bearing in [12,191]:
        t = facing(b,core,bearing)
        t.glazing(.06,.517,18.4,h-2.61,23,5)
        t.glazing(.61,.84,18.4,h-2.61,23,2,gap=.42)
        t.piers([(.015,.049),(.519,.558)],18.4,h-1,.81,7)
    shelf(b,core,h-2.62,h-2.28,2)
    crown(b,core,h-2.28,h,depth=1.43)


def place(b, lot, y, h):
    shell, f = plinth(b,lot,67,3.24,8.8,7)
    for t in [f,facing(b,shell,338),facing(b,shell,158)]:
        for j in range(5):
            t.strip(.02,.978,4.7+.63*j,4.86+.63*j,.18,1)
    planter(f,.09,.917,0,1.32,25)
    core = inset(lot,3.03)
    b.perimeter(core,8.8,h-.56,7)
    for t in fronts(b,core):
        count = 7 if abs(t.aspect(67))>.9 else 5
        step = .974/count
        for j in range(count):
            a = .013+step*j
            if j in [1,count-2]:
                t.gallery(a+.012,a+step-.012,8.8,h-.56,9,1.88,rail=7,rise=.46)
            else:
                t.glazing(a+.021,a+step-.021,8.8,h-.56,9,2,gap=.115,apron=.215)
                t.strip(a,a+.017,8.8,h-.56,.49,7)
        for i in range(1,9):
            z = 8.8+(h-9.36)*i/9
            t.strip(.015,.981,z-.25,z+.09,.58,1)
    shelf(b,inset(lot,1.12),h-.56,h,2,True)


def quartier(b, lot, y, h):
    shell, f = plinth(b,lot,263,3.91,28.8,6)
    for t in [facing(b,shell,10),facing(b,shell,191)]:
        t.piers([(.01,.07),(.64,.72),(.895,.996)],4.31,28.55,.62,7)
        for i in range(8):
            z = 4.5+2.965*i
            t.strip(.008,.992,z,z+1.59,1.29,7)
    # Splayed parking rails deepen toward a warm off-centre spine.
    for i in range(8):
        z = 4.4+2.95*i
        for a,c,left,right in [(.014,.387,.56,1.37),(.581,.985,1.37,.49)]:
            wedge = Polygon([f.point(a,0),f.point(c,0),f.point(c,right),f.point(a,left)])
            shelf(b,orient(wedge,sign=1),z,z+1.49,7,True)
    f.strip(.374,.59,0,28.8,1.46,12)
    f.strip(.019,.361,0,3.89,1.05,12)
    f.strip(.578,.899,0,3.8,1.07,8)
    for j in range(9):
        a = .893+j*.011
        f.strip(a,a+.006,0,3.9,1.17,5)
    b.podium_end = len(b.faces)
    core = inset(y,1.55)
    b.perimeter(core,28.8,h-2.75,3)
    for t in fronts(b,core):
        long = t.length > 21
        if long:
            t.gallery(.076,.291,28.8,h-2.8,27,1.41,sill=7,rail=3)
            t.piers([(.02,.067),(.298,.338),(.945,.98)],28.8,h-1.79,.94,7)
            t.glazing(.05,.644,28.8,h-2.8,27,7,gap=.1,depth=.235,apron=.08,hue=13)
            for j in range(14):
                a = .612+j*.0235
                t.strip(a,a+.009,28.8,h-1.93,1.06 if j%3 else 1.4,5)
        for i in range(1,28):
            z = 28.8+i*(h-31.6)/27
            t.strip(.025,.975,z-.27,z,.49,7)
    shelf(b,inset(y,.65),h-2.75,h-2.11,7,True)
    crown(b,core,h-2.11,h,depth=1.53,shade=5)


def panorama(b, lot, y, h):
    shell, f = plinth(b,lot,262,4.1,16,1)
    f.piers([(.02,.165),(.773,.946)],0,4.18,1.09,7)
    for t in fronts(b,shell,4.6):
        t.glazing(.03,.97,4.74,15.55,3,round(t.length/3),gap=.31)
    b.podium_end = len(b.faces)
    core = inset(y,1.18)
    b.perimeter(core,16,h-3.2,7)
    for t in fronts(b,core,3.85):
        cols = max(1,round(t.length/2.48))
        t.glazing(.065,.935,16,70,17,cols,gap=.32)
        if t.aspect(262) > .9:
            t.strip(.06,.94,69.92,h-2.94,.28,5)
            t.piers([(.046,.084),(.503,.556),(.906,.961)],69.42,h-.97,.75,7)
        else:
            t.glazing(.059,.44,70,h-3.2,17,max(1,cols//2),gap=.24)
            t.strip(.724,.842,16,h-1.78,.72,1)
    shelf(b,inset(y,.17),h-3.2,h-2.89,2,True)
    crown(b,core,h-2.89,h,depth=1.23)


SITES = {
    "w385888315": (baleares, None, None),
    "w1323650098": (cocobay, "w1323650099", "w1323650101"),
    "w385888313": (icon, "w1322745931", "w1322745932"),
    "w1586804225": (dalmare, None, None),
    "w1350734627": (victory, "w1571779963", "w1571779965"),
    "w1322745916": (puntarenas, "w1322745917", "w1322745918"),
    "w1278237421": (a19, None, None),
    "w1322745904": (riviera, "w1322745905", "w1322745906"),
    "w385888311": (vision, None, None),
    "w1319998990": (place, None, None),
    "w1321738154": (quartier, "w1321738155", "w1321738156"),
    "w1321738151": (panorama, "w1321738152", "w1321738153"),
}


def build(b):
    # Deep shadow, foliage, leaf tips, brushed metal, warm stone and lit glazing.
    b.palette.extend([0x15252d,0x527251,0x86a768,0xa5a098,0xb1997d,0x89b2b6])
    draw, shaft, base = SITES[b.ref]
    lot = orient(set_precision(make_poly(b.row["outline"]),0),sign=1)
    sections, _ = surfaces(b.ref,b.row)
    by_ref = {row[0]:row for row in sections}

    def part(key):
        anchor = make_poly(b.row["parts"][key]["shapes"][0])
        return orient(set_precision(max(pieces(lot.intersection(anchor)), key=lambda p:p.area),0),sign=1)

    def record(key, low, end):
        _, h, basis, _, _, _ = by_ref[key]
        levels = number(b.row["parts"][key]["tags"]["building:levels"])
        b.groups.append([key,h,basis,low,levels,end])

    top = b.row["height"]
    if shaft:
        upper = part(shaft)
        top = by_ref[shaft][1]
        if b.ref == "w1350734627":
            # Victory Sport has a separate shallow six-level rear strip.
            key = "w1571779964"
            rear = part(key)
            shelf(b,rear,0,by_ref[key][1],7)
            record(key,0,len(b.faces))
            lot = orient(max(pieces(lot.difference(rear)),key=lambda p:p.area),sign=1)
        draw(b,lot,upper,top)
        record(base,0,b.podium_end)
        record(shaft,by_ref[base][1],len(b.faces))
    else:
        top = b.observed.get("visibleHeight",top)
        draw(b,lot,None,top)
        basis = "worksite estimate" if "visibleHeight" in b.observed else b.row["basis"]
        b.groups.append([b.ref,top,basis,0,b.row["levels"],len(b.faces)])
    assert set(by_ref) == {g[0] for g in b.groups}
    return "cocomar",top


if __name__ == "__main__":
    library("cocomar","Coco del Mar · Avenida Cincuentenario", refinements=True)
