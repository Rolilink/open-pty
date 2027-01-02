# SPDX-License-Identifier: MIT
"""Calle 50, Calidonia, Plaza 5 de Mayo and high-rise scenes. Survey plan for each scene.

Same method and options as centro_calles_plan.py, kept apart so that new
places do not touch the recorded inputs of the first streets.
Projected database © OpenStreetMap contributors, ODbL 1.0.
"""
import json
import centro_calles_plan as plan

SCENES = {
    'callecincuenta': dict(
        title='Obarrio · Calle 50', issue=1604, base=[-300, -1180],
        window=[-680, -1420, 60, -980], feature='w383709063',
        streets=['w383709063', 'w1423785813', 'w1258294314']),
    'aquilino': dict(
        title='Bella Vista · Calle 47 y Calle Aquilino de la Guardia', issue=1604, base=[-400, -900],
        window=[-640, -1250, -210, -610], feature='w380236768',
        streets=['w176099313', 'w380236768', 'w372836813']),
    'sohocalles': dict(
        title='Obarrio · Calles de Soho', issue=1604, base=[10, -1460],
        window=[-175, -1590, 195, -1340], feature='w660840510',
        streets=['w660840510', 'w368474195', 'w37959059', 'w38024044']),
    'aquilinotorres': dict(
        title='Bella Vista · Torres junto a Aquilino de la Guardia', issue=1604, base=[-330, -980],
        window=[-760, -1420, -110, -610], feature='w383665954', streets=[],
        replaces=['w383665954', 'w146804521', 'w146827047', 'w383689287', 'w382328026', 'w382328037', 'w382352199'],
        refs=['w1312527808', 'w237881170'], relations={'r17960491': dict(
            v=3, date='2026-11-22', tags={'building': 'apartments', 'building:levels': '42',
                                          'name': 'P.H. The Seawaves'})}),
    'cincuentaeste': dict(
        title='Obarrio · Frentes de Calle 50', issue=1604, base=[-150, -1300],
        window=[-340, -1420, 50, -1140], feature='w383679712', streets=[],
        replaces=['w383679712', 'w1466778040', 'w1466778041', 'w383711203', 'w525237294',
                  'w383703897', 'w383703895', 'w383703894', 'w385876346', 'w385876347',
                  'w385876348', 'w385876349', 'w383711204', 'w383711205', 'w383709062',
                  'w383710488', 'w385316837', 'w383709058', 'w1237640473']),
    'cincuentaoeste': dict(
        title='Bella Vista · Torres de Calle 50', issue=1604, base=[-450, -1100],
        window=[-700, -1290, -290, -970], feature='w383646839', streets=[],
        replaces=['w383646839', 'w336197245', 'w336197244']),
    'cincuentalocales': dict(
        title='Bella Vista · Locales de Calle 50', issue=1604, base=[-480, -1050],
        window=[-700, -1210, -290, -970], feature='w336197246', streets=[],
        replaces=['w383673787', 'w383673786', 'w383673781', 'w383673782', 'w383673785',
                  'w383699146', 'w336197246', 'w1317784683']),
    # High-rises around the finished streets, one tower at a time.
    'cincuentatorres': dict(
        title='Obarrio · Torres junto a Calle 50', issue=1604, base=[-250, -1290],
        window=[-650, -1520, 20, -1130], feature='w660911425', streets=[],
        replaces=['w660911425', 'w283529482', 'w1580822605', 'w300879339']),
    'uruguaytorres': dict(
        title='Bella Vista · Torres junto a Calle Uruguay', issue=1604, base=[-560, -800],
        window=[-900, -920, -240, -670], feature='w146804084', streets=[],
        replaces=['w146804084', 'w1354565492', 'w383666840', 'w369912237', 'w336197243']),
    'bellavistatorres': dict(
        title='Bella Vista · Torres hacia Avenida Balboa', issue=1604, base=[-600, -750],
        window=[-930, -1180, -240, -600], feature='w146804079', streets=[],
        replaces=['w146826466', 'w146804079', 'w1355388730', 'w239524035', 'w146826462']),
    'cangrejotorres': dict(
        title='El Cangrejo · Torres altas', issue=657, base=[-690, -2070],
        window=[-950, -2290, -390, -1870], feature='w1024300190', streets=[],
        replaces=['w1024300190', 'w491142674', 'w491144018', 'w907789645', 'w528002434',
                  'w1315836342', 'w907778694', 'w588504054']),
    'calidoniacentral': dict(
        title='Calidonia · Avenida Central', issue=1603, base=[-2210, 490],
        window=[-2340, 230, -2080, 800], feature='w265035151',
        streets=['w265166490', 'w265166491', 'w265035151']),
    'calidoniafrentes': dict(
        title='Calidonia · Frentes de Avenida Central', issue=1603, base=[-2210, 490],
        window=[-2340, 240, -2060, 680], feature='w387020786', streets=[],
        replaces=['w387015241', 'w387015242', 'w387015243', 'w300882163', 'w701345662',
                  'w387016201', 'w387015240', 'w387015238', 'w387020783', 'w387020786', 'w387016202', 'w387016196', 'w701347802', 'w387016203',
                  'w387016200', 'w387017524', 'w387017527', 'w387016199', 'w387016198',
                  'w701347799', 'w1587476431', 'w701345664', 'w366670411', 'w387020787',
                  'w1591748983', 'w387020789', 'w387020788', 'w1591748982']),
    'cincodemayo': dict(
        title='Calidonia · Plaza 5 de Mayo', issue=1603, base=[-2290, 860],
        window=[-2460, 740, -2110, 1030], feature='w305900046',
        streets=['w335161762', 'w1227045730', 'w1227045731', 'w1550722639', 'w265036286',
                 'w335161759', 'w605025232', 'w605025234', 'w605025235', 'w1550722640',
                 'w628688584', 'w700730595', 'w265189882', 'w1227045732', 'w677492321',
                 'w384100594', 'w384100576', 'w147110411', 'w559557077', 'w265035168',
                 'w41118347'],
        refs=['w305900046', 'w384048954']),
    # Elevated carriageways, to the east end of the mapped bridge.
    'viaductocinco': dict(
        title='Calidonia · Viaducto sobre Plaza 5 de Mayo', issue=1603, base=[-2290, 860],
        window=[-2530, 640, -1770, 1200], feature='w556860656', deck=True,
        streets=['w82106827', 'w82106828', 'w337459694', 'w556858944', 'w556860655',
                 'w556860656', 'w556860657', 'w556860658', 'w556864946', 'w556864949',
                 'w556864950', 'w556864951', 'w74465919', 'w384071175',
                 'w556866332', 'w556866335', 'w82106820', 'w556870431']),
    # Remaining fronts that face the finished streets.
    'calidonialocales': dict(
        title='Calidonia · Más frentes de Avenida Central y Plaza 5 de Mayo', issue=1603, base=[-2230, 620],
        window=[-2400, 220, -2060, 1080], feature='w384100574', streets=[],
        replaces=['w384118429', 'w384100574', 'w384100575', 'w701345641', 'w701345640', 'w1591717118',
                  'w609252616', 'w1591717119', 'w605386925', 'w1582452698', 'w605386922', 'w384094537',
                  'w384100582', 'w385149611', 'w384042717', 'w384071186', 'w1383572857']),
    'uruguaylocales': dict(
        title='Bella Vista · Más frentes junto a Calle Uruguay', issue=1604, base=[-580, -860],
        window=[-880, -1070, -320, -620], feature='w383665944', streets=[],
        replaces=['w383665944', 'w383665943', 'w1212654380', 'w383649415', 'w383665942', 'w1580903638',
                  'w383649420', 'w1580903658', 'w1580903632', 'w383649416', 'w383673779', 'w383673783',
                  'w383665939', 'w336197249', 'w146826460', 'w383654389', 'w385876343', 'w1355388736', 'w1221221263']),
    'obarriolocales': dict(
        title='Obarrio · Más frentes de Calle 50', issue=1604, base=[-120, -1290],
        window=[-300, -1640, 140, -1110], feature='w383703893', streets=[],
        replaces=['w383679713', 'w383703893', 'w1230748389', 'w385324950', 'w521926466', 'w385324951']),
    'argentinalocales': dict(
        title='El Cangrejo · Más frentes de Vía Argentina', issue=657, base=[-600, -2050],
        window=[-980, -2180, -260, -1870], feature='w383872366', streets=[],
        replaces=['w907795099', 'w383872366', 'w382551099', 'w382551098', 'w907778684', 'w1348142753',
                  'w382551100', 'w1348742307']),
    'cincodemayofrentes': dict(
        title='Calidonia · Asamblea Nacional y frentes de Plaza 5 de Mayo', issue=1603,
        base=[-2300, 850], window=[-2530, 690, -2110, 1030], feature='w605386930', streets=[],
        replaces=['w697835769', 'w605386930', 'w605386929', 'w384048953', 'w384048960',
                  'w609032978', 'w1488716006', 'w384042716', 'w1488716000', 'w1488716004',
                  'w1285239585']),
}
ground = plan.select


