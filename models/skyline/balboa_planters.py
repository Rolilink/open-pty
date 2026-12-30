"""Small original models for the photographed planting at Balboa entrances."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, pi, sin


def planter(part, e, s, depth, z, height=1.92, radius=.72, phase=0):
    """A tapered pot, a thin stem, and separate curved leaves. Metres."""
    r = min(.38, radius*.45)
    h = min(.67, height*.27)

    def p(j, scale):
        a = j*pi/5
        return e.xy(s+scale*r*cos(a), depth-scale*r*sin(a))

    for j in range(10):
        part.face('Cornisa', (*p(j, .62), z), (*p(j+1, .62), z),
                  (*p(j+1, 1), z+h), (*p(j, 1), z+h))
        part.face('Base', (*p(j, 1), z+h), (*p(j+1, 1), z+h), (*e.xy(s, depth), z+h))
    stem = z+height*.76
    e.bar(part, 'Base', s-.06, s+.06, depth+.05, depth-.06, z+h, stem+.044)
    for j in range(14):
        a = phase+j*2.4
        length = radius*(.72+.28*(j%4)/3)

        def point(t, side, y):
            return (*e.xy(s+t*length*cos(a)+side*sin(a),
                          depth-t*length*sin(a)+side*cos(a)), y)
        start = point(0, 0, stem)
        tip = point(1, 0, stem+height*(.18*sin(a*2.1)-.09))
        high = stem+height*(.25+.064*cos(j+phase))
        center = point(.42, 0, high)
        for sign in (-1, 1):
            outer = point(.48, sign*radius*.155, high-height*.08)
            color = 'Palma' if (j+sign)%3 else 'Hoja'
            part.face(color, *(start, center, outer)[::sign])
            part.face(color, *(outer, center, tip)[::sign])
