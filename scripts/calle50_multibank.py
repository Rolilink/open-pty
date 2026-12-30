"""Edificio MultiBank 50, seen from Calle 50 and the west driveway.
OSM way 1319998977 v1. See evidence/streets/callecincuentaeste.json.
All recess depths and unobserved surfaces are estimates. No logos.
"""
# SPDX-License-Identifier: CC0-1.0
from centro_blender import Builder
from calle50_west import spans
from calle50_central import ribbon

SITE='w1319998977'
AUTO,ROOF,FACE,EDGE,DARK,PANE,SMOKE,METAL,STONE,RED,STEP,PLASTER,LOW = range(13)
TINT,RAIL,BASE,MEZZ,SLOT=13,14,15,16,17


def finishes(m):
    if m.ref==SITE:
        m.palette=[0xe4dfd8,0xbfbdb8,0xe7e3dc,0xf4efe7,0x403634,0x35628e,
                   0x253843,0x414d53,0x9b9691,0xc9392e,0xaaa49b,0xe6e2db,
                   m.palette[12],0x4b7397,0xabbfc9,0x584643,0x304659,0x152436]


def reveal(r,a,b,d,h):
    # The red outer corner connects two open sides. Only the outer ends
    # need jambs. A full perpendicular jamb would fill the adjoining slot.
    # Stop both back planes where they intersect. Otherwise the back of
    # each opening sticks through the perpendicular upper curtain wall.
    i=d-.013 if r.v<-.8 else a
    j=r.length-d+.013 if r.u<-.8 else b
    r.quad(i,j,r.base,h,d,SMOKE)
    if r.u>=-.8:
        Builder.wall(r.m,*r.pt(b,d),*r.pt(b,0),r.base,h,FACE)
    if r.v>=-.8:
        Builder.wall(r.m,*r.pt(a,0),*r.pt(a,d),r.base,h,FACE)
    r.slab(a,b,0,d,h,DARK,True)


def corners(r,a,b,h):
    for i,j in ((0,a),(b,r.length)):
        if r.u>.8 or r.v>.8:
            r.quad(i,j,r.base,h,0,FACE)
            continue
        red=(r.u<-.8 and i==b) or (r.v<-.8 and i==0)
        if not red:
            r.quad(i,j,0,3.18,.0,FACE)
        r.quad(i,j,3.18,6.4,.0,RED if red else FACE)
        if not red:
            r.quad(i,j,6.4,h-.81,.0,FACE)
        r.quad(i,j,h-.812,h,.0,EDGE)


def decorate(r,a,b,d,h):
    front=r.u<-.8
    side=r.v<-.8
    if not front and not side:
        # The high pale rear return seen over a neighbouring entrance.
        # Keep the rest restrained where there is no direct line of sight.
        r.sill(a+.012,b-.012,r.base+.021,h-.031,.059,d-.035,FACE)
        return
    w=b-a
    # A pale perimeter visor with a dark joint, high above the red frame.
    r.sill(a+.012,b-.014,h-.816,h-.021,.036,d-.026,EDGE)
    r.sill((.88 if side else a+.026),(r.length-.88 if front else b-.026),h-1.103,h-.794,.854,d-.093,DARK)
    g=1.232 if side else a+.029
    k=r.length-1.232 if front else b-.026
    ribbon(r,g,k,6.4,h-1.074,1.24,4.28,PANE,TINT)
    for i in range(1,6):
        z=6.43+i*(h-7.53)/6
        r.sill(g-.065,k+.064,z,z+.028,1.167,1.261,RAIL)
    if side:
        # The western volume hangs over an open vehicle bay. Split the
        # red wall into four returns around a real recessed strip window.
        i,j=a+.022,b-2.68
        r.sill(d-.56,b-.037,.028,3.162,d-.521,d-.067,FACE)
        r.sill(i,j,3.192,4.104,.065,1.673,RED)
        r.sill(i,j,4.673,6.432,.065,1.673,RED)
        r.sill(i,i+1.26,4.104,4.673,.065,1.673,RED)
        r.sill(i+.38*w,j,4.104,4.673,.065,1.673,RED)
        r.quad(i+1.24,i+.38*w,4.089,4.694,1.138,SLOT)
        r.sill(j+.027,b-.051,5.093,h-.77,.12,1.568,EDGE)
        return
    # Looking north, the right façade end is first along this OSM edge.
    # The upper glass extends across the entry. The lower red beam stops
    # early, leaving a much lower white canopy to shelter the doors.
    ribbon(r,a+.037,a+.508*w,.091,3.185,d-.223,1.75,SMOKE,RAIL)
    r.sill(a+.509*w,r.length-d+.505,.043,3.176,d-.507,d-.048,FACE)
    for u,v in spans(a+.514*w,r.length-d+.48,4):
        r.quad(u+.273,v-.31,.082,2.537,d-.531,STONE)
        r.sill(u+.092,u+.409,.037,3.161,2.66,d-.312,FACE)
    ribbon(r,a+.027,b-2.341,3.34,5.99,2.725,2.47,MEZZ,METAL)
    r.sill(a+.03,a+1.16,2.96,h-.572,.071,2.18,EDGE)
    r.sill(a+1.15,a+2.42,3.013,11.84,1.535,2.754,BASE)
    r.sill(a+1.81,b-.022,5.717,6.493,.068,1.686,RED)
    r.sill(a+1.81,b-.022,5.935,6.29,2.313,2.803,RED)
    for i,j in ((a+1.81,b-10.82),(b-3.58,b-.022)):
        r.sill(i,j,5.968,6.308,1.639,2.362,RED)
    r.sill(b-.83,b-.022,3.186,5.974,.067,2.842,RED)
    r.sill(b-.862,b-.381,3.226,5.964,2.65,2.904,RED)
    r.sill(a+.543*w,b-.053,3.126,3.681,.103,2.933,RED)
    r.sill(a+.052,a+.516*w,2.982,3.781,.054,d-.183,EDGE)
    for i,j in spans(a+1.278,b-.218,7):
        r.sill(i+.033,i+.318,.014,5.953,1.858,2.141,FACE)
    for x in (a+.081*w,a+.228*w,a+.417*w):
        r.sill(x,x+.177,.039,3.041,.214,.482,EDGE)
    for x in (a+.29*w,a+.421*w):
        r.sill(x,x+.157,.087,3.099,d-.689,d-.283,EDGE)
