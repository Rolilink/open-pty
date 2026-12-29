"""Find nearby Mapillary capture links in official coverage tiles. No photos saved."""
import argparse
import datetime as dt
import json
import math
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

from mapbox_vector_tile.Mapbox import vector_tile_pb2
from mapillary_angles import candidates, captured_date, compass_heading
from mapillary_auth import mapillary_token

ROOT = Path(__file__).resolve().parents[1]
ZOOM = 14  # Mapillary only includes the individual image point layer at z14.
N = 1 << ZOOM
EARTH_M = 6371008.8
CONTROL = ("control", "Casco Antiguo", 8.9515810816749, -79.534695036946)
KNOWN_IMAGE = "516375032734243"
LIMIT_BYTES = 24 * 1024 * 1024


def tile_xy(lon, lat):
    x = N * (lon + 180) / 360
    y = N * (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2
    return x, y


def point(x, y):
    return x * 360 / N - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / N))))


def distance(lon, lat, x, y):
    a = math.sin(math.radians(lat - y) / 2) ** 2
    b = math.cos(math.radians(lat)) * math.cos(math.radians(y))
    return 2 * EARTH_M * math.asin(min(1, math.sqrt(a + b * math.sin(math.radians(lon - x) / 2) ** 2)))


def bounds(lon, lat, radius):
    # Allow ~1 m for quantized tile positions at the edge of the circle.
    dy = math.degrees((radius + 1) / EARTH_M)
    dx = dy / math.cos(math.radians(abs(lat) + dy))
    return lon - dx, lat - dy, lon + dx, lat + dy


