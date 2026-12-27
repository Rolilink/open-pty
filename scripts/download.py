"""Fetch one public Geofabrik PBF, preserving any previous copy on failure."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

SNAPSHOT = 'https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf'
SHA256 = '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55'
BASE = 'https://download.geofabrik.de/central-america/panama-latest.osm.pbf'
CACHE = Path('.cache')
PBF = CACHE / 'panama-latest.osm.pbf'
LIMIT = 512 * 1024**2
FILE_LIMIT = 100 * 1024**2


def download(refresh):
    if PBF.exists() and not refresh:
        print('Reusing', PBF)
        return
    CACHE.mkdir(exist_ok=True)
    if sum(p.stat().st_size for p in CACHE.rglob('*') if p.is_file()) + FILE_LIMIT > LIMIT:
        raise SystemExit('Local cache cap reached. Review cache before downloading.')
    expected = 'ec2c00cc32f5bfdd2272a3be7dab1752'
    if refresh:
        with urlopen(BASE+'.md5',timeout=30) as res:
            expected = res.read(512).split()[0].decode('ascii')
    digest = hashlib.md5(usedforsecurity=False)
    part = PBF.with_suffix('.part')
    try:
        with urlopen(BASE if refresh else SNAPSHOT,timeout=90) as res, part.open('wb') as out:
            while chunk := res.read(1024**2):
                if out.tell()+len(chunk)>FILE_LIMIT:
                    raise ValueError('Extract exceeds download limit')
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest()!=expected:
            raise ValueError('Geofabrik checksum mismatch')
        if not refresh and hashlib.sha256(part.read_bytes()).hexdigest()!=SHA256:
            raise ValueError('Snapshot does not match reviewed input')
        part.replace(PBF)
        print('Verified', PBF)
    finally:
        part.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh',action='store_true')
    download(parser.parse_args().refresh)
