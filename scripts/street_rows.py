"""Reversible rows along Balboa and Calle 50.

Footprints, inner rings, mapped parts and roof tags are from OSM.
Elevations are illustrative. See each block's photographic register in
evidence/streets/ and the review targets in STREETS.md.
Map data © OpenStreetMap contributors, ODbL 1.0.
"""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from shapely import Polygon,Point,LineString,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely import MultiPoint, maximum_inscribed_circle, voronoi_polygons, delaunay_triangles
from shapely.ops import split
from centro_blender import Builder, make_poly, surfaces, pieces
import santa_ana_fronts as santa
import central_fronts as central
import calle50_west as west
import calle50_central as mid
import calle50_obarrio as east
import calle50_multibank as bank

# Edge starts (rounded metres) select the exposed frontage, never a
# shared party wall. Entries have a profile, bay width and finish estimate.
PROFILES = {
    'w1488880363':('island',3.5,0xe9e4d9,[(1979,412),(1992,410),(1975,382),(2009,400),(1985,382)]),
    'w342631432':('porch',3.2,0xecdbcc,[(315,-47),(335,-53),(308,-60),(311,-69),(327,-22),(325,-39),(342,-35),(320,-77)]),
    'w342631460':('stack',3.68,0xd5c1ac,[(354,-79),(339,-94),(324,-78),(339,-64)]),
    'w1470028832':('gallery',4.3,0xe4e3d6,[(299,8),(280,-62),(255,-40),(310,-15),(259,-33),(311,-24)]),
    'w1319998977':('bank',4.16,0xece6da,[(2242,-2670),(2196,-2661),(2238,-2691),(2214,-2686)]),
    'w1328660444':('porch',3.34,0xf0d4bc,[(2210,-2598),(2229,-2599),(2228,-2607),(2229,-2616)]),
    'w1328660445':('stack',3.47,0xc7d6d6,[(2230,-2633),(2240,-2635),(2233,-2618),(2243,-2620)]),
    'w1328660456':('gallery',3.19,0xd8bda0,[(2257,-2603),(2239,-2599),(2254,-2620),(2235,-2617)]),
    'w385888308':('ribbon',3.1,0xe3ddd1,[(2330,-2679),(2320,-2677),(2325,-2705)]),
    'w1317288363':('stack',3.38,0xe5cdba,[(2324,-2649),(2340,-2628),(2336,-2652),(2327,-2635)]),
    'w227992362':('pier',3.17,0xe3ddd3,[(45,-1367),(55,-1372),(45,-1345),(73,-1350),(60,-1342),(67,-1360),(70,-1378),(37,-1358),(64,-1374),(78,-1365),(52,-1350)]),
    'w1433563271':('warehouse',4.83,0xd4cfbf,[(524,-1650),(556,-1596),(579,-1609)]),
    'w1286594653':('sanctuary',3.24,0xf1e5d6,[(1126,-2407),(1130,-2386),(1161,-2381)]),
    'w383673784':('canopy',3.85,0xe1ccaa,[(-562,-999)]),
    'w383647797':('pier',4.22,0xe9e4d8,[(-434,-982),(-449,-971),(-466,-1031),(-482,-1048),(-442,-997),(-451,-1004)]),
    'w383673788':('shopband',3.73,0xc4cecc,[(-380,-1163),(-399,-1152)]),
    'w383673793':('cornice',3.38,0xe8d5bc,[(-399,-1095),(-358,-1120),(-348,-1104),(-393,-1086),(-369,-1091)]),
    'w383673792':('ribbon',3.24,0xe5dbca,[(-364,-1172),(-388,-1182)]),
    'w383679710':('gallery',3.14,0xc9dce3,[(-355,-1123),(-345,-1131),(-335,-1136),(-348,-1112),(-340,-1115),(-336,-1108),(-327,-1125),(-333,-1119),(-329,-1113)]),
    'w383673789':('bank',4.35,0xe1dac9,[(-295,-1212),(-343,-1192)]),
    'w383638699':('shopband',4.52,0xe3dacb,[(-1262,-894),(-1230,-887),(-1228,-884)]),
    'w383638704':('gallery',3.78,0xefe3cc,[(-1167,-913),(-1169,-922),(-1191,-908),
                  (-1193,-910),(-1193,-913)]),
    'w1315717693':('pier',3.36,0xdae0df,[(-1183,-881),(-1158,-886),(-1166,-875),(-1161,-852)]),
    'w383639826':('porch',3.43,0xe3d5bb,[(-1039,-939),(-1078,-931),(-1042,-951)]),
    'w383639824':('cornice',3.16,0xe5c4a9,[(-870,-941),(-840,-933),(-843,-918)]),
    'w383809412':('canopy',3.64,0xefeadb,[(-837,-983),(-840,-1000),(-878,-1016),
                  (-842,-1007),(-845,-1023)]),
    'w383809408':('ribbon',3.89,0xccd6d9,[(-759,-959),(-751,-962),(-753,-974),
                  (-783,-968),(-788,-962),(-786,-953)]),
    'w384887909':('stack',3.17,0xd8d2bc,[(-700,-960),(-687,-963),(-715,-980),(-703,-985),(-692,-987)]),
    'w1050667713':('slab',3.38,0xe6dec8,[(-2058,1259),(-2116,1277),
                  (-2113,1285),(-2062,1251),(-2084,1261),(-2096,1262),(-2052,1262),(-2118,1294),(-2059,1248)]),
    'w385158350':('terrace',3.23,0xf0d9c4,[(-1992,1163),(-1971,1172),
                  (-1966,1161),(-2024,1137),(-1987,1152),(-2028,1149)]),
    'w1049492533':('cornice',3.41,0xdfc99e, [(-2299,1355)]),
    'w386030128':('gallery',3.06,0xbfcfc9, [(-2290,1372)]),
    'r18298959':('warehouse',4.36,0xddd7c9, [(-2278,1354),(-2277,1293)]),
    'w1049492516':('ribbon',2.97,0xe8d8ba, [(-2277,1365),(-2251,1353)]),
    'w385158354':('transom',3.56,0xcad6d3, [(-2247,1363),(-2271,1373)]),
    'w385158357':('canopy',3.25,0xf0dcb4, [(-2224,1353)]),
    'r18226470':('gable',3.44,0xf3e6d5, [(-2261,1386),(-2205,1373)]),
    'w385158361':('porch',3.14,0xddd8ce, [(-2206,1345)]),
    'w385158364':('stack',2.79,0xe9d1ba, [(-2191,1338)]),
    'w385158367':('gallery',3.64,0xd6dddb, [(-2160,1321)]),
    'w384093930':('pier',4.35,0xe3d6af, [(-2141,1315),(-2150,1296)]),
}

