# SPDX-License-Identifier: MIT
"""High-rises of Avenida Balboa, Bella Vista, El Cangrejo and Punta Paitilla.

Survey plan for each scene.

Same method and options as centro_lugares_plan.py, kept apart so that new
places do not touch the recorded inputs of earlier scenes.
Projected database © OpenStreetMap contributors, ODbL 1.0.
"""
import centro_calles_plan as plan
import centro_lugares_plan as places

SCENES = {
    'calledos': dict(
        title='Bella Vista · Calle 52 Este y Calle Ricardo Arias', issue=1604, base=[-540, -1290],
        window=[-850, -1500, -290, -1160], feature='w28878433',
        streets=['w28878433', 'w372836814', 'w41118403', 'w41118412', 'w108848740', 'w368464556']),
    'balboaaltas': dict(
        title='Bella Vista · Torres altas de Avenida Balboa', issue=1604, base=[-1030, -680],
        window=[-1230, -960, -850, -470], feature='w1237090400', streets=[],
        replaces=['w1237090400', 'w995758296', 'w146826463', 'w1361498445',
                  'w146826464', 'w383662608', 'w1237315213', 'w383645004']),
    'cangrejoaltas': dict(
        title='El Cangrejo · Más torres', issue=657, base=[-930, -1880],
        window=[-1200, -2120, -680, -1740], feature='w383829625', streets=[],
        replaces=['w383829625', 'w1349030401', 'w1349030395', 'w1349030404', 'w769983083']),
    'cangrejonorte': dict(
        title='El Cangrejo · Torres del norte', issue=657, base=[-1085, -2120],
        window=[-1260, -2320, -930, -1940], feature='w1348634165', streets=[],
        replaces=['w1348634165', 'w1348568210', 'w1348568216', 'w1348714261', 'w1348714260',
                  'w1348408661', 'w383872375', 'w383876263', 'w383876265']),
    'paitillasur': dict(
        title='Punta Paitilla · Torres de la bahía', issue=1607, base=[340, -230],
        window=[220, -470, 470, -40], feature='w342631438', streets=[],
        replaces=['w342631438', 'w336197258', 'w342631433', 'w336197257', 'w385055671',
                  'w342631448', 'w342631451']),
    'cangrejooeste': dict(
        title='El Cangrejo · Torres del oeste', issue=657, base=[-1060, -1710],
        window=[-1260, -1880, -880, -1540], feature='w1348830918', streets=[],
        replaces=['w1348830918', 'w499545869', 'w1348853110', 'w383889969', 'w1072762581',
                  'w1349030394', 'w383895744', 'w1348788288']),
    'paitillaaltas': dict(
        title='Punta Paitilla · Torres altas', issue=1607, base=[370, -300],
        window=[220, -540, 640, -100], feature='w342631475', streets=[],
        replaces=['w342631475', 'w342631436', 'w385056903', 'w336197252', 'w342631455',
                  'w297756012', 'w342631441', 'w342631434', 'w342631457',
                  'w385055675']),
    'bellavistaaltas': dict(
        title='Bella Vista · Torres del oeste', issue=1604, base=[-1230, -980],
        window=[-1480, -1330, -1030, -440], feature='w179213740', streets=[],
        replaces=['w179213740', 'w1352466403', 'w1568097260', 'w1315716958', 'w1316811208',
                  'w179213732', 'w179213722', 'w179213729', 'w382537471']),
    'obarrioaltas': dict(
        title='Obarrio · Torres de oficinas', issue=1604, base=[0, -1800],
        window=[-540, -2080, 480, -1480], feature='w382489829', streets=[],
        replaces=['w382489829', 'w382503809', 'w382503812', 'w930788945']),
    'crestaaltas': dict(
        title='Bella Vista · Torres de La Cresta', issue=1604, base=[-1290, -850],
        window=[-1620, -1170, -910, -530], feature='w1351860211', streets=[],
        replaces=['w1351860211', 'w1351921095', 'w1285277975', 'w995758294', 'w1316809649',
                  'w1316810210', 'w237881171']),
    'paitillacalles': dict(
        title='Punta Paitilla · Calles Winston Churchill y Roberto Lewis', issue=1607, base=[430, -240],
        window=[240, -440, 640, 20], feature='w147607964',
        streets=['w147607964', 'w179816286', 'w380389666', 'w180575163', 'w180575162']),
    'marbellaaltas': dict(
        title='Marbella · Torres altas', issue=1604, base=[0, -860],
        window=[-260, -1040, 260, -700], feature='w146827880', streets=[],
        replaces=['w146827880', 'w383697949', 'w660911127', 'w1282265766', 'w1212654377']),
    'argentinaoeste': dict(
        title='El Cangrejo · Avenida Argentina, tramo oeste', issue=657, base=[-1110, -1990],
        window=[-1360, -2160, -840, -1800], feature='w383884524',
        streets=['w383884524', 'w1256626414', 'w179864690', 'w179864698']),
    'argentinaaltas': dict(
        title='El Cangrejo · Torres de Avenida Argentina', issue=657, base=[-1130, -2010],
        window=[-1360, -2140, -900, -1870], feature='w1348382998', streets=[],
        replaces=['w1348382998', 'w1348383003', 'w1282249309', 'w835344383', 'w383872370',
                  'w1348768379']),
    'samuelnorte': dict(
        title='Obarrio · Avenida Samuel Lewis, lado norte', issue=1604, base=[-240, -1700],
        window=[-460, -1830, -40, -1540], feature='w382493721', streets=['w37959103'],
        replaces=['w382489830', 'w382489834', 'w382493708', 'w382566605', 'w382566604', 'w382493710',
                  'w893074964', 'w382493721', 'w382493723', 'w382493726', 'w382499499', 'w382499498']),
    'samuelsur': dict(
        title='Obarrio · Avenida Samuel Lewis, lado sur', issue=1604, base=[-230, -1620],
        window=[-450, -1780, -20, -1490], feature='w382498100', streets=['w37959103'],
        replaces=['w416481794', 'w382489831', 'w382493740', 'w416481795', 'w382498098', 'w416481796',
                  'w382498100', 'w382498101', 'w382498102', 'w382498103', 'w382498104',
                  'w382498105', 'w382498106', 'w1466778039', 'w1466778033', 'w382493737']),
    'santuarionacional': dict(
        title='Obarrio · Santuario Nacional del Corazón de María', issue=1604, base=[-285, -1580],
        window=[-370, -1670, -200, -1510], feature='w382498099', streets=['w37959103'],
        replaces=['w382498099']),
    'cruzherrera': dict(
        title='Obarrio · Calle José de la Cruz Herrera', issue=1604, base=[-130, -1420],
        window=[-310, -1690, 70, -1150], feature='w38023863', streets=['w368474378', 'w38023863']),
    'samuellewis': dict(
        title='Obarrio · Avenida Samuel Lewis', issue=1604, base=[-260, -1650],
        window=[-490, -1810, -20, -1470], feature='w37959103', streets=['w37959103']),
    'federicoboyd': dict(
        title='Bella Vista · Avenida Federico Boyd', issue=1604, base=[-800, -930],
        window=[-960, -1310, -640, -540], feature='w28878428',
        streets=['w28878428', 'w82306608', 'w1257581787', 'w1575529366', 'w1434018544', 'w1257501043',
                 'w372836812', 'w1257581788']),
    'viaespanaaltas': dict(
        title='Vía España · Torres altas', issue=657, base=[-950, -1420],
        window=[-1130, -1700, -560, -1160], feature='w1352628723', streets=[],
        replaces=['w1352628723', 'w383809414', 'w383833366', 'w1360228298']),
}

if __name__ == '__main__':
    places.SCENES = plan.SCENES = SCENES
    plan.HALO, plan.select = (-2800, -3000, 1200, 1400), places.select
    plan.main()
