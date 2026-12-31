"""Assemble one editable landmark library from the validated streaming meshes."""
# SPDX-License-Identifier: CC0-1.0
import json
from pathlib import Path
import struct

import bpy

from centro_blender import ROOT, check, cm


def osm(ref, version, label):
    kind = {"r":"relation", "w":"way", "n":"node"}[ref[0]]
    return dict(title=label + " · " + ref + " v" + str(version),
                creator="OpenStreetMap contributors",
                url="https://www.openstreetmap.org/"+kind+"/"+ref[1:]+"/history/"+str(version),
                date="2026-12-26", dateBasis="Pinned Panama extract",
                license="ODbL-1.0", licenseUrl="https://opendatacommons.org/licenses/odbl/1-0/",
                attribution="© OpenStreetMap contributors · https://www.openstreetmap.org/copyright",
                modifications="Local projection and centimeter rounding. Footprints, parts and tags inform an estimated 3D study.",
                shareAlike="Retain ODbL 1.0 on the derived database, offer that database and credit the source on produced works.",
                verified=True)


def library(area, label, *, refinements=False):
    check()
    target = ROOT / "models/studies" / area
    register = ("evidence/studies/" if refinements else "evidence/blocks/") + area + ".json"
    index = json.loads((ROOT / register).read_text())
    if refinements:
        owners = {r["owner"] for r in index["sites"].values()}
        catalogs = {g:json.loads((ROOT / "models" / (g+".json")).read_text())["sites"]
                    for g in owners}
        sites = {}
        for key, item in sorted(index["sites"].items()):
            group = item["owner"]
            row = catalogs[group][key]
            assert row["study"]["register"] == register
            sites[key] = dict(row, observed=item, basis=row["study"]["basis"], owner=group)
    else:
        ledger = json.loads((ROOT / "models/blocks" / (area+".json")).read_text())
        sites = {k:dict(row,owner="blocks/"+area) for k,row in sorted(ledger["sites"].items())
                 if row.get("observed",{}).get("profile") in {"tower","mall","landmark"}}
    assert sites
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene = bpy.context.scene
    scene.name = label
    scene.unit_settings.system = 'METRIC'
    scene["attribution"] = "© OpenStreetMap contributors, ODbL 1.0. See adjacent source register."
    scene["terrain"] = "Estimated origin heights only. No terrain surface or textures included."
    scene["scope"] = "Editable copies of the district meshes. Do not instance twice."
    terrain = "Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved."
    notice = "The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30."
    scene["height_notice"] = terrain+" "+notice
    records = []
    snapshots = {}
    for group,tile in sorted({(r["owner"],r["tile"]) for r in sites.values()}):
        check()
        subset = [k for k,r in sites.items() if (r["owner"],r["tile"])==(group,tile)]
        batch = json.loads((ROOT / "public" / group / (tile+".json")).read_text())
        source = ROOT / ".cache" / (group+"-scenes") / (tile+".blend")
        with bpy.data.libraries.load(str(source), link=False) as (available, local):
            assert set(subset) <= set(available.objects)
            local.objects = subset.copy()
        for obj in local.objects:
            key = obj.get("local_id",obj["osm"])
            row = sites[key]
            piece = batch[key]
            caption = row["name"] or "Study "+key
            obj.name = caption+" · "+key
            obj["evidence"] = register+"#"+key
            obj["dimensions"] = row["observed"]["reason"]
            obj["height_basis"] = row["basis"]
            if "visualPeak" in row["observed"]:
                obj["height_basis"] = "visual estimate above tagged levels"
                obj["visual_peak_m"] = row["observed"]["visualPeak"]
            obj["type"] = row["observed"]["profile"]
            assert not obj.library and obj.type=="MESH" and obj.data.polygons
            scene.collection.objects.link(obj)
            anchor = row["observed"].get("anchor",key)
            assert obj["osm"] == anchor
            if not any(source["url"].endswith("/"+anchor[1:]+"/history/"+str(row["version"])) for source in records):
                role = {"w":"Road alignment","n":"Position only"}.get(anchor[0]) if "anchor" in row["observed"] else None
                if key == anchor and anchor[0]=="w":
                    role = "Construction boundary" if role else None
                records.append(osm(anchor,row["version"],role or caption))
            for part,version in row["parts"].items():
                records.append(osm(part,version,caption+" part"))
            snapshots[key] = piece
    for photo in index["photos"]:
        targets = sorted(set(photo["appliesTo"]) & set(sites))
        if not targets:
            continue
        records.append(dict(photo,appliesTo=targets,
                            modifications="Factual observations only. No pixels copied, adapted or distributed.",
                            shareAlike="Credit the author. Any image adaptation needs the source's share-alike licence when applicable."))
    assert len(scene.objects)==len(sites)
    check()
    bpy.ops.wm.save_as_mainfile(filepath=str(target)+".blend",compress=True,check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(target)+".blend",load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    assert {o.get("local_id",o["osm"]) for o in scene.objects} == set(sites)
    for obj in scene.objects:
        ref = obj.get("local_id",obj["osm"])
        sample = snapshots[ref]
        assert [[cm(v.co.x),-cm(v.co.y),cm(v.co.z)] for v in obj.data.vertices] == sample["vertices"]
        assert [[f.material_index,*f.vertices] for f in obj.data.polygons] == sample["faces"]
        assert abs(obj.location.z-sample["ground"]) < .002
    check()
    glb = target.with_suffix(".glb")
    result = bpy.ops.export_scene.gltf(
        filepath=str(glb), export_format="GLB", export_yup=True, export_extras=True,
        export_animations=False, export_cameras=False, export_lights=False,
        export_texcoords=False, export_normals=True, export_materials="EXPORT",
        export_copyright="© OpenStreetMap contributors / ODbL 1.0. "+terrain+" "+notice)
    assert 'FINISHED' in result
    data = glb.read_bytes()
    magic,version,size,chunk,kind = struct.unpack_from("<4sIII4s", data)
    assert magic==b"glTF" and version==2 and size==len(data) and kind==b"JSON"
    info = json.loads(data[20:20+chunk])
    assert all("uri" not in buf for buf in info["buffers"]) and not info.get("images")
    assert len(info["meshes"])==len(sites)
    assert {n["extras"].get("local_id",n["extras"]["osm"]) for n in info["nodes"] if "mesh" in n} == set(sites)
    target.with_suffix(".sources.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n")
    print("Checked",len(sites),"landmarks,",len(records),"sources,",size,"GLB bytes")
