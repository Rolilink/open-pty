"""Print a blind geometry exercise or test a numeric reply in a temporary Blender build."""
# SPDX-License-Identifier: CC0-1.0
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from map_harness import ROOT, guard


PROMPT = (
    "Restore nine missing parameters for Edificio Central's Blender rooftop, metres. Reply "
    "with ONLY a single JSON array of nine numbers in this order [first_s, step_s, fan1_d, "
    "fan2_d, slat_z0, slat_pitch, blade_count, tower_pitch, tower_z0]. Five equally spaced "
    "condensers are 1.6 wide each. The row spans outer faces s=13.56 to 22.92. Two fans on "
    "each unit sit 0.64 inside its front and rear edges at d=18.70 and 21.10, ordered front "
    "first. Eight equally spaced grille slats are 0.036 tall and span z=0.410 to 1.202 from "
    "first bottom to last top. Fan blades are 60 degrees apart on a full circle. Nine equally "
    "spaced tower louvers are 0.063 tall and span z=0.610 to 1.985 from first bottom to last "
    "top. z0 is the lower edge. Round to 3 decimals."
)
NAMES = "first_s step_s fan1_d fan2_d slat_z0 slat_pitch blade_count tower_pitch tower_z0".split()
# Independent dimensions from the job, in metres. Both ends include the solid material.
EXPECTED = [
    13.56 + 1.6 / 2, (22.92 - 13.56 - 1.6) / 4, 18.70 + .64, 21.10 - .64,
    .410, (1.202 - .410 - .036) / 7, 360 // 60, (1.985 - .610 - .063) / 8, .610,
]


def reply():
    raw = sys.stdin.buffer.read(1025)
    if len(raw) > 1024:
        raise SystemExit("Expected a short JSON array")
    try:
        values = json.loads(raw)
    except (ValueError, RecursionError):
        raise SystemExit("Expected JSON numbers only") from None
    if (not isinstance(values, list) or len(values) != len(NAMES)
            or any(type(v) not in (float, int) or not 0 < v < 100 for v in values)):
        raise SystemExit("Expected nine finite positive numbers below 100")
    bad = [k for k, v, ref in zip(NAMES, values, EXPECTED, strict=True)
           if v != round(ref, 3)]
    if bad:
        raise SystemExit(f"{len(values) - len(bad)}/9 correct. Check only " + ", ".join(bad))
    return values


def candidate(source, values):
    # Only re-serialized, checked numbers enter the existing generator.
    # Refuse a changed template instead of accidentally testing the unmodified roof.
    first, step, front, back, z, pitch, blades, spacing, bottom = values
    before, marker, tail = source.partition("def roof():")
    body, end, after = tail.partition("def audit(")
    edits = [
        ("14.36+i*1.94", f"{first}+i*{step}"),
        ("(19.34,20.46)", f"({front},{back})"),
        ("ROOF+.41+.108*j", f"ROOF+{z}+{pitch}*j"),
        ("range(6)", f"range({int(blades)})"),
        ("a = j*pi/3", f"a = j*pi/{int(blades)//2}"),
        ("ROOF+.61+j*.164", f"ROOF+{bottom}+j*{spacing}"),
    ]
    if not marker or not end or any(body.count(old) != 1 for old, _ in edits):
        raise SystemExit("Generator changed. Review the exercise before scoring.")
    for old, new in edits:
        body = body.replace(old, new)
    return before + marker + body + end + after


def rebuild(values):
    src = ROOT / "models/skyline"
    name = "models/skyline/central34"
    held = json.loads((ROOT / "models/held.json").read_text())
    if any(path.startswith(name + ".") for path in held):
        raise SystemExit("Trial scene is on evidence hold")
    registry = json.loads((ROOT / "models/native.json").read_text())
    sites = [r for r in registry if r["id"] == "central34"]
    if (len(sites) != 1 or sites[0]["native"] != name + ".blend"
            or sites[0]["export"] != name + ".glb" or sites[0]["generator"] != name + ".py"):
        raise SystemExit("Review the trial scene registration")
    code = candidate((src / "central34.py").read_text(), values)
    env = os.environ.copy()
    env.pop("MAPILLARY_ACCESS_TOKEN", None)
    env.pop("PYTHONOPTIMIZE", None)
    env.setdefault("OPEN_PTY_PAUSE", str(ROOT / ".cache/PAUSE"))
    with tempfile.TemporaryDirectory(prefix="pty-roof-") as folder:
        tmp = Path(folder)
        dest = tmp / "models/skyline"
        dest.mkdir(parents=True)
        (tmp / "models/native.json").write_text(json.dumps(sites))
        for file in ("central34.plan.json", "point.py"):
            shutil.copyfile(src / file, dest / file)
        (dest / "central34.py").write_text(code)
        for cmd in ([dest / "central34.py"], [ROOT / "scripts/check_blender.py", "central34"]):
            guard()
            try:
                result = subprocess.run([sys.executable, "-B", *cmd], cwd=tmp, env=env,
                                        capture_output=True, timeout=120)
            except subprocess.TimeoutExpired:
                raise SystemExit("Trial timed out") from None
            if result.returncode:
                raise SystemExit(f"{cmd[0].name} failed. Use the project's Blender environment.")
        guard()
        if (dest / "central34.glb").read_bytes() != (src / "central34.glb").read_bytes():
            raise SystemExit("Export differs. Review geometry and Blender version.")
        print("Blender audit passed. GLB matches the registered asset byte for byte.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="Score a JSON reply from stdin")
    action.add_argument("--rebuild", action="store_true", help="Score and verify in Blender")
    args = parser.parse_args()
    guard()
    if not (args.check or args.rebuild):
        print(PROMPT)
        return
    values = reply()
    print("9/9 dimensions correct")
    if args.rebuild:
        rebuild(values)


if __name__ == "__main__":
    main()
