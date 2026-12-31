"""Individually authored revisions for already owned district buildings."""
# SPDX-License-Identifier: CC0-1.0
import json
import runpy

from shapely import MultiLineString
from centro_blender import ROOT, check, make_poly

# Only project generators are executable. Never import a path from photo data.
STUDIES = ("cocomar","cincuentenario","omarskate","atlapahall","paseotorres")


def refinements(group, buildings):
    jobs = {}
    for name in STUDIES:
        check()
        register = "evidence/studies/" + name + ".json"
        index = json.loads((ROOT/register).read_text())
        ids = {k for k,s in index["sites"].items() if s["owner"] == group}
        if not ids:
            continue
        assert ids <= set(buildings), (group, ids-set(buildings))
        assert not ids.intersection(jobs), "Duplicate district owner"
        script = ROOT / "models/studies" / (name+".py")
        author = runpy.run_path(str(script))["build"]
        for ref in ids:
            s = index["sites"][ref]
            assert not buildings[ref].get("model") and not buildings[ref].get("observed")
            assert buildings[ref]["tags"]["version"] == s["version"]
            assert len({p["url"] for p in index["photos"] if ref in p["appliesTo"]}) >= 2
            jobs[ref] = (author, name, register, s)
    return jobs


def refine(ref, source, job):
    from blocks_blender import Block

    build, name, register, note = job
    row = dict(source, observed=note, street=note["view"])
    if "estimate" in note:
        assert not row["levels"] and row["basis"] == "type"
        row.update(height=note["estimate"], basis="visual estimate")

    class Individual(Block):
        def build(self):
            method, top = build(self)
            # Validate the full horizontal span, including edges that could
            # cross a concave lot corner despite both endpoints being inside.
            lot = make_poly(row["outline"]).buffer(.025)
            xy = [(self.x+x,self.z-y) for x,y,_ in self.vertices]
            spans = set()
            for face in self.faces:
                for i,j in zip(face,face[1:]+face[:1]):
                    if xy[i] != xy[j]:
                        spans.add(tuple(sorted((xy[i],xy[j]))))
            if not lot.covers(MultiLineString(list(spans))):
                raise ValueError((ref,"mesh outside registered footprint"))
            return method, top

    result = Individual(note.get("anchor",ref),row)
    result.ref = ref
    return result, dict(id=name, register=register, reason=note["reason"], basis=row["basis"],
                        height=row["height"], detail="detailed")
