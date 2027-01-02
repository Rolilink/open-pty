# SPDX-License-Identifier: MIT
"""Hand outlines from a quick block layer to registered San Miguelito scenes.

Removes only the replaced buildings from models/blocks and public/blocks and
refreshes the counts and tile digests. Every other building keeps its exact
mesh. The ledger lists each handed outline under "handedOver".

  python3 -B scripts/miguelito_handover.py
"""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def dump(path, data):
    raw = (json.dumps(data, separators=(',', ':'), ensure_ascii=False)+'\n').encode()
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


def main():
    rows = json.loads((ROOT/'scripts/area_scenes.json').read_text())
    taken = {ref: m['id'] for m in json.loads((ROOT/'models/native.json').read_text())
             if rows.get(m['id'], {}).get('area', '').startswith('miguelito') for ref in m['replaces']}
    for area in json.loads((ROOT/'src/block-tiles.json').read_text()):
        path = ROOT/f'models/blocks/{area}.json'
        book = json.loads(path.read_bytes())
        moved = sorted(taken.keys() & book['sites'].keys())
        if not moved:
            continue
        tiles = {}
        for ref in moved:
            site = book['sites'].pop(ref)
            assert not site.get('observed'), ref+' is an individually studied building'
            count = book['counts'][site['district']]
            count[site['category']] -= 1
            prior = 'priorTagged' if (site['levels'] or 0) >= 3 else 'priorOther'
            count[prior] = count.get(prior, 0)+1
            tiles.setdefault(site['tile'], []).append(ref)
            book.setdefault('handedOver', {})[ref] = taken[ref]
        for tile, refs in tiles.items():
            file = ROOT/f'public/blocks/{area}/{tile}.json'
            mesh = json.loads(file.read_bytes())
            for ref in refs:
                del mesh[ref]
            book['tiles'][tile] = dict(buildings=len(mesh),
                                       triangles=sum(len(f)-3 for m in mesh.values() for f in m['faces']),
                                       sha256=dump(file, mesh))
        dump(path, book)
        print(area, len(moved), 'outlines handed over,', len(book['sites']), 'remain')


if __name__ == '__main__':
    main()
