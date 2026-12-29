"""Bounded discovery in the Open PTY OSM snapshot and Wikimedia Commons."""
# SPDX-License-Identifier: CC0-1.0
import hashlib
import http.client
import json
import math
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

from shapely import LineString, Point, Polygon

from mapillary_refs import NoRedirect, distance

# Only advance this pin together with SOURCES.md and an explicit source review.
OSM_SHA = "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
COMMONS = "https://commons.wikimedia.org/w/api.php"
MAX_BYTES = 1024 * 1024
LICENSE = re.compile(r"CC0(?: 1\.0)?|Public domain|CC BY(?:-SA)? (?:2\.0|2\.5|3\.0|4\.0)", re.I)


def nearby_osm(city, manifest, lat, lon, radius):
    """Search across tile boundaries. Never treat estimated mesh heights as tags."""
    x = (lon - manifest["origin"][0]) * manifest["scale"][0]
    z = (manifest["origin"][1] - lat) * manifest["scale"][1]
    p = Point(x, z)
    size = manifest["size"]
    found = {"buildings": {}, "roads": {}}
    for i in range(math.floor((x-radius)/size), math.floor((x+radius)/size)+1):
        for j in range(math.floor((z-radius)/size), math.floor((z+radius)/size)+1):
            tile = city / f"{i}_{j}.json"
            if not tile.is_file():
                continue
            data = json.loads(tile.read_text())
            for group, hits in found.items():
                for key, _, _, coords in data.get(group, []):
                    if group == "buildings":
                        shape = Polygon(coords[0], coords[1:])
                    else:
                        shape = LineString(coords)
                        key = f"w{key}"
                    d = p.distance(shape)
                    if d <= radius and re.fullmatch(r"[wr][0-9]+", key):
                        hits[key] = min(hits.get(key, math.inf), d)
    return {group: sorted(hits, key=hits.get)[:3] for group, hits in found.items()}


def osm_records(root, packet, anchors, radius):
    city = root / "public/city"
    manifest = json.loads((city / "manifest.json").read_text())
    if manifest.get("sha256") != OSM_SHA:
        raise ValueError("Unreviewed OSM snapshot")
    if packet:
        audit = json.loads((root / packet["audit"]).read_text())
        if audit["source"]["sha256"] != OSM_SHA:
            raise ValueError("Block and pinned OSM versions differ")
        return {t["id"]: {"footprints": t["osm"]} for t in packet["targets"]}
    return {k: nearby_osm(city, manifest, lat, lon, radius) for k, _, lat, lon in anchors}


def registered_commons(root, site):
    """Keep pinned revisions for photographs that lack geographic tags."""
    if site == "near" or not re.fullmatch(r"[a-z0-9_-]+", site):
        return []
    path = root / f"models/skyline/{site}.sources.json"
    if not path.is_file():
        return []
    revisions = []
    for s in json.loads(path.read_text()):
        url = urllib.parse.urlsplit(s.get("url", ""))
        if ((url.scheme, url.netloc, url.path) != ("https", "commons.wikimedia.org", "/w/index.php")
                or s.get("verified") is not True):
            continue
        query = urllib.parse.parse_qs(url.query)
        rev = query.get("oldid", [""])[0]
        if query.get("title", [""])[0].startswith("File:") and re.fullmatch(r"[1-9][0-9]{0,15}", rev):
            revisions.append(int(rev))
    return sorted(set(revisions))[:3]


def commons_query(anchors, radius):
    lat = sum(a[2] for a in anchors) / len(anchors)
    lon = sum(a[3] for a in anchors) / len(anchors)
    reach = math.ceil(max(distance(lon, lat, x, y) for _, _, y, x in anchors) + radius + 1)
    if reach > 10000:
        raise ValueError("Choose a smaller block")
    return urllib.parse.urlencode({
        "action": "query", "format": "json", "formatversion": 2,
        "generator": "geosearch", "ggsnamespace": 6, "ggscoord": f"{lat:.7f}|{lon:.7f}",
        "ggsradius": reach, "ggslimit": 40, "prop": "coordinates|imageinfo", "colimit": 50,
        "iiprop": "mime|extmetadata", "iiextmetadatafilter": "LicenseShortName",
    })


def fetch_commons(query):
    req = urllib.request.Request(COMMONS + "?" + query, headers={
        "User-Agent": "OpenPTY/1.0 (https://github.com/Rolilink/open-pty; source discovery)"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=12) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Response too large")
    body = json.loads(raw)
    if "error" in body or "warnings" in body or not ("query" in body or body.get("batchcomplete")):
        raise ValueError("Commons query unavailable")
    return body.get("query", {}).get("pages", [])


def screen_commons(anchors, radius, pages):
    """Only numeric page IDs, distances and recognised licence hints leave this filter."""
    hits = {a[0]: [] for a in anchors}
    for page in pages:
        try:
            pid = page["pageid"]
            coord = next(c for c in page["coordinates"] if c.get("primary"))
            info = page["imageinfo"][0]
            hint = info["extmetadata"]["LicenseShortName"]["value"]
            if (page["ns"] != 6 or type(pid) is not int or pid <= 0
                    or coord.get("globe") != "earth" or not LICENSE.fullmatch(hint)
                    or info["mime"] not in ("image/jpeg", "image/png", "image/webp", "image/tiff")):
                continue
            for key, _, lat, lon in anchors:
                d = distance(lon, lat, coord["lon"], coord["lat"])
                if d <= radius:
                    hits[key].append({"pageid": pid, "m": round(d, 1), "license_hint": hint})
        except (KeyError, IndexError, TypeError, ValueError, StopIteration, AttributeError):
            continue
    return {key: sorted(rows, key=lambda x: (x["m"], x["pageid"]))[:3] for key, rows in hits.items()}


def commons_records(root, anchors, radius, refresh, read_cache, save_cache, guard):
    query = commons_query(anchors, radius)
    key = hashlib.sha256(Path(__file__).read_bytes() + json.dumps(
        [query, sorted(anchors), radius]).encode()).hexdigest()
    path = root / ".cache/commons-screen.json"
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError("Use a real project cache directory and file")
    now = int(time.time())
    guard()
    entry = read_cache(path, key, now)
    if entry and not refresh and (any(entry['rows'].values()) or now - entry['at'] < 300):
        return entry["rows"], {"requests": 0, "age_s": now - entry["at"]}
    try:
        rows = screen_commons(anchors, radius, fetch_commons(query))
    except (ValueError, OSError, TypeError, AttributeError, http.client.HTTPException):
        return {a[0]: [] for a in anchors}, {"requests": 1, "status": "unavailable"}
    guard()
    save_cache(path, {"key": key, "at": now, "rows": rows})
    return rows, {"requests": 1, "age_s": 0}