def tiles(box):
    west, south, east, north = box
    if not (-84 < west < east < -76 and 6 < south < north < 11):
        raise ValueError("Expected a small box in Panama, west south east north")
    x0, y0 = tile_xy(west, north)
    x1, y1 = tile_xy(east, south)
    if (int(x1) - int(x0) + 1) * (int(y1) - int(y0) + 1) > 16:
        raise ValueError("Choose a smaller area (at most 16 tiles per sample)")
    return [(x, y) for x in range(int(x0), int(x1) + 1) for y in range(int(y0), int(y1) + 1)]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(x, y, token):
    # The documented vector tile endpoint uses client-token query auth.
    # Keep the request in memory. Never log request URLs or pass a user token.
    url = f"https://tiles.mapillary.com/maps/vtp/mly1_public/2/{ZOOM}/{x}/{y}"
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode({"access_token": token}),
                                 headers={"User-Agent": "OpenPTY/1.0", "Accept-Encoding": "identity"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
    try:
        with opener.open(req, timeout=20) as response:
            if response.status != 200:
                raise ValueError(f"HTTP {response.status}")
            data = response.read(LIMIT_BYTES + 1)
    except urllib.error.HTTPError as exc:
        raise ValueError(f"HTTP {exc.code}") from None
    except (OSError, ValueError):
        raise ValueError("Transport failed") from None
    if not data or len(data) > LIMIT_BYTES:
        raise ValueError("Empty or oversized tile")
    return data


def points(raw, x, y):
    # Decode only the image point layer. Do not inflate every property into
    # GeoJSON for the sequence polylines and tens of thousands of other points.
    tile = vector_tile_pb2.tile.FromString(raw)
    layer = next((l for l in tile.layers if l.name == "image"), None)
    if layer is None or not layer.extent:
        raise ValueError("Missing image layer")
    keys = list(layer.keys)
    values = [v.ListFields()[0][1] for v in layer.values]
    for feature in layer.features:
        # MVT MoveTo(1) with zigzag deltas. Y increases to the south.
        g = feature.geometry
        if feature.type != 1 or len(g) != 3 or g[0] != 9:
            raise ValueError("Unexpected point geometry")
        px, py = ((v >> 1) ^ -(v & 1) for v in g[1:3])
        lon, lat = point(x + px / layer.extent, y + py / layer.extent)
        tags = iter(feature.tags)
        props = {keys[k]: values[v] for k, v in zip(tags, tags, strict=True)}
        yield lon, lat, props


def summarize(rows, limit):
    chosen, seen = [], set()
    for image_id, (meters, props, *_) in sorted(rows.items(), key=lambda item: item[1][0]):
        seq = props.get("sequence_id")
        if seq in seen:
            continue
        seen.add(seq)
        if len(chosen) < limit:
            chosen.append({
                "id": image_id,
                "url": f"https://www.mapillary.com/app/?pKey={image_id}",
                "distance_m": round(meters, 1),
                "subject_verified": False,
                "captured": captured_date(props.get("captured_at")),
                "heading_deg": compass_heading(props.get("compass_angle")),
                "panorama": props.get("is_pano"),
            })
    return {"image_ids": len(rows), "sequences": len(seen), "examples": chosen}


def sample(anchors, radius, limit, get_tile, bbox=None, *, facing=False, image_id_filter=None):
    if facing and bbox is not None:
        raise ValueError("Directional screening requires a point target")
    groups = defaultdict(list)
    results = {}
    for key, name, lat, lon in anchors:
        if key in results:
            raise ValueError("Duplicate package id")
        box = bbox or bounds(lon, lat, radius)
        for tile in tiles(box):
            groups[tile].append((key, lon, lat, box))
        results[key] = {"name": name, "center_lonlat": [lon, lat], "errors": [], "hits": {}}
    for (x, y), targets in groups.items():
        marker = ROOT / ".cache/PAUSE"
        if marker.exists() or marker.is_symlink():
            raise SystemExit("Paused by project owner")
        try:
            for lon, lat, props in points(get_tile(x, y), x, y):
                for key, x0, y0, (w, s, e, n) in targets:
                    if w <= lon <= e and s <= lat <= n:
                        d = distance(lon, lat, x0, y0)
                        if bbox is None and d > radius:
                            continue
                        # The MVT feature ID is a local index, not the Mapillary image ID.
                        image_id = str(props["id"])
                        if not re.fullmatch(r"[0-9]+", image_id) or not props.get("sequence_id"):
                            raise ValueError("Missing image metadata")
                        hits = results[key]["hits"]
                        if image_id not in hits or d < hits[image_id][0]:
                            hits[image_id] = (d, props, lon, lat)
        except Exception as exc:
            # A request exception can contain the full URL. Only emit a safe class.
            why = type(exc).__name__
            if re.fullmatch(r"HTTP [0-9]{3}|Missing image layer|Empty or oversized tile|Transport failed", str(exc)):
                why = str(exc)
            for key, *_ in targets:
                results[key]["errors"].append(f"{ZOOM}/{x}/{y} {why}")
            if why in ("HTTP 401", "HTTP 403", "HTTP 429"):
                raise SystemExit(f"Mapillary {why}. Stopping. Coverage unknown.") from None
    for key, result in results.items():
        hits = result.pop("hits")
        result.update(summarize(hits, limit))
        if image_id_filter is not None:
            # Match against every hit before distance, direction or sequence sampling.
            match = hits.get(image_id_filter)
            result["match"] = (summarize({image_id_filter: match}, 1)["examples"][0]
                               if match else None)
        if facing:
            result.update(candidates(hits, result["center_lonlat"], limit))
        # Proximity alone cannot verify which subject is visible in an image.
        result["subject_verified"] = False
        result["status"] = "incomplete" if result["errors"] else "observed" if hits else "inconclusive"
        if key == "control":
            result["known_image_found"] = KNOWN_IMAGE in hits
    return results


def site_anchors(ids):
    """Resolve registered model origins. A model origin may differ from its entrance."""
    if not 1 <= len(ids) <= 12:
        raise ValueError("Choose between one and twelve site IDs")
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate site ID")
    try:
        sites = json.loads((ROOT / "models/native.json").read_text())
        index = {s["id"]: (s["id"], s["name"], s["lat"], s["lon"]) for s in sites}
        if len(index) != len(sites) or not all(
            isinstance(key, str) and isinstance(name, str)
            and type(lat) in (int, float) and 6 < lat < 11
            and type(lon) in (int, float) and -84 < lon < -76
            for key, name, lat, lon in index.values()
        ):
            raise ValueError
    except (OSError, KeyError, TypeError, ValueError):
        raise ValueError("Missing or invalid models/native.json") from None
    if any(key not in index for key in ids):
        raise ValueError("Unknown site ID. Check models/native.json")
    return [index[key] for key in ids]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true", help="Check the known Casco image")
    mode.add_argument("--near", type=float, nargs=2, metavar=("LAT", "LON"))
    mode.add_argument("--sites", nargs="+", metavar="ID",
                      help="Screen possible camera directions for 1 to 12 registered sites")
    mode.add_argument("--bbox", type=float, nargs=4, metavar=("W", "S", "E", "N"))
    mode.add_argument("--packages", action="store_true", help="Sample all 24 package centers")
    mode.add_argument("--package", metavar="ID", help="One anchor from packages.json")
    parser.add_argument("--facing", action="store_true",
                        help="Also check directions to a --near point (automatic for --sites)")
    parser.add_argument("--radius", type=int, default=50, help="Meters around each point (1 to 500)")
    parser.add_argument("--examples", type=int, default=3, help="One nearby example per sequence (0 to 12)")
    args = parser.parse_args()
    if not 1 <= args.radius <= 500 or not 0 <= args.examples <= 12:
        parser.error("Check radius and example limits")
    if (args.facing or args.sites) and args.radius < 12:
        parser.error("Directional screening needs a radius of at least 12 m")
    if args.facing and not (args.near or args.sites):
        parser.error("Use --facing with --near LAT LON or --sites ID ...")
    if args.sites:
        try:
            anchors = site_anchors(args.sites)
        except ValueError as exc:
            parser.error(str(exc))
    elif args.control:
        anchors = [CONTROL]
    elif args.near:
        anchors = [("near", "Point", *args.near)]
    elif args.bbox:
        w, s, e, n = args.bbox
        anchors = [("bbox", "Box", (s + n) / 2, (w + e) / 2)]
    else:
        package_file = ROOT / "packages.json"
        if not package_file.is_file():
            parser.error("This revision has no packages.json. Use --near or --bbox.")
        anchors = json.loads(package_file.read_text())
        if args.package is not None:
            anchors = [a for a in anchors if a[0] == args.package]
            if not anchors:
                parser.error("Unknown package ID")
    token = mapillary_token()
    if not token or not re.fullmatch(r"MLY\|[0-9]+\|[A-Za-z0-9_-]+", token):
        parser.error("A Mapillary client token is required. See MAPILLARY.md")
    try:
        results = sample(anchors, args.radius, args.examples, lambda x, y: fetch(x, y, token),
                         args.bbox, facing=args.facing or bool(args.sites))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({"source": "© Mapillary · mly1_public/2",
                      "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                      "bbox": args.bbox, "radius_m": None if args.bbox else args.radius,
                      "results": results}, ensure_ascii=False, indent=2))
    if any(r["errors"] or not r.get("known_image_found", True) for r in results.values()):
        sys.exit(2)


if __name__ == "__main__":
    main()
