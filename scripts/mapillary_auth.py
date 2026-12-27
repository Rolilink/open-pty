"""Optional backend credential lookup. The OSM build never calls this module."""
import os
from pathlib import Path


def mapillary_token():
    value = os.environ.get('MAPILLARY_ACCESS_TOKEN', '').strip()
    if value:
        return value
    try:
        return (Path.home()/'.config/open-pty/mapillary.token').read_text().strip() or None
    except FileNotFoundError:
        return None
