"""Versioned interchange axes on the coast below Atlapa, December 2026.
Plan © OpenStreetMap contributors, ODbL 1.0. Original code CC0-1.0.
"""
import argparse
import hashlib
import json
from pathlib import Path

from calidonia_block import ROOT, PIN, PBF, check_pause, require
from cinta_inventory import inventory

BOUNDS=[1900,-2390,2780,-1660]
CARRIAGEWAYS=["w172112251","w77176058"]
ARCS=CARRIAGEWAYS+["w1124512414","w890560337"]
LEADS=["w29407642","w254084157","w1257548194","w172112252","w29407633",
       "w1124512405","w29407831","w29407826"]
BELOW=["w890560340","w890560341","w254084166","w1314910182"]
GRADE_LINKS=BELOW[2:]
GRASS=["w1290496798","w1328509085","w1585020216","w1585020217",
       "w1585020220","w1585020221","w1585020229"]
OTHER=["w254084122","w72925454","w179827899","w1585020222","w1585020226"]


def select(rows):
    keys=sorted(ARCS+LEADS+BELOW+OTHER+GRASS)
    ways={k:rows[k] for k in keys}
    require(all(ways[k]["tags"].get("landuse")=="grass" for k in GRASS),"Check verges")
    require(all(ways[k]["tags"].get("bridge")=="yes" for k in ARCS),"Check span extents")
    require(all(ways[k]["tags"].get("highway")=="motorway_link" for k in ARCS+LEADS),
            "Check road classification")
    for a,b in [("w29407642","w172112251"),("w172112251","w1257548194"),
                ("w254084157","w77176058"),("w77176058","w172112252"),
                ("w172112252","w890560337"),("w890560337","w29407633"),
                ("w1124512405","w1124512414"),("w1124512414","w29407831")]:
        require(ways[a]["points"][-1]==ways[b]["points"][0],f"Disjoint {a} {b}")
    folded=ways["w29407826"]["points"]
    require(folded[0]in ways["w1124512405"]["points"] and
            folded[-1]in ways["w254084166"]["points"],"Missing branch junction")
    owners={}
    for tile in ("0_-1","0_-2","1_-1","1_-2"):
        for ref,width,bridge,points in json.loads((ROOT/f"public/city/{tile}.json").read_text())["roads"]:
            key="w"+str(ref)
            if key in ARCS+LEADS+GRADE_LINKS:
                # Context tiles simplify bends. Require identical endpoints
                # and an ordered subset of source points along the same way.
                original=ways[key]["points"]
                trace=iter(original)
                require(key not in owners and original[0]==points[0] and original[-1]==points[-1]
                        and all(p in trace for p in points),f"Check tile for {key}")
                require(bridge==(key in ARCS)and width==(11 if key=="w254084166" else 6),f"Changed base road {key}")
                owners[key]=tile
    require(len(owners)==len(ARCS+LEADS+GRADE_LINKS),"Missing base link")
    central=dict(title="Atlapa · Enlace del Corredor Sur",feature=CARRIAGEWAYS[0],
                 base=[2320,-2035],terrainBounds=BOUNDS,refs=keys,spans=ARCS,leads=LEADS,
                 retained=BELOW[:2],groundLinks=GRADE_LINKS,grass=GRASS,tiles=owners,suppress=sorted(int(k[1:])for k in owners))
    return dict(pin=PIN,regions=dict(atlapa=central),features=ways,
                estimates="Pinned road axes. Joined deck, grades, supports, planting and fittings are estimates.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pbf",type=Path,default=PBF)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    check_pause()
    with args.pbf.open("rb")as stream:
        require(hashlib.file_digest(stream,"sha256").hexdigest()==PIN,"Unexpected Panama snapshot")
    plan=select(inventory(args.pbf,BOUNDS,(-2800,-8000,6600,2200)))
    root=ROOT/("models/skyline" if args.write else ".cache")
    path=root/"atlapa.plan.json"
    require(not path.is_symlink(),"Unexpected output")
    check_pause()
    path.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n")
    print(len(plan["features"]),"features",len(plan["regions"]["atlapa"]["suppress"]),"links")


if __name__=="__main__":
    main()
