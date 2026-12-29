"""Rank capture metadata for review. Angles establish neither visibility nor rights."""
import datetime as dt
import math
from itertools import islice, zip_longest


def captured_date(timestamp):
    """Convert a capture timestamp in milliseconds to an ISO UTC date, if valid."""
    if type(timestamp) in (int, float):
        try:
            return dt.datetime.fromtimestamp(timestamp / 1000, dt.timezone.utc).date().isoformat()
        except (ValueError, OverflowError, OSError):
            pass
    return None


def compass_heading(value):
    """Canonical clockwise angle in [0, 360), or None for unusable metadata."""
    if type(value) in (int, float) and 0 <= value <= 360:
        return value % 360
    return None


def _bearing(lon, lat, target_lon, target_lat):
    """Initial great-circle bearing from the camera, clockwise from true north."""
    delta = math.radians(target_lon - lon)
    start, end = math.radians(lat), math.radians(target_lat)
    east = math.sin(delta) * math.cos(end)
    north = math.cos(start) * math.sin(end) - math.sin(start) * math.cos(end) * math.cos(delta)
    # The tangent length is sin(central angle). Ignore sub-metre offsets.
    if math.hypot(east, north) * 6371008.8 < 1:
        return None
    return math.degrees(math.atan2(east, north)) % 360


def _round_robin(groups):
    for cycle in zip_longest(*groups):
        for row in cycle:
            if row is not None:
                yield row


def _sample(winners, limit):
    # Insertion order puts the best type first and the best sector first within it.
    by_type = {}
    for _, bearing, row in sorted(winners):
        sectors = by_type.setdefault(row["panorama"], {})
        sector = int((bearing + 22.5) % 360 / 45)  # Centre north on 0°.
        sectors.setdefault(sector, []).append(row)

    streams = [_round_robin(sectors.values()) for sectors in by_type.values()]
    return list(islice(_round_robin(streams), max(0, min(limit, 12))))


def candidates(rows, center_lonlat, limit, tolerance=35, minimum=12):
    """Count eligible images and return the best angle from each selected sequence."""
    best = {}
    count = 0
    for image_id, (meters, props, lon, lat) in rows.items():
        sequence = props.get("sequence_id")
        if not sequence or not all(math.isfinite(v) for v in (meters, lon, lat)):
            continue
        if meters < max(1, minimum):
            continue
        bearing = _bearing(lon, lat, *center_lonlat)
        if bearing is None:
            continue

        flag = props.get("is_pano")
        panorama = flag is True or (type(flag) is int and flag == 1)
        heading = compass_heading(props.get("compass_angle"))
        difference = None
        if not panorama:
            if heading is None:
                continue
            difference = abs(math.remainder(heading - bearing, 360))
            if difference > tolerance:
                continue

        count += 1
        # A panorama can turn to any bearing. Break alignment ties by range and ID.
        rank = (difference or 0, meters, int(image_id), image_id)
        if sequence in best and best[sequence][0] <= rank:
            continue
        best[sequence] = rank, bearing, {
            "id": image_id,
            "url": f"https://www.mapillary.com/app/?pKey={image_id}",
            "distance_m": round(meters, 1),
            "heading_deg": heading,
            "bearing_deg": round(bearing, 1) % 360,
            "difference_deg": None if panorama else round(difference, 1),
            "panorama": panorama,
            "captured": captured_date(props.get("captured_at")),
            "subject_verified": False,
        }

    return {"candidate_images": count, "candidate_sequences": len(best),
            "candidates": _sample(best.values(), limit)}
