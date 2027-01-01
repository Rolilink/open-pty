# SPDX-License-Identifier: GPL-3.0-or-later
"""Cocolí, Z3 #1583. Common project coordinates and illustrative surface.

Plan © OpenStreetMap contributors, ODbL 1.0. Positions are project metres.
Surveyed and operational elevations are unknown. Keep the shared seam fixed
when changing gates, apron, equipment shelters or retention basins.
"""
from math import hypot

X,Z = -7518., -1203.
L = hypot(.619,.785)
C,S = .619/L,.785/L
JOIN = 34.
KNOTS = ((-805.,28.50),(-124.,28.50),(-32.,20.30),(349.,20.30),
         (394.,16.20),(422.,16.20),(462.,12.10),(800.,12.10))


def world(u,v):
    """u runs southeast, v southwest. Return city east and south."""
    return X+C*u-S*v, Z+S*u+C*v


def civil(x,z):
    """City east and south to u, v in metres from the chamber origin."""
    return C*(x-X)+S*(z-Z), -S*(x-X)+C*(z-Z)


def deck(u):
    """Estimated apron. Keep level at all eight working gate positions."""
    for (a,h),(b,k) in zip(KNOTS,KNOTS[1:]):
        if u<=b:
            return h+(k-h)*max(0.,u-a)/(b-a)
    return KNOTS[-1][1]


# Hardstand extent is an estimate. Outside the level sides return to the
# display terrain, which smooths lock walls. Values in metres along u, v.
HARD = -860., 834., -375., 109.
TOE = -937., 910., -436., 215.


def plaza(u,v,terrain):
    """Absolute estimated apron and verge. Terrain is display ground at u,v."""
    a,b,c,d=HARD
    e,f,g,h=TOE
    t=max(0.,min(1.,(u-e)/(a-e),(f-u)/(f-b),(v-g)/(c-g),(h-v)/(h-d)))
    return terrain+t*max(0.,deck(u)-terrain)
