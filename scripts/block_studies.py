"""Bake evidence-linked landmark studies on the same per-part basis as the city."""
# SPDX-License-Identifier: CC0-1.0
from shapely import MultiLineString, set_precision
from shapely.ops import orient

from centro_blender import OLD, make_poly, number, pieces



def interior_edges(b):
    """Drop only opposite walls shared by the slabs of two mapped sections."""
    seen = {}
    remove = set()
    low = 0
    for key,_,_,_,_,high in b.groups:
        for i in range(low,high):
            shape = tuple(b.faces[i])
            if shape[::-1] in seen:
                owner,j=seen[shape[::-1]]
                assert key!=owner and b.faces_meta[i]==b.faces_meta[j]
                assert len(set(b.vertices[v][2] for v in shape))==2
                remove.update((i,j))
            else:
                seen[shape] = key,i
        low = high
    if not remove:
        return
    b.faces = [row for i,row in enumerate(b.faces) if i not in remove]
    b.faces_meta = [row for i,row in enumerate(b.faces_meta) if i not in remove]
    for group in b.groups:
        group[5] -= sum(i<group[5] for i in remove)


def build(b, sections, method):
    # Shadow, leaf tones, aluminium, sandstone, light glass, dark spandrel.
    b.palette.extend([0x182d35,0x4e7453,0x90ab6e,0xb2b8bc,0xb59575,0x9cbfbe,0x345462])
    profile = b.observed["profile"]
    region=b.observed["region"]
    # Load only the current neighborhood's models when baking.
    if region=="calidonia":
        from calidonia_studies import build_site, study_sections
    elif region=="bella-vista":
        from bella_studies import build_site, study_sections
    if region in {"calidonia","bella-vista"}:
        sections=study_sections(b,sections)
    for key,h,basis,base,caps,walls in sections:
        tags = b.row["tags"] if key==b.ref else b.row["parts"][key]["tags"]
        levels = OLD["storeys"].get(key) or number(tags.get("building:levels")) or None
        if basis=="visual estimate" and base>0:
            levels=None  # No OSM level count for a photo-based extension.
        start = len(b.faces)
        for ring in caps:
            for cell in pieces(make_poly(ring)):
                p = orient(set_precision(cell,0),sign=1)
                if region in {"calidonia","bella-vista"}:
                    build_site(b,p,h,base,key)
                elif profile=="tower":
                    from east_towers import build_tower
                    build_tower(b,p,h,key)
                elif profile=="mall":
                    from east_shops import build_mall
                    build_mall(b,p,h,base,key)
                elif profile=="landmark":
                    from east_civic import build_public
                    build_public(b,p,h,base,key)
                else:
                    raise ValueError(profile)
        assert len(b.faces)>start, (b.ref,key)
        b.groups.append([key,h,basis,base,levels,len(b.faces)])
    if len(b.groups)>1:
        interior_edges(b)
    # A Blender polygon with more than four sides loses triangles in the
    # lightweight viewer. Catch caps and medallions before file export.
    if any(len(f) not in (3,4) for f in b.faces):
        raise ValueError((b.ref,"triangulate study faces before export"))
    # Enforce all exterior edges, including the chord of a projecting canopy.
    xy = [(b.x+x,b.z-y) for x,y,_ in b.vertices]
    spans = {tuple(sorted((xy[i],xy[j]))) for face in b.faces
             for i,j in zip(face,face[1:]+face[:1]) if xy[i]!=xy[j]}
    lot = make_poly(b.row["outline"]).buffer(.027)
    if not lot.covers(MultiLineString(list(spans))):
        raise ValueError((b.ref,"detail outside mapped outline"))
    return method,max(g[1] for g in b.groups)