AUTO,ROOF,FACE,EDGE,DARK,PANE,SMOKE,METAL,STONE,ACCENT,STEP,PLASTER,LOW=range(13)


class Row:
    """Projected opening profile along one exterior wall of a part."""
    def __init__(self,m,line):
        self.m=m
        self.a,self.b,c,d,self.base,self.h=line
        self.length=hypot(c-self.a,d-self.b)
        self.u,self.v=(c-self.a)/self.length,(d-self.b)/self.length

    def pt(self,t,y):
        return self.a+self.u*t-self.v*y,self.b+self.v*t+self.u*y

    def quad(self,i,j,lo,hi,depth,mat):
        Builder.wall(self.m,*self.pt(i,depth),*self.pt(j,depth),lo,hi,mat)

    def sill(self,i,j,lo,hi,near,far,mat,complete=True):
        assert i<j and lo<hi and near<far
        a,b,c,d=[self.pt(*p) for p in [(i,near),(j,near),(j,far),(i,far)]]
        Builder.wall(self.m,*a,*b,lo,hi,mat)
        self.m.face(mat,[(*d,hi),(*c,hi),(*b,hi),(*a,hi)])
        self.m.face(DARK,[(*a,lo),(*b,lo),(*c,lo),(*d,lo)])
        if complete:
            Builder.wall(self.m,*d,*a,lo,hi,mat)
            Builder.wall(self.m,*b,*c,lo,hi,mat)

    def slab(self,i,j,near,far,y,mat,down=False):
        pts=[(*self.pt(t,d),y) for t,d in [(i,far),(j,far),(j,near),(i,near)]]
        self.m.face(mat,pts[::-1] if down else pts)

    def reveal(self,i,j,y,head,depth,mat):
        self.quad(i,j,y,head,depth,mat)
        Builder.wall(self.m,*self.pt(i,0),*self.pt(i,depth),y,head,FACE)
        Builder.wall(self.m,*self.pt(j,depth),*self.pt(j,0),y,head,FACE)
        self.slab(i,j,0,depth,head,DARK,True)

    def fit(self,outline,pad,depth):
        # A kiosk or a narrow side wing may be shallower than a regular bay.
        # Fit the entire recess inside its own OSM roof polygon.
        while depth>.23:
            shape=Polygon([self.pt(x,k) for x,k in (
                (pad,0),(self.length-pad,0),(self.length-pad,depth),(pad,depth))])
            if outline.covers(shape):
                return depth
            depth*=.67
        return 0

    def datum(self,t):
        x,z=self.pt(t,0)
        v=min(self.m.curb,key=lambda p:(p[0]-x)**2+(p[1]-z)**2)
        h=round(v[2]-self.m.ground+.146,2)
        # The exporter lowers exactly zero to the building's foundation toe.
        return .01 if h==0 else h

    def apron(self,left,right,depth):
        """An in-lot walk and curb, tied to the same sampled grade as the viewer."""
        count=max(2,round((right-left)/1.4))
        for j in range(count):
            a=left+(right-left)*j/count
            b=left+(right-left)*(j+1)/count
            ha,hb=self.datum(a),self.datum(b)
            def band(d,e,slot):
                self.m.face(slot,[(*self.pt(a,e),ha),(*self.pt(b,e),hb),
                                  (*self.pt(b,d),hb),(*self.pt(a,d),ha)])
            band(.006,.135,EDGE)
            band(.135,depth,STEP)
            pa,pb=self.pt(a,.006),self.pt(b,.006)
            self.m.face(STONE,[(*pa,0),(*pa,ha),(*pb,hb),(*pb,0)])

    def shore_return(self,lot,levels,top):
        """A shallow loggia for a narrow, angled face on the bay."""
        left=min(.63,self.length*.145)
        right=self.length-left
        wanted=1.02 if self.m.ref=='w1488880363' else .72
        depth=self.fit(lot,left-.05,wanted)-.05
        if depth<.36:
            return False
        self.quad(0,left,0,top,0,FACE)
        self.quad(right,self.length,0,top,0,FACE)
        self.reveal(left,right,0,top,depth,PANE)
        self.apron(left,right,depth)
        width=right-left
        posts=max(2,round(width/.83))
        for n in range(levels):
            y=n*top/levels
            head=(n+1)*top/levels
            foot=y+.164 if n else max(self.datum(left),self.datum(right))+.039
            self.sill(left,right,head-.25,head,.048,depth+.025,EDGE)
            if n:
                self.sill(left,right,y+.016,foot,.025,depth+.01,EDGE)
                self.sill(left+.018,right-.018,foot+.89,foot+.976,.054,.174,METAL)
                # End posts sit inside the two full-height corner jambs.
                for j in range(posts+1):
                    t=left+.08+(width-.16)*j/posts
                    self.sill(t-.034,t+.034,foot-.01,foot+.904,.083,.154,METAL)
                self.sill(left,right,foot,foot+.078,depth-.087,depth+.02,METAL)
            else:
                self.sill(left,right,foot-.023,foot+.85,.081,depth+.02,FACE)
            count=max(2,round(width/1.42))
            for j in range(1,count):
                t=left+width*j/count
                self.sill(t-.052,t+.052,foot+.01,head-.232,depth-.156,depth+.031,EDGE)
        return True

    def island_level(self,n,lo,hi,depth,left,right,bays,graded):
        """Pale perimeter frame, dark terrace recess and a thin rail."""
        width=(right-left)/bays
        street=(round(self.a),round(self.b))==(1979,412)
        self.sill(left,right,hi-.235,hi-.022,.013,depth+.021,EDGE)
        for j in range(bays):
            a,b=left+j*width,left+(j+1)*width
            mid=(a+b)/2
            entrance=street and n==0 and j==bays//2
            x=lo if not graded else max(self.datum(a),self.datum(b))+.045
            if j==0:
                self.sill(a,a+.142,lo,hi-.237,.021,depth+.019,EDGE)
            self.sill(b-.131,b if j==bays-1 else b+.13,lo,hi-.237,.021,depth+.019,EDGE)
            self.sill(mid-.047,mid+.047,x+.046,hi-.24,depth-.177,depth+.024,METAL)
            if entrance:
                self.sill(a+.147,b-.147,x-.161,x+.068,.085,depth+.012,STEP)
                self.sill(a+.125,b-.125,hi-.568,hi-.322,.008,depth-.04,METAL)
                for t in (a+.225,b-.225):
                    self.sill(t-.09,t+.09,x+.067,hi-.565,.112,depth-.015,STONE)
                for t in (mid-.66,mid+.66):
                    self.sill(t-.065,t+.065,x+.071,hi-.502,depth-.252,depth+.016,EDGE)
            elif n==0:
                self.sill(a+.153,b-.153,x+.01,x+.79,.134,depth,FACE)
                self.sill(a+.16,b-.16,x+.802,x+.899,.11,depth-.03,STONE)
            elif (j==0 and not street) or (j+n)%6==1:
                # Short screens at staggered corners, wholly inside the lot.
                self.sill(a+.156,b-.158,lo+.028,hi-.235,.31,depth-.026,FACE)
                self.sill(mid-.094,mid+.094,lo+.093,hi-.269,.16,.331,STONE)
            else:
                self.sill(a+.13,b-.13,lo+.028,lo+.19,.012,depth-.01,EDGE)
                # A door track and jambs sit behind each usable terrace.
                self.sill(a+.166,b-.166,lo+.187,lo+.254,depth-.124,depth+.018,METAL)
                for t in (a+.248,b-.248):
                    self.sill(t-.074,t+.074,lo+.221,hi-.218,depth-.18,depth+.016,FACE)
                self.sill(mid+.133,mid+.192,lo+.976,lo+1.44,depth-.24,depth-.068,EDGE)
                self.sill(a+.152,b-.151,lo+.185,lo+.584,.078,.242,STONE)
                for t in (a+.216,mid,b-.216):
                    self.sill(t-.028,t+.029,lo+.582,lo+1.057,.12,.214,METAL)
                self.sill(a+.147,b-.146,lo+1.054,lo+1.119,.081,.231,METAL)

    def sanctuary(self,left,right,depth,top,graded):
        """A tall colonnade and one shaded portal. No unverified symbols."""
        bays=max(5,round((right-left)/3.1)//2*2+1)
        span=(right-left)/bays
        # Keep the reveals vertical across both upper storeys. A full
        # shop window at each level would hide the hall behind the porch.
        self.sill(left,right,top-.34,top,.023,depth+.018,EDGE)
        self.sill(left,right,top-.51,top-.345,.11,depth-.02,STONE)
        for j in range(bays):
            x,y=left+span*j,left+span*(j+1)
            floor=(max(self.datum(x),self.datum(y))+.04 if graded else self.base)
            if j==0:
                self.sill(x,x+.24,self.base,top-.341,.104,depth+.012,FACE)
            self.sill(y-.24,y if j==bays-1 else y+.24,self.base,top-.341,.104,depth+.012,FACE)
            mid=(x+y)/2
            if j==bays//2 and (round(self.a),round(self.b))==(1126,-2407):
                # Project the surround towards the street. The inner
                # jambs and shaded glass stay behind the outer fins.
                self.sill(x+.03,y-.03,floor-.149,floor+.052,.036,depth+.019,STEP)
                self.sill(x+.083,y-.083,floor+.055,floor+.14,.336,depth+.012,EDGE)
                for u in (x+.14,y-.14):
                    self.sill(u-.092,u+.092,floor+.14,3.036,.042,depth-.37,STONE)
                    self.sill(u-.07,u+.07,floor+.14,3.04,.014,.071,EDGE)
                self.sill(x-.366,y+.366,3.04,3.297,.018,depth+.021,EDGE)
                self.sill(x-.364,y+.364,2.909,3.029,.011,.19,ACCENT)
                self.sill(x+.188,y-.188,2.85,3.038,.105,depth+.01,STONE)
                for u in (x+.385,mid,y-.385):
                    self.sill(u-.057,u+.057,floor+.057,2.91,depth-.214,depth+.017,METAL)
                base=3.28
            else:
                self.sill(x+.212,y-.212,self.base,3.95,.37,depth+.012,FACE)
                self.sill(x+.214,y-.214,self.base,.52,.194,.41,STONE)
                self.sill(x+.172,y-.172,3.94,4.108,.11,depth-.015,EDGE)
                base=4.1
            for place in (.33,.67):
                u=x+place*span
                self.sill(u-.057,u+.057,base,top-.51,depth*.62,depth+.011,STONE)

    def level(self,style,n,lo,hi,depth,left,right,bays,entrance,graded=False):
        # Keep groups aligned vertically while varying the bay rhythm
        # from one building to the next. Widths are relative estimates.
        pattern={'cornice':(.86,1.28,.86),'gallery':(1.08,.92),
                 'pier':(1.16,.84),'warehouse':(1.24,.92,.92,.92),
                 'porch':(.84,1.09,1.14,1.09,.84),'canopy':(.91,.91,1.18),
                 'transom':(1.22,.89,.89),'stack':(.87,1.13),
                 'bank':(.78,1.44,.78)}.get(style,(1.,))
        widths=[pattern[i%len(pattern)] for i in range(bays)]
        scale=(right-left)/sum(widths)
        shade=style in ('transom','cornice') or n==0
        residential=style in ('porch','gallery','stack')
        drop=hi-.2
        # Continuous structural bands bridge individual openings but leave
        # the inset behind clear of default shader glazing.
        width=min(.38 if style in ('cornice','porch','stack') else .212,depth*.4)
        self.sill(left,right,drop,hi,.031,depth+.014,EDGE)
        q=lo+1.03 if not entrance else lo+.48
        sliding=(residential and not entrance and self.m.row['district'] in
                 ('callecincuentaeste','paitillapunta'))
        if not entrance and not sliding:
            self.sill(left+.037,right-.037,q-.17,q,depth-width,depth+.028,FACE)
        if style=='shopband' and not entrance:
            # One supported horizontal shade from jamb to jamb. A
            # separate transom used to cut back through the infill.
            self.sill(left,right,drop-.325,drop-.151,.065,depth+.013,ACCENT)
            self.sill(left,right,q-.095,q+.077,.079,depth+.014,EDGE)
        entry_edge={'w227992362':(45,-1367),'w1433563271':(524,-1650),
                        'w1319998977':(2242,-2670),'w1328660444':(2210,-2598),
                        'w1328660445':(2230,-2633),'w1328660456':(2257,-2603),
                        'w385888308':(2330,-2679),'w1317288363':(2324,-2649),
                        'w342631432':(315,-47),'w342631460':(354,-79),
                        'w1470028832':(299,8)}
        y=left
        for k,w in enumerate(widths):
            x,space=y,scale*w
            y=x+space
            center=(x+y)/2
            opening=entrance and (k==bays//2 or k%3==1)
            # Keep one clearly marked public entry at the stepped
            # office and at the head of the commercial hall.
            if self.m.ref in entry_edge:
                opening=entrance and k==bays//2 and (round(self.a),round(self.b))==entry_edge[self.m.ref]
            if graded:
                lo=max(self.datum(x),self.datum(y))+.037
                q=lo+.48
                if opening:
                    # A shallow contrasting landing behind the public edge.
                    self.sill(x+.301,y-.301,lo-.207,lo+.047,depth*.48,depth+.03,STONE)
                    self.sill(x+.279,y-.279,lo+.054,lo+.112,depth*.473,depth-.008,EDGE)
            pier=.135 if residential else .172
            if style in ('pier','warehouse','bank'):
                pier=.265
            if style=='bank':
                # Pair slim vertical fins on the deeper commercial bays.
                if n==0:
                    for t in ([x+.046,y-.18] if not k else [y-.18]):
                        self.sill(t,t+.134,self.base,self.h-.026,.056,depth*.44,EDGE)
                if not entrance:
                    self.sill(x+.28,y-.28,q-.135,q+.094,.24,depth-.026,METAL)
                    self.sill(center-.074,center+.074,q,hi-.24,.34,depth-.085,EDGE)
            if not entrance and style in ('cornice','transom','gable'):
                pier=space*(.144 if style=='gable' else .103)
            inside=depth*.23 if entrance else depth*(.27 if style in ('pier','warehouse','stack') else .48)
            # One structural pier per jamb shared by adjacent spans.
            foot=0 if graded else lo+.03
            if not k:
                self.sill(x,x+pier,foot,drop-.03,inside,depth+.016,FACE)
            end=y if k==bays-1 else y+pier
            self.sill(y-pier,end,foot,drop-.03,inside,depth+.016,FACE)
            if (opening and k==bays//2 and depth>.72 and space>2.2
                    and (style=='shopband' or self.m.ref in
                         ('w383639826','w383639824','w384887909') or
                         self.m.row['district'] not in
                         ('santaanacentral','santaanaeste','callecincuentaoeste'))):
                # A deep framed lobby and a projecting hood distinguish
                # the door from tinted shop windows on the same frontage.
                compact=self.m.ref=='w342631460'
                a,b=(center-.94,center+.94) if compact else (x,y)
                post=.076 if compact else .119
                for t in (a+pier+.05,b-pier-.05):
                    self.sill(t-post,t+post,lo+.062,drop-.415,.154,depth-.04,ACCENT)
                self.sill(a-.04,b+.04,drop-.665,drop-.445,.008,depth*.924,EDGE)
                self.sill(a-.014,b+.014,drop-.827,drop-.672,.017,depth*.814,METAL)
                for t in (center-.127,center+.127):
                    self.sill(t-.035,t+.035,lo+.795,lo+1.385,depth-.244,depth-.038,EDGE)
            if opening:
                # The awning and the returned door surround sit entirely
                # inside the lot. Recess selected entry bays further than
                # the neighboring display windows.
                self.sill(x+.007,y-.007,drop-.573,drop-.448,.012,depth*.91,ACCENT)
                for t in (x+pier+.045,y-pier-.045):
                    self.sill(t-.044,t+.044,lo+.044,drop-.584,
                              depth*.74,depth+.019,STONE)
                for k2 in (-1,0,1):
                    t=center+k2*min(.74,.26*space)
                    self.sill(t-.044,t+.044,lo+(.135 if graded else .09),drop-.22,
                              depth-.136,depth+.016,METAL)
                self.sill(x+pier,y-pier,drop-.31,drop-.184,
                          depth-.17,depth+.083,ACCENT)
            elif (sliding and (style!='porch' or k not in (0,bays-1))
                  and (style!='stack' or (k+n)%2)):
                # A sliding door needs a low track, not a window-height
                # wall hidden immediately behind the balcony rail.
                self.sill(x+pier,y-pier,lo+.19,lo+.237,depth-.14,depth+.01,METAL)
                self.sill(x+pier,y-pier,drop-.39,drop-.294,depth-.119,depth+.01,EDGE)
                for u in (x+pier+.078,center,y-pier-.078):
                    self.sill(u-.049,u+.049,lo+.204,drop-.313,
                              depth-.143,depth+.014,EDGE)
                self.sill(center+.121,center+.169,lo+1.04,lo+1.46,
                          depth-.208,depth-.061,METAL)
            else:
                self.sill(x+pier,y-pier,lo+.036,q-.04,depth-.105,depth+.02,
                          STONE if entrance else FACE)
                self.sill(center-.04,center+.04,q+.018,drop-.032,
                          depth-.13,depth+.028,METAL)
            if shade and style in ('canopy','transom','cornice','gable','gallery'):
                self.sill(x+.031,y-.031,drop-.42,drop-.29,
                          .053,depth*.842,ACCENT)
            if not entrance and style=='porch' and k in (0,bays-1):
                self.sill(x+.032,y-.032,lo+.042,drop-.042,.066,depth-.02,FACE)
                for k2 in (-1,0,1):
                    t=center+k2*.331
                    self.quad(t-.071,t+.071,q,drop-.31,.051,DARK)
            elif residential and not entrance and (style!='stack' or (k+n)%2):
                # Balcony strips with closed returns. The rail stands off the glass.
                self.sill(x+.05,y-.05,lo+.014,lo+.186,.013,depth,EDGE)
                if style=='gallery':
                    for i in range(7):
                        t=x+.18+i*(space-.36)/6
                        self.sill(t-.038,t+.038,lo+.175,lo+.994,.083,.181,METAL)
                    self.sill(x+.121,y-.121,lo+.22,lo+.369,.038,.216,ACCENT)
                else:
                    self.sill(x+.127,y-.127,lo+.19,lo+.84,.114,.211,
                              ACCENT if style=='stack' else FACE)
                self.sill(x+.107,y-.107,lo+.98,lo+1.059,.073,.216,METAL)
                for fraction in (() if style=='gallery' else (.09,.50,.91)):
                    t=x+space*fraction
                    self.sill(t-.044,t+.044,lo+.84,lo+.984,.115,.196,METAL)
            elif style=='warehouse' and not entrance:
                # Narrow ventilation strips for service facades.
                supply=self.m.ref=='w1433563271'
                if k%4 or not supply:
                    margin=pier+.072 if supply else .37
                    for j in range(3):
                        y0=drop-.86+j*.222
                        self.sill(x+margin,y-margin,y0,y0+.073,inside-.02,depth-.017,EDGE)
                if not k%4:
                    self.sill(x+.041,y-.041,q-.09,drop-.023,.055,inside-.054,FACE)
            elif style=='cornice' and not entrance:
                self.sill(x+.101,y-.101,q-.152,q+.028,.046,depth*.77,EDGE)
                self.sill(x+.19,y-.19,drop-.475,drop-.362,.041,depth*.73,EDGE)
            elif style=='transom' and not entrance and (k%3==0):
                self.sill(x+.022,y-.022,q-.024,drop-.049,.125,depth-.051,FACE)
                self.sill(x+.088,y-.088,drop-.514,drop-.384,.037,.153,ACCENT)
            elif style=='transom':
                self.sill(x+.035,y-.035,drop-.714,drop-.604,.115,depth-.032,METAL)
            elif style=='canopy' and not entrance:
                self.sill(x+.039,y-.039,lo+.049,q-.071,.054,depth-.119,ACCENT)
            elif style in ('pier','ribbon') and not entrance:
                self.sill(x+.1,y-.1,drop-.14,drop-.04,.066,depth-.035,EDGE)


    def draw(self,lot,style,bay,levels,top):
        residential=style in ('porch','stack','gallery','slab','island')
        pad=min(.94,self.length*.094)
        wanted=2.18 if style=='slab' else (1.47 if residential else 1.1)
        graded=not self.base and (self.m.ref in ('w1050667713','w385158350')
                                 or self.m.row['district']!='santaanacentral')
        if graded:
            wanted=2.46 if self.m.ref=='w1050667713' else 2.08
        if self.m.ref in central.FINISHES:
            wanted={central.KODAK:1.37,central.PANTERA:2.42,
                    central.TEXTURA:2.22}.get(self.m.ref,1.92)
            if self.m.ref==central.TEXTURA and self.v<0:
                pad=2.33
        if self.m.ref in west.WALLS:
            wanted=west.depth(self)
        if self.m.ref in mid.WALLS:
            wanted=mid.depth(self)
        if self.m.ref==bank.SITE:
            wanted=4.6
            pad=.41
        if self.m.ref in east.WALLS:
            wanted=east.depth(self)
            if self.m.ref==east.FRONT:
                pad=.344
            elif self.m.ref==east.CHURCH:
                pad=.367
        # A small return where a lower part joins the wall can clip the
        # opening at one end. Try wider jambs before leaving it unglazed.
        # The cap spans 94 mm past the jamb, and its facing projects
        # slightly behind the glass. Test the trim in the acute corner too.
        trim=0. if self.m.row['district'] in ('santaanaeste','santaanacentral') else .127
        depth=self.fit(lot,pad-trim,wanted+trim)-trim
        while depth<.27 and 2*(pad+.35)+5.4<=self.length and pad<3.8:
            pad+=.35
            depth=self.fit(lot,pad-trim,wanted+trim)-trim
        if depth<.27:
            return False
        left,right=pad,self.length-pad
        bays=max(2,round((right-left)/bay))
        open_ends=self.m.ref==central.TEXTURA and self.u<-.8
        if open_ends:
            # The projecting gallery returns before the masonry, leaving
            # the balustrade visible side-on at both ends of the block.
            for x,y in ((0,left),(right,self.length)):
                self.quad(x,y,self.base,top,1.28,FACE)
            Builder.wall(self.m,*self.pt(0,0),*self.pt(0,1.28),self.base,top,FACE)
            Builder.wall(self.m,*self.pt(self.length,1.28),*self.pt(self.length,0),self.base,top,FACE)
        elif self.m.ref==bank.SITE:
            bank.corners(self,left,right,top)
        elif self.m.ref==east.FRONT:
            east.glass_ends(self,left,right,top)
        elif self.m.ref==east.CHURCH:
            east.gallery_ends(self,left,right,top)
        elif self.m.ref==mid.MADISON:
            mid.madison_jambs(self,left,right,top)
        elif self.m.ref==west.JUSTO and not self.base:
            for x,z in ((0,left),(right,self.length)):
                self.quad(x,z,0,2.24,0,FACE)
                self.quad(x,z,2.24,2.99,0,ACCENT)
                self.quad(x,z,2.99,top,0,FACE)
        else:
            self.quad(0,pad,self.base,top,0,FACE)
            self.quad(right,self.length,self.base,top,0,FACE)
        first=0 if not self.base else round(self.base/(self.h/levels))
        num=max(1,levels-first)
        dy=(top-self.base)/num
        if open_ends:
            self.quad(left,right,self.base,top,depth,PANE)
            Builder.wall(self.m,*self.pt(left,1.28),*self.pt(left,depth),self.base,top,FACE)
            Builder.wall(self.m,*self.pt(right,depth),*self.pt(right,1.28),self.base,top,FACE)
            self.slab(left,right,0,depth,top,DARK,True)
        elif self.m.ref==bank.SITE:
            bank.reveal(self,left,right,depth,top)
        else:
            self.reveal(left,right,self.base,top,depth,PANE if residential else SMOKE)
        if graded:
            self.apron(left,right,depth)
        elif not self.base:
            self.slab(left,right,0,depth,.029,STEP)
            self.quad(left,right,0,.029,.015,STONE)
        if self.m.ref in central.FINISHES:
            central.decorate(self,left,right,depth,dy,top,num)
            return True
        if self.m.ref in west.WALLS:
            west.decorate(self,left,right,depth,dy,top,num)
            return True
        if self.m.ref in mid.WALLS:
            mid.decorate(self,left,right,depth,dy,top,num)
            return True
        if self.m.ref==bank.SITE:
            bank.decorate(self,left,right,depth,top)
            return True
        if self.m.ref in east.WALLS:
            east.decorate(self,left,right,depth,dy,top,num)
            return True
        if self.m.ref in (santa.GEMELAS,santa.COSTA):
            santa.decorate(self,left,right,depth,dy,top,first,num)
            return True
        if style=='sanctuary':
            self.sanctuary(left,right,depth,top,graded)
            return True
        for j in range(num):
            lo=self.base+j*dy
            hi=self.base+(j+1)*dy
            if style=='island':
                self.island_level(first+j,lo,hi,depth,left,right,bays,graded and j==0)
                continue
            self.level(style,first+j,lo,hi,depth,left,right,bays,j==0 and not self.base,graded and j==0)
        if not self.base:
            self.sill(left-.094,right+.094,dy-.39,dy-.215,.007,depth+.014,
                      ACCENT if style!='transom' else EDGE)
            if style in ('canopy','warehouse'):
                self.sill(left+.081,right-.081,dy-.69,dy-.416,.036,.093,METAL)
        return True


class Hip:
    """Follow a hipped OSM outline and keep both returns of a bent building.

    The edge-to-ridge rise is an estimate. Internal samples of the medial
    lines of the polygon join all corners back to a common eave. Where a
    wing is narrow its roof stays lower than the main ridge.
    """
    def __init__(self,m,h):
        self.m=m
        self.top=h
        self.eave=h-min(1.44,h*.127)

    def cap(self,p):
        circle=maximum_inscribed_circle(p,tolerance=.01)
        mid=tuple(circle.coords[0])
        radius=circle.length
        ring=p.segmentize(1.4)
        points=list(ring.exterior.coords)[:-1]
        for hole in ring.interiors:
            points.extend(list(hole.coords)[:-1])
        # Retain only interior roof samples. Never bridge across a courtyard
        # or the cut-out between wings when triangulating the slopes.
        ridges=voronoi_polygons(MultiPoint(points),only_edges=True)
        sample=[mid]
        for edge in ridges.geoms:
            for v in edge.coords:
                if (p.contains(Point(v)) and p.boundary.distance(Point(v))>.45
                    and all(hypot(v[0]-x,v[1]-z)>.42 for x,z in sample)):
                    sample.append(v)
        def height(v):
            d=Point(v).distance(p.boundary)
            return self.eave+(self.top-self.eave)*min(d/radius,1)
        for tri in delaunay_triangles(MultiPoint(points+sample)).geoms:
            if tri.area<.001:
                continue
            for part in pieces(p.intersection(tri)):
                if part.area<.002:
                    continue
                for t in pieces(constrained_delaunay_triangles(part)):
                    pts=list(orient(t,sign=-1).exterior.coords)[:-1]
                    if t.area>.001:
                        self.m.face(ROOF,[(*v,height(v)) for v in pts])


class Gable:
    """Two pitched red planes over Kodak's ring and the lower flat insert.

    The gable shape and colors are tagged. Run, ridge and slope are estimates.
    Use the same clipping for the roof, ends and inner opening.
    """
    def __init__(self,m,top):
        self.m=m
        self.top=top
        self.eave=top-1.44
        ring=m.row["outline"][0]
        (a,b),(c,d)=max(zip(ring,ring[1:]+ring[:1]),
                        key=lambda pair:hypot(pair[1][0]-pair[0][0],pair[1][1]-pair[0][1]))
        length=hypot(c-a,d-b)
        self.u,self.v=(c-a)/length,(d-b)/length
        values=[z*self.u-x*self.v for x,z in ring]
        self.mid=(max(values)+min(values))*.5
        self.width=max((max(values)-min(values))*.5,.1)
        r=self.mid-(b*self.u-a*self.v)
        x,z=a-self.v*r,b+self.u*r
        self.ridge=LineString([(x-120*self.u,z-120*self.v),(x+120*self.u,z+120*self.v)])

    def d(self,p):
        return p[1]*self.u-p[0]*self.v-self.mid

    def height(self,p):
        return self.top-1.44*min(1,abs(self.d(p))/self.width)

    def cap(self,p):
        for half in split(p,self.ridge).geoms:
            for tri in pieces(constrained_delaunay_triangles(half)):
                points=list(orient(tri,sign=-1).exterior.coords)[:-1]
                self.m.face(ROOF,[(*k,self.height(k)) for k in points])

    def close(self,a,b):
        points=[a]
        f,g=self.d(a),self.d(b)
        if f*g<0:
            t=f/(f-g)
            points.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        points.append(b)
        for p,q in zip(points,points[1:]):
            ends=[(*p,self.eave),(*p,self.height(p)),(*q,self.height(q)),(*q,self.eave)]
            clipped=[]
            for x,z,y in ends:
                if not clipped or hypot(x-clipped[-1][0],z-clipped[-1][1])>.01 or abs(y-clipped[-1][2])>.01:
                    clipped.append((x,z,y))
            if len(clipped)>2:
                self.m.face(PLASTER,clipped)


def kodak_front(groups):
    """Resolve a centimetre seam between the gable and its two-storey insert.

    At city precision the two outlines almost meet. If the strip is left in
    place it hides the lower roof from the street and rejects every recess.
    Extend the lower volume to the common line. Use the same projected points
    in both roofs and the two exposed returns.
    """
    ((parent,h,_,_,caps,walls),(part,low,_,_,inset,below))=groups
    assert parent=='r18226470' and part=='w1435681916' and not below
    front=next(v for v in walls if (round(v[0]),round(v[1]))==(-2261,1386))
    a,b,c,d=front[:4]
    line=LineString([(a,b),(c,d)])
    ring=inset[0][0]
    close=[v for v in ring if line.distance(Point(v))<.055]
    assert len(close)==3
    at=lambda v:line.project(Point(v))
    l,r=sorted([tuple(line.interpolate(at(v)).coords[0]) for v in close],key=lambda v:at(v))[::2]
    inner=sorted([v for v in ring if v not in close],key=at)
    assert len(inner)==2
    p,q=inner
    inset[0][0]=[l,p,q,r]
    below.append([*l,*r,0,low])
    walls[:]=[v for v in walls if v[4]!=low and v!=front]
    walls.extend([[a,b,*l,0,h],[*r,c,d,0,h],[*l,*p,low,h],
                  [*p,*q,low,h],[*q,*r,low,h]])
    outer,well,hole=caps[0]
    assert [a,b] in outer and min(line.distance(Point(v)) for v in hole)<.055
    i=outer.index([a,b])
    assert outer[(i-1)%len(outer)]==[c,d]
    caps[0]=[outer[:i]+[r,q,p,l]+outer[i:],well]
    return [(round(r[0]),round(r[1])),(round(l[0]),round(l[1]))]


def costa_sur(groups):
    """Snap the dividing line to the two edges of the OSM parent.

    The rounded rear edge otherwise leaves a millimetre strip at five
    storeys behind the lower wing and obscures the roof step.
    """
    ((lower,lh,_,_,low,low_walls),(higher,hh,_,_,high,high_walls))=groups
    assert lower=='w1334922805' and higher=='w385158350'
    # Walk the two roofs with the same winding as the source.
    a,b,back,front,_=low[0][0]
    _,d,c,*_=high[0][0]
    def snap(q,r,v):
        s=LineString((q,r))
        assert s.distance(Point(v))<.05
        return tuple(s.interpolate(s.project(Point(v))).coords[0])
    g=snap(a,c,front)
    f=snap(b,d,back)
    low[0][0]=[a,b,f,g]
    high[0][0]=[g,f,d,c]
    low_walls[:]=[[*a,*g,0,lh],[*b,*a,0,lh],[*f,*b,0,lh]]
    high_walls[:]=[[*g,*c,0,hh],[*c,*d,0,hh],[*d,*f,0,hh],[*f,*g,lh,hh]]


# Rounded OSM boundaries can contain millimetre-wide pieces of the high
# roof wrapping around the low wings. In a street view these show up as
# isolated full-height walls. Keep the parent fixed and join the lower
# roofs to the *same* nodes on the perimeter before rebuilding the core.
JOINED = {'w383679710','w383673792','w383673793'}


def join_annexes(groups,outline):
    perimeter=Polygon(outline[0])
    assert perimeter.is_valid and len(outline)==1
    low,main=groups[:-1],groups[-1]
    edge=list(perimeter.exterior.coords)
    sides=[LineString((u,v)) for u,v in zip(edge,edge[1:])]
    joints=[{} for _ in sides]
    portions=[]
    for key,h,_,_,caps,_ in low:
        assert h < main[1] and len(caps)==len(caps[0])==1
        # Remove a tiny reversal on a straight run without eroding a corner.
        p=Polygon(caps[0][0])
        nodes=[]
        for v in list(p.exterior.coords)[:-1]:
            near={j for j,s in enumerate(sides) if s.distance(Point(v))<.025}
            nodes.append((v,near))
        points=[]
        for i,(v,near) in enumerate(nodes):
            if near & nodes[i-1][1] & nodes[(i+1)%len(nodes)][1]:
                continue
            if near:
                j=min(near)
                t=sides[j].project(Point(v))
                if t<.025:
                    v=edge[j]
                elif t>sides[j].length-.025:
                    v=edge[j+1]
                else:
                    v=sides[j].interpolate(t).coords[0]
                    joints[j][t]=v
            points.append(v)
        poly=Polygon(points)
        assert poly.is_valid and abs(poly.area-p.area)<.5
        portions.append((poly,h))
    outer=[]
    for v,extra in zip(edge,joints):
        outer.append(v)
        outer.extend(extra[k] for k in sorted(extra))
    core=Polygon(outer)
    for poly,_ in portions:
        core=core.difference(poly)
    assert core.geom_type=='Polygon' and not core.interiors
    assert abs(core.area+sum(p.area for p,_ in portions)-perimeter.area)<.001
    portions.append((core,main[1]))
    for (_,_,_,_,caps,walls),(poly,h) in zip(groups,portions):
        pts=list(orient(poly,sign=1).exterior.coords)
        caps[:]=[[pts[:-1]]]
        walls.clear()
        for a,b in zip(pts,pts[1:]):
            mid=LineString((a,b)).interpolate(.5,normalized=True)
            base=max((s for q,s in portions if q is not poly and
                      q.boundary.distance(mid)<.001),default=0)
            if h>base:
                walls.append([*a,*b,base,h])


def wing_profile(ref,key,a,b,length,style,bay):
    if ref=='w1050667713':
        if key=='w1328051320':
            return 'pier',4.51
        if length>53:
            return 'slab',bay
        if (round(a),round(b))==(-2096,1262):
            return 'transom',2.8
        return 'ribbon',3.1
    if ref=='w385158350':
        if (round(a),round(b)) in ((-1992,1163),(-1971,1172)):
            return ('porch' if key==ref else 'stack'),bay
        return 'ribbon',3.04
    return style,bay


def island_roof(m,p,h):
    """A continuous coping finishes the five storeys at their full height."""
    deck=p.buffer(-.42,join_style='mitre')
    assert deck.geom_type=='Polygon' and not deck.interiors
    # Top the reveals below a single rim. No trim shares a plane with the roof.
    m.roof(p.difference(deck),h,EDGE)
    m.roof(deck,h-.24,ROOF)
    for polygon,sign,base in ((p,1,h-.34),(deck,-1,h-.24)):
        ring=list(orient(polygon,sign=sign).exterior.coords)
        for a,b in zip(ring,ring[1:]):
            Builder.wall(m,*a,*b,base,h,EDGE)


def street_row(m):
    style,bay,finish,fronts=PROFILES[m.ref]
    tags=m.row['tags']
    roof=tags.get('roof:colour','#c2bcb1')
    if m.ref=='w383638704':
        roof=m.row['parts']['w1360499188']['tags']['roof:colour']
    color=int(roof[1:],16)
    low=int(m.row['parts'].get('w1435681916',{}).get('tags',{}).get(
        'roof:colour','#a39c92')[1:],16)
    # Palettes are schematic except where an OSM tag supplies the value.
    m.palette=[finish,color,finish,0xf8f2e6,0x434741,0x64838b,
               0x364b51,0x54666a,0x766d62,0x925e46 if style in
               ('cornice','stack','canopy','pier') else 0x638288,0xbbafa0,
               0xe6dece,low]
    santa.finishes(m)
    central.finishes(m)
    west.finishes(m)
    mid.finishes(m)
    east.finishes(m)
    bank.finishes(m)
    groups,method=surfaces(m.ref,m.row)
    if m.ref in JOINED:
        join_annexes(groups,m.row['outline'])
    if m.ref=='w385158350':
        costa_sur(groups)
    if m.ref=='r18226470':
        fronts=fronts+kodak_front(groups)
    count=0
    for key,h,basis,minimum,caps,walls in groups:
        level_tags=tags if key==m.ref else m.row['parts'][key]['tags']
        levels=int(level_tags['building:levels'])
        polygons=[make_poly(c) for c in caps]
        # Tova's gables are visible at both ends in the registered views.
        # Only the peak level count comes from the mapped outline here.
        gable=Gable(m,h) if level_tags.get('roof:shape')=='gabled' or m.ref==mid.TOVA else None
        hip=Hip(m,h) if level_tags.get('roof:shape')=='hipped' else None
        top=hip.eave if hip else gable.eave if gable else h
        if style=='island':
            top=h-.34
        if m.ref==west.PACIFIC:
            top=h-3.81
        if m.ref==west.ARTI:
            top=h-1.035
        for p in polygons:
            if style=='island':
                island_roof(m,p,h)
            elif m.ref==east.CHURCH:
                walls=east.split_roof(m,p,h)
            elif m.ref==west.PEDRECHI:
                walls=west.ped_sections(m,p,h)
            elif m.ref==west.ARTI:
                m.roof(p,top,ROOF)
            elif m.ref==west.PACIFIC:
                west.stair_roof(m,p,top,h)
            elif gable:
                gable.cap(p)
            elif hip:
                hip.cap(p)
            elif m.ref in JOINED and h<groups[-1][1]:
                m.roof(p,h,LOW)
            elif key=='w1360499187':
                m.roof(p,h,LOW)
            elif key=='w1435681916':
                m.roof(p,h,LOW)
            else:
                m.roof(p,h,ROOF)
        for a,b,c,d,lo,hi in walls:
            if m.ref in (west.PEDRECHI,east.CHURCH):
                top=hi
            if gable:
                gable.close((a,b),(c,d))
            # This edge list is already split at adjacent parts. Skip
            # tiny fragments and leave party walls uninterrupted.
            start=round(a),round(b)
            if (m.ref,start) in (('w1286594653',(1158,-2400)),
                                 ('w383673789',(-314,-1242)),
                                 ('w383673784',(-532,-1006))):
                # These returns share all or part of a wall with a neighbor.
                Builder.wall(m,a,b,c,d,lo,top,PLASTER)
                continue
            if m.ref in ('w1470028832','w342631432','w1488880363') and start not in fronts:
                # Follow all the short turns in the waterfront contour.
                # A standard full-depth balcony would crowd these corners.
                edge=Row(m,(a,b,c,d,lo,hi))
                if not edge.shore_return(polygons[0].buffer(.017),levels,top):
                    raise ValueError((m.ref,start,'Bay return does not fit'))
                count+=1
                continue
            chamfer=m.ref==west.ARTI and start==(-1230,-887)
            corner=m.ref==west.JUSTO and key=='w1360499187' and hypot(c-a,d-b)>2.4
            tova_end=m.ref==mid.TOVA and start in ((-497,-1039),(-487,-1044),(-475,-1036))
            above_annex=m.ref==mid.ANNEX and start==(-364,-1183) and lo>3
            low_gallery=m.ref==east.CHURCH and start==(1133,-2376)
            if ((start in fronts or m.ref==west.PEDRECHI or tova_end or above_annex or low_gallery) and
                    (hypot(c-a,d-b)>6 or chamfer or corner) and hi-lo>5):
                # The two sides of the north apartment and the return of
                # MultiBank share walls with mapped lower buildings.
                # Keep the lower two floors solid. Upper bays sit inside
                # their own parcel and start at the neighboring roof.
                if ((m.ref=='w1328660445' and start in ((2233,-2618),(2240,-2635)))
                    or (m.ref=='w1319998977' and start in ((2214,-2686),(2238,-2691)))):
                    Builder.wall(m,a,b,c,d,lo,6.4,PLASTER)
                    lo=6.4
                # Textura abuts the first three floors of its taller neighbor.
                # The ribbon of glazing starts above that roof.
                if m.ref=='w1049492516' and (round(a),round(b))==(-2251,1353):
                    Builder.wall(m,a,b,c,d,lo,9.6,PLASTER)
                    lo=9.6
                floors=levels
                if m.ref==west.PACIFIC:
                    floors=3
                    hi=top
                if m.ref==west.PEDRECHI and top<7:
                    floors=2
                edge=Row(m,(a,b,c,d,lo,hi))
                kind,width=wing_profile(m.ref,key,a,b,edge.length,style,bay)
                for p in polygons:
                    if edge.draw(p.buffer(.017),kind,width,floors,top):
                        count+=1
                        break
                else:
                    Builder.wall(m,a,b,c,d,lo,top,PLASTER)
            else:
                if m.ref==east.FRONT:
                    east.glass_return(m,(a,b),(c,d),top)
                    continue
                blank=hi-lo<=4 or m.ref in west.WALLS or m.ref in mid.WALLS or m.ref in east.WALLS or m.ref==bank.SITE
                Builder.wall(m,a,b,c,d,lo,top,PLASTER if blank else AUTO)
        m.groups.append([key,h,basis,minimum,levels,len(m.faces)])
    if not count:
        raise ValueError((m.ref,'No exposed frontage'))
    return method,max(s[1] for s in groups)
