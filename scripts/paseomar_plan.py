"""Versioned Paseo del Mar crossing at Río Matías Hernández, December 2026.
Plan © OpenStreetMap contributors, ODbL 1.0. Original code CC0-1.0.
"""
import argparse
import hashlib
import json
from pathlib import Path

from calidonia_block import ROOT, PIN, PBF, check_pause, require
from cinta_inventory import inventory

BOUNDS=[4800,-4700,6160,-4000]
SPAN=["w81107465","w81107482"]
WALKS=["w1283365348","w1283365350","w1283365349"]
APPROACH=["w81107459","w619200974","w1446433977","w1446433980"]
LINK=["w1283365347","w1283365351","w1283365340","w1031873899",
      "w1429942338","w1429942339","w1429942345","w1429942346","w1429942340"]
GARDEN=["w1283365339","w1283365343"]
PALMS=["n1190779560"+str(i) for i in range(1,7)]
OTHER=["w225936319","w225937131","w1580209891","w1580209890","w551721345",
       "w1283365345","w1283365346","w1283365341","w1283365344","w1283365352",
       "w180473897","w619200980","w1029455441","w833928668"]


def select(rows):
    roads=SPAN+WALKS+APPROACH+LINK
    keys=sorted(roads+GARDEN+PALMS+OTHER)
    ways={k:rows[k] for k in keys}
    require(all(ways[k]["tags"].get("natural")=="tree" for k in PALMS),"Check street trees")
    require(all(ways[k]["tags"].get("bridge")=="yes" for k in SPAN+WALKS),"Check span extents")
    require(all(ways[k]["tags"].get("highway")=="tertiary" for k in SPAN+APPROACH),
            "Check road classification")
    pairs=[(APPROACH[3],SPAN[0]),(SPAN[0],APPROACH[0]),(APPROACH[1],SPAN[1]),
           (SPAN[1],APPROACH[2]),(LINK[0],WALKS[0]),(WALKS[0],LINK[3]),
           (WALKS[1],LINK[1]),(LINK[2],WALKS[2]),(LINK[8],LINK[6])]
    for a,b in pairs:
        require(ways[a]["points"][-1]==ways[b]["points"][0],f"Disjoint {a} {b}")
    require(ways[WALKS[1]]["points"][0]==ways[WALKS[2]]["points"][0] and
            ways[LINK[6]]["points"][-1]==ways[WALKS[2]]["points"][-1],"South walk")
    owners={}
    tile="2_-3"
    for ref,width,bridge,points in json.loads((ROOT/f"public/city/{tile}.json").read_text())["roads"]:
        k="w"+str(ref)
        if k in roads:
            original=ways[k]["points"]
            trace=iter(original)
            require(k not in owners and original[0]==points[0] and original[-1]==points[-1]
                    and all(p in trace for p in points),f"Check tile for {k}")
            require(bridge==(k in SPAN+WALKS) and width==(9 if k in SPAN+APPROACH else 2),k)
            owners[k]=tile
    require(len(owners)==len(roads),"Missing base link")
    central=dict(title="Paseo del Mar · Río Matías Hernández",feature=SPAN[0],
                 base=[5580,-4390],terrainBounds=BOUNDS,refs=keys,spans=SPAN,
                 walks=WALKS,leads=APPROACH,links=LINK,gardens=GARDEN,trees=PALMS,
                 tiles=owners,suppress=sorted(int(k[1:])for k in owners))
    return dict(pin=PIN,regions=dict(paseomar=central),features=ways,
                estimates="Mapped axes and trees. Grade, rail spacing, bridge structure, palms and finishes are estimates.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pbf",type=Path,default=PBF)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    check_pause()
    with args.pbf.open("rb")as stream:
        require(hashlib.file_digest(stream,"sha256").hexdigest()==PIN,"Unexpected Panama snapshot")
    plan=select(inventory(args.pbf,BOUNDS,(-2800,-8000,8700,2200)))
    root=ROOT/("models/skyline" if args.write else ".cache")
    path=root/"paseomar.plan.json"
    require(not path.is_symlink(),"Unexpected output")
    check_pause()
    path.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n")
    print(len(plan["features"]),"features",len(plan["regions"]["paseomar"]["suppress"]),"links")


if __name__=="__main__":
    main()