def select(name, row, found):
    """Add elevated carriageways (bridge roads) and multipolygon buildings to the street plans."""
    if not row.get('deck'):
        data = ground(name, row, found)
        for ref, meta in row.get('relations', {}).items():
            # Multipolygon buildings: outline as prepared in the map tile.
            shapes = {json.dumps(b[3]) for tile in data['tiles'] for b in json.loads(
                (plan.ROOT/'public/city'/(tile+'.json')).read_bytes())['buildings'] if b[0] == ref}
            plan.require(len(shapes) == 1, f'{name}: review outline of {ref}')
            outline, = json.loads(shapes.pop())
            data['features'][ref] = dict(**meta, points=[*outline, outline[0]])
            data['replaces'] = [*data['replaces'], ref]
            data['refs'] = [*data['refs'], ref]
        return data
    data = ground(name, {**row, 'streets': [], 'refs': row['streets'] + row.get('refs', [])}, found)
    for tile in data['tiles']:
        for num, width, bridge, _ in json.loads(
                (plan.ROOT/'public/city'/(tile+'.json')).read_bytes())['roads']:
            if bridge and width > 0 and f'w{num}' in row['streets']:
                data['widths'][f'w{num}'] = width
    plan.require(set(data['widths']) == set(row['streets']), f'{name}: review tile streets')
    data['streets'] = row['streets']
    return data


if __name__ == '__main__':
    plan.SCENES, plan.HALO, plan.select = SCENES, (-2800, -3000, 700, 1400), select
    plan.main()
