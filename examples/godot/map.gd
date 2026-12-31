extends Node3D

# Metres. X east, Y estimated height above EGM2008, Z south.
# Far GLBs already contain the absolute node translations. Full-detail
# GLBs are local to a landmark and receive exactly one translation.
const ROOT := "res://scenes/"
const VIEWS := [
    ["Calidonia · Marañón", Vector3(-1912.45,316.048,1337.648), Vector3(-2042,36,1017), 47.0],
    ["P.H. Bay View · Avenida Haití", Vector3(-1947.487,117.672,1238.902), Vector3(-2020,48,1050), 48.0],
    ["Bay View · Acceso", Vector3(-2042.024,7.51,1021.723), Vector3(-2035.946,8.54,1033.362), 65.0],
    ["P.H. Plaza del Pacífico", Vector3(-2036.505,77.579,974.496), Vector3(-1965.136,11.5,1014.057), 49.0],
    ["Plaza del Pacífico · Acceso", Vector3(-2007.069,6.95,982.471), Vector3(-1986.779,13.51,993.844), 65.0],
    ["Zona Paga del Marañón", Vector3(-2114.62,78.148,927.601), Vector3(-2147.87,8.52,963.257), 46.0],
    ["Marañón · Andén", Vector3(-2137.914,8.21,980.718), Vector3(-2149.372,8.025,959.417), 65.0],
    ["Calidonia Sur", Vector3(-1230,355,476), Vector3(-1481,83,307), 49.0],
    ["Avenida Ecuador", Vector3(-1440.06,8.12,230.06), Vector3(-1484.38,15.6,204.82), 68.0],
    ["Destiny Tower", Vector3(-1373.2,114.66,331.89), Vector3(-1432.37,103,248.45), 52.0],
    ["Café Boulevard Balboa", Vector3(-1438.25,8.12,291.99), Vector3(-1442.97,7.69,280.52), 59.0],
    ["Cinta Costera", Vector3(-1010,240,38), Vector3(-1315,25,4), 52.0],
    ["Avenida Balboa", Vector3(-468,328,55), Vector3(-1090,84,-455), 48.0],
    ["Calidonia Oeste", Vector3(-1480.414,302.809,981.419), Vector3(-1784,53,820), 43.0],
    ["Balboa Office Center", Vector3(-1700.686,5.317,694.77), Vector3(-1716.749,7.103,699.384), 62.0],
    ["Calle 25 Este", Vector3(-1756.94,6.423,795.072), Vector3(-1746.228,4.884,775.856), 62.0],
    ["The Sands", Vector3(-1682.694,158.398,1084.408), Vector3(-1859,61,920), 43.0],
    ["Galería de The Sands", Vector3(-1828.484,6.622,922.035), Vector3(-1846.809,8.449,930.232), 62.0],
    ["Cinta Costera · Gazebo 1", Vector3(-1777,32,1010), Vector3(-1755.2,3.7,988.87), 41.0],
    ["Gazebo 1 · Bancas y alero", Vector3(-1739.6,5.087,995.5), Vector3(-1755.2,5,988.87), 59.0],
    ["Atheyna Bylon · Acceso sur", Vector3(-1618.043,3.844,860.874), Vector3(-1617.07,5.58,846.52), 59.0],
    ["Cinta Costera · Pasarela sur", Vector3(-1700,55,892), Vector3(-1694,5,835), 49.0],
    ["Pasarela sur · Sobre la avenida", Vector3(-1712.273,12.279,826.11), Vector3(-1690,10.24,839.33), 59.0],
    ["Pasarela sur · Desde el andén", Vector3(-1712.5,6.103,838.43), Vector3(-1696.5,8.45,835), 59.0],
    ["H2O on The Ocean · Avenida Balboa", Vector3(-1444,105,604), Vector3(-1583,48,444), 46.0],
    ["H2O · Acceso", Vector3(-1558.8896,6.6821,476.9484), Vector3(-1569.23,8.55,452.74), 62.0],
    ["Edificio Daniela · Calle 31 Este", Vector3(-1596,73,365), Vector3(-1602.8,10,410), 46.0],
    ["Daniela · Entrada", Vector3(-1585.4586,8.1255,395.0706), Vector3(-1596.6164,8.38,400.5968), 62.0],
    ["Paseo Treinta · Esquina de Calle 31", Vector3(-1526,39,454), Vector3(-1554.35,6.08,433.86), 46.0],
    ["Paseo Treinta · Acera", Vector3(-1553.4738,7.7135,432.3033), Vector3(-1563.8282,6.36,449.4144), 62.0],
    ["Atalaya · Avenida Balboa", Vector3(-1474,8.08,357.21), Vector3(-1523.95,26.58,370.23), 55.0],
    ["Atalaya · Galerías", Vector3(-1504.61,33.08,368.57), Vector3(-1518.79,37.28,370.06), 49.0],
    ["P.H. Element · Perfil", Vector3(-1467,105,479), Vector3(-1550,66,391), 61.0],
    ["P.H. Element · Terrazas", Vector3(-1503,61,407), Vector3(-1544,57,395), 51.0],
    ["Edificio Balboa 32 · Calidonia", Vector3(-1532,33,321), Vector3(-1554.6,14,351), 46.0],
    ["Balboa 32 · Entrada", Vector3(-1544.7,8.12,331), Vector3(-1554.301,10.47,341.392), 63.0],
    ["Calle 32 Este · Dos edificios bajos", Vector3(-1559.9,35,316.5), Vector3(-1573,10.2,344.5), 45.0],
    ["Calle 32 Este · Dos portales", Vector3(-1559.15,8.1209,320.84), Vector3(-1566.3,8.95,334.49), 61.0],
    ["Calle 32 Este · Paseo suroeste", Vector3(-1544.35,26,315.3), Vector3(-1560.83,6.46,334.81), 48.0],
    ["Calle 32 Este · Acera", Vector3(-1574.85,8.1224,327.28), Vector3(-1557.6,6.48,336.96), 63.0],
    ["Estacionamiento · Avenida Balboa", Vector3(-1725,136,756), Vector3(-1636,2.33,676), 47.0],
    ["Estacionamiento · Pasillo", Vector3(-1652,4.254,703), Vector3(-1636,2.33,676), 62.0],
    ["Cruce de Calidonia · Dos calzadas", Vector3(-1704,66,880), Vector3(-1759.77,5.081,831), 53.0],
    ["Cruce de Calidonia · Pulsadores", Vector3(-1772.9,6.5832,824.34), Vector3(-1759.77,5.081,831), 62.0],
    ["Palacio de España · La Exposición", Vector3(-1822,47,12), Vector3(-1855,23.5,52), 48.0],
    ["Palacio de España · Arcos", Vector3(-1844,19.82,32), Vector3(-1851,21,45), 62.0],
    ["Palacio Dr. Belisario Porras", Vector3(-1826,41,-24), Vector3(-1798,23.5,-57), 48.0],
    ["Gobernación · Galería", Vector3(-1810,19.848,-34), Vector3(-1797,23.9,-57), 62.0],
    ["Antiguo Palacio de Arte", Vector3(-1764,40,4), Vector3(-1745,23,-28), 52.0],
    ["Palacio de Arte · Reloj", Vector3(-1757.4,18.2826,-5.7), Vector3(-1745,22.5,-27), 62.0],
    ["Parque Belisario Porras", Vector3(-1865,174,93), Vector3(-1802.15,18,11.94), 51.0],
    ["Parque Porras · Plaza", Vector3(-1815,18.9426,34.3), Vector3(-1802.15,21.8,11.94), 62.0],
    ["Edificio circular · La Exposición", Vector3(-1782,33,-23), Vector3(-1771.1,19.62,-42.4), 46.0],
    ["Cubierta de tejas · La Exposición", Vector3(-1779,19.056,-28), Vector3(-1771.1,19.7,-42.4), 62.0],
    ["Marina Terraces · Calle 42", Vector3(-1034,143,-458), Vector3(-1066.2,58,-415), 54.0],
    ["Marina Terraces · Acceso", Vector3(-1056,8.8015,-445), Vector3(-1062.1,12.9,-427.45), 62.0],
    ["Nuovo · Calle 42", Vector3(-1161,197,-502), Vector3(-1121,63,-422), 47.0],
    ["Nuovo · Entrada", Vector3(-1112,9.7991,-455), Vector3(-1116.52,13.9,-437.27), 62.0],
    ["Aquazul · Calle 42", Vector3(-1205,129,-470), Vector3(-1166.5,43,-429), 50.0],
    ["Aquazul · Esquina", Vector3(-1169,11.346,-470), Vector3(-1164.95,14.7,-447.27), 62.0],
    ["Vista Balboa · Calle 40 Este", Vector3(-1236,181,-331), Vector3(-1207,56,-232), 48.0],
    ["Vista Balboa · Entrada", Vector3(-1194,8.2363,-260), Vector3(-1202,12.25,-245), 62.0],
    ["South Beach · Calle 39 Este", Vector3(-1252,170,-219), Vector3(-1234,51,-160), 52.0],
    ["South Beach · Acceso", Vector3(-1219,8.3114,-192), Vector3(-1229.6,13,-173.5), 62.0],
    ["Balboa Bay · Calle 40 Este", Vector3(-1255,171,-353), Vector3(-1318,55,-293), 51.0],
    ["Balboa Bay · Pórtico", Vector3(-1308,9.756,-326), Vector3(-1318,14,-309), 62.0],
    ["Alexa · Calle 39 Este", Vector3(-1294,119,-251), Vector3(-1341,36,-223), 49.0],
    ["Alexa · Fachada", Vector3(-1326,9.792,-250), Vector3(-1334.8,14,-234), 62.0],
    ["Bonanza Plaza · Calle 41", Vector3(-1351,97,-465), Vector3(-1409,47,-432), 54.0],
    ["Bonanza Plaza · Acceso", Vector3(-1394,14.512,-457), Vector3(-1401,17,-445), 62.0],
    ["Torre Habana · Avenida Cuba", Vector3(-1491,96,-393), Vector3(-1498,43,-457), 48.0],
    ["Torre Habana · Entrada", Vector3(-1471,15.764,-440), Vector3(-1484.4,20,-447.3), 62.0],
    ["Tarraco · Calidonia", Vector3(-1472,89,-393), Vector3(-1529,38,-415), 46.0],
    ["Tarraco · Pórtico", Vector3(-1524.8,16.9144,-400.9), Vector3(-1528.2,18,-406.9), 62.0],
    ["Escuela Americana · Calle 41", Vector3(-1346,51,-456), Vector3(-1370,23,-418), 43.0],
    ["Escuela Americana · Fachada", Vector3(-1366.2,13.23,-438), Vector3(-1371,14,-429.3), 62.0],
    ["Edificio Hatillo · Alcaldía", Vector3(-1734,86,-122), Vector3(-1605,34,-99), 43.0],
    ["Edificio Hatillo · Avenida Cuba", Vector3(-1669,16.846,-135), Vector3(-1622,39,-109), 62.0],
    ["Facultad Gorgas · Calle 35", Vector3(-1568,66,17), Vector3(-1598,22,-22), 45.0],
    ["Facultad Gorgas · Entrada", Vector3(-1573,13.754,-9), Vector3(-1584,17,-15.5), 62.0],
    ["Hotel Latino · Calle 36", Vector3(-1656,66,-141), Vector3(-1643,25,-188), 44.0],
    ["Hotel Latino · Portal", Vector3(-1658,16.282,-165), Vector3(-1651.6,18,-176.8), 62.0],
    ["Iglesia Cristo Rey · Cubiertas", Vector3(-1521,58,-161), Vector3(-1474.3,18,-117.5), 45.0],
    ["Cristo Rey · Avenida Justo Arosemena", Vector3(-1505,11.93,-145), Vector3(-1485.2,20.4,-133.3), 62.0],
    ["Cristo Rey · Portada", Vector3(-1495,11.803,-133.7), Vector3(-1487.8,15.3,-129.5), 62.0],
    ["Escuela Latinoamericana · Vista aérea", Vector3(-1490,34,-127), Vector3(-1514.8,14,-147.5), 45.0],
    ["Escuela Latinoamericana · Avenida", Vector3(-1497,11.81,-137), Vector3(-1511,14.3,-146), 62.0],
    ["Escuela Latinoamericana · Celosía", Vector3(-1505,12.06,-132), Vector3(-1515.9,14,-137.94), 62.0],
    ["Laboratorio Central · Vista aérea", Vector3(-1453,40,-85), Vector3(-1478.6,16,-51.5), 45.0],
    ["Laboratorio Central · Calle 36", Vector3(-1470,12.128,-67), Vector3(-1476,15.2,-55), 62.0],
    ["Laboratorio Central · Parasoles", Vector3(-1462,12.064,-62), Vector3(-1473,16,-54), 62.0],
    ["Junto a Cristo Rey · Dos cubiertas", Vector3(-1497,39,-50), Vector3(-1490,15,-91), 42.0],
    ["Junto a Cristo Rey · Calle 36", Vector3(-1490,12.446,-71), Vector3(-1487,13,-82), 62.0],
    ["Junto a Cristo Rey · Esquina", Vector3(-1519,12.752,-102), Vector3(-1506,14,-100), 62.0],
    ["Torre Mundial · Cubierta en T", Vector3(-1110,105,-340), Vector3(-1077,28,-296), 42.0],
    ["Torre Mundial · Avenida Balboa", Vector3(-1050,7.834,-256), Vector3(-1067,22,-290), 62.0],
    ["Torre Mundial · Entrada", Vector3(-1049,8.396,-282), Vector3(-1061.5,11.651,-287), 62.0],
    ["Supreme Storage · Vista aérea", Vector3(-1084,84,-307), Vector3(-1153,30,-287), 43.0],
    ["Supreme Storage · Calle 41", Vector3(-1111,8.7121,-301), Vector3(-1146,25.8,-287), 62.0],
    ["Supreme Storage · Accesos", Vector3(-1130,8.4432,-280), Vector3(-1141,12,-290), 62.0],
    ["Condominio Anayansi · Vista aérea", Vector3(-1181,68,-94), Vector3(-1242,25,-132), 40.0],
    ["Condominio Anayansi · Avenida 5a Sur", Vector3(-1206,7.6963,-107), Vector3(-1236,24,-130), 62.0],
    ["Condominio Anayansi · Balcones", Vector3(-1223,8.0362,-125), Vector3(-1235,12,-129), 62.0],
    ["P.H. Bella Vista · Dos cubiertas", Vector3(-1554,122,-625), Vector3(-1596,55,-717), 45.0],
    ["P.H. Bella Vista · Torre", Vector3(-1614,26.936,-657), Vector3(-1596,49,-720), 62.0],
    ["P.H. Bella Vista · Entrada", Vector3(-1600,25.752,-686), Vector3(-1601,29.5,-704), 62.0],
    ["Condominio Carmana · Terraza", Vector3(-1620,99,-539), Vector3(-1690,43,-517), 46.0],
    ["Condominio Carmana · Avenida Central", Vector3(-1642,27.34,-519), Vector3(-1688,41,-517), 62.0],
    ["Condominio Carmana · Pórtico", Vector3(-1659,27.186,-496), Vector3(-1675,32,-504), 62.0],
    ["P.H. Connie · Vista aérea", Vector3(-1645,84,-439), Vector3(-1706,37,-479), 39.0],
    ["P.H. Connie · Avenida Central", Vector3(-1689,25.846,-451), Vector3(-1704,37.5,-479), 62.0],
    ["P.H. Connie · Galería", Vector3(-1683,26.306,-465), Vector3(-1696,30,-477), 62.0],
    ["Clínica Bella Vista · Ala baja", Vector3(-1655,84,-399), Vector3(-1590,29,-418), 37.0],
    ["Clínica Bella Vista · Vista de esquina", Vector3(-1618,21.336,-404), Vector3(-1594,28,-416), 62.0],
    ["Clínica Bella Vista · Calle 39 Este", Vector3(-1612,20.552,-394), Vector3(-1596,26,-406), 62.0],
    ["Centro Médico Integral · Vista aérea", Vector3(-1473,91,-196), Vector3(-1457,28,-272), 48.0],
    ["Centro Médico Integral · Justo Arosemena", Vector3(-1439,10.44,-227), Vector3(-1456,24,-267), 62.0],
    ["Centro Médico Integral · Entrada", Vector3(-1422,10.248,-257), Vector3(-1446,15.5,-264), 62.0],
    ["Hospital Nacional · Vista aérea", Vector3(-1570,75,-370), Vector3(-1502,18,-294), 37.0],
    ["Hospital Nacional · Avenida Cuba", Vector3(-1552,15.268,-314), Vector3(-1529,18,-312), 62.0],
    ["Hospital Nacional · Marquesina", Vector3(-1541,14.92,-318), Vector3(-1526,15.8,-311), 62.0],
    ["Hospital Maternidad · Vista aérea", Vector3(-1451,91,24), Vector3(-1437,21,95), 39.0],
    ["Hospital Maternidad · Calle 34 Este", Vector3(-1474,8.762,113), Vector3(-1438,26,93), 62.0],
    ["Hospital Maternidad · Calle 35 Este", Vector3(-1426,9.628,65), Vector3(-1435,12,77), 62.0],
    ["Hospital del Niño · Dos alas", Vector3(-1506,82,134), Vector3(-1439,14,158), 37.0],
    ["Hospital del Niño · Calle 34 Este", Vector3(-1454,8.68,119), Vector3(-1436,17,153), 62.0],
    ["Hospital del Niño · Entrada", Vector3(-1432,8.788,124), Vector3(-1440.55,9,138.12), 62.0],
    ["Escuela Panamá · Vista aérea", Vector3(-1585,68,272), Vector3(-1522,11,239), 33.0],
    ["Escuela Panamá · Calle 33", Vector3(-1557,8.125,246), Vector3(-1524,11,245), 62.0],
    ["Escuela Panamá · Galería", Vector3(-1535,8.12,260), Vector3(-1526,11,244), 62.0],
    ["Hotel Innfiniti · Vista aérea", Vector3(-1554,98,254), Vector3(-1619,36,237), 39.0],
    ["Hotel Innfiniti · Calle 33", Vector3(-1572,8.1388,235), Vector3(-1619,29,234), 62.0],
    ["Hotel Innfiniti · Entrada", Vector3(-1607,10.0452,209), Vector3(-1613,15,225), 62.0],
    ["Residencial Las Dunas · Vista aérea", Vector3(-1569.83,59.34,265.81), Vector3(-1592,15,198), 36.0],
    ["Residencial Las Dunas · Calle 33", Vector3(-1596,8.4886,237), Vector3(-1600,16.5,212), 62.0],
    ["Residencial Las Dunas · Acceso", Vector3(-1610,9.5948,223), Vector3(-1602,13.6,210), 62.0],
    ["Residencial Turístico Cancún · Vista aérea", Vector3(-1655.63,72.29,222.98), Vector3(-1602,14,195), 36.0],
    ["Residencial Turístico Cancún · Calle 33", Vector3(-1626,10.168,218), Vector3(-1608,14,207), 62.0],
    ["Residencial Turístico Cancún · Galería", Vector3(-1613,10.114,213), Vector3(-1607.5,13.1,201.5), 62.0],
    ["Residencial México · Vista aérea", Vector3(-1626.97,74.43,117.3), Vector3(-1590,16,165), 36.0],
    ["Residencial México · Avenida Ecuador", Vector3(-1573,9.972,132), Vector3(-1590,17,165), 62.0],
    ["Residencial México · Acceso", Vector3(-1581,10.084,144), Vector3(-1591,15,163), 62.0],
    ["Avenida Ecuador · Isleta oeste", Vector3(-1530,68,95), Vector3(-1563.35,14,148.515), 38.0],
    ["Avenida Ecuador · Palmeras", Vector3(-1536,9.1434,154), Vector3(-1554.45,11.5,153.52), 62.0],
    ["Avenida Ecuador · Setos", Vector3(-1537,8.7802,169), Vector3(-1554.45,13,153.52), 62.0],
    ["Basílica Don Bosco · Vista aérea", Vector3(-1910,87,-48), Vector3(-1984,28,-91), 41.0],
    ["Basílica Don Bosco · Fachada", Vector3(-1922,22.61,-57), Vector3(-1972.5,30.8,-81.7), 62.0],
    ["Basílica Don Bosco · Portal", Vector3(-1951,22.606,-76), Vector3(-1969,27.4,-85), 62.0],
    ["Edificio Central · Vista aérea", Vector3(-1962,72,-144), Vector3(-1919,30,-80), 36.0],
    ["Edificio Central · Avenida Central", Vector3(-1937,22.746,-112), Vector3(-1918,28,-80), 62.0],
    ["Edificio Central · Galería", Vector3(-1938,22.63,-59), Vector3(-1924,27.7,-79), 62.0],
    ["Edificio La Granja · Vista aérea", Vector3(-1959,91,-214), Vector3(-1963,27,-141), 40.0],
    ["Edificio La Granja · Avenida Central", Vector3(-1916,22.454,-145), Vector3(-1944,30,-132), 62.0],
    ["Edificio La Granja · Entrada", Vector3(-1927,22.764,-119), Vector3(-1942,25.3,-128), 62.0],
    ["Edificio Saloon · Vista aérea", Vector3(-1955,82,-105), Vector3(-1930,29,-40), 37.0],
    ["Edificio Saloon · Calle Basílica", Vector3(-1965,21.974,-51), Vector3(-1934,29,-42), 62.0],
    ["Edificio Saloon · Detalle", Vector3(-1926,22.66,-62), Vector3(-1925,24.9,-49), 62.0],
    ["Torre BAC · Vista aérea", Vector3(-911.952,173.4942,-322.6118), Vector3(-963.316,69.63,-480.694), 43.0],
    ["Torre BAC · Avenida Balboa", Vector3(-917.5306,8.0679,-456.2423), Vector3(-948.033,17.8513,-465.917), 62.0],
    ["Torre BAC · Autocajero", Vector3(-937.8729,8.4622,-457.807), Vector3(-948.033,9.9434,-465.917), 62.0],
    ["P.H. Roca Mar · Vista aérea", Vector3(-978.2837,135.6255,-348.9272), Vector3(-1028.644,52.16,-452.181), 43.0],
    ["P.H. Roca Mar · Desde la calle", Vector3(-1024.8984,8.8002,-406.9212), Vector3(-1031.036,18.5835,-438.327), 62.0],
    ["P.H. Roca Mar · Acceso", Vector3(-1033.2805,8.8145,-425.5222), Vector3(-1031.036,10.2957,-438.327), 62.0],
    ["PH Colores de Bella Vista · Vista aérea", Vector3(-951.9332,227.7004,-667.7877), Vector3(-1050.065,83.02,-510.744), 43.0],
    ["PH Colores de Bella Vista · Desde la calle", Vector3(-1020.1728,11.3795,-535.6539), Vector3(-1047.83,21.1629,-519.558), 62.0],
    ["PH Colores de Bella Vista · Acceso", Vector3(-1045.8408,11.5511,-532.4049), Vector3(-1047.83,13.0323,-519.558), 62.0],
    ["PH 43 Green View · Vista aérea", Vector3(-1224.9568,216.0837,-501.0387), Vector3(-1101.462,69.67,-470.248), 43.0],
    ["PH 43 Green View · Desde la calle", Vector3(-1091.2625,9.0583,-432.0266), Vector3(-1105.152,18.8416,-460.855), 62.0],
    ["PH 43 Green View · Acceso", Vector3(-1107.0231,9.5128,-447.9904), Vector3(-1105.152,10.9939,-460.855), 62.0],
    ["PH Belle View · Vista aérea", Vector3(-1153.7125,193.9083,-627.4047), Vector3(-1122.646,65.19,-511.463), 43.0],
    ["PH Belle View · Desde la calle", Vector3(-1124.1566,14.5481,-565.3395), Vector3(-1117.317,24.3315,-534.079), 62.0],
    ["PH Belle View · Acceso", Vector3(-1115.3599,13.349,-546.9308), Vector3(-1117.317,14.8302,-534.079), 62.0],
    ["P.H. Bella Vista · Calle 42 · Vista aérea", Vector3(-980.4281,85.6535,-306.6052), Vector3(-1049.752,24.64,-317.585), 43.0],
    ["P.H. Bella Vista · Calle 42 · Desde la calle", Vector3(-1010.4867,8.782,-312.5003), Vector3(-1042.463,16.0522,-313.731), 62.0],
    ["P.H. Bella Vista · Calle 42 · Acceso", Vector3(-1030.5146,8.7868,-308.6089), Vector3(-1042.463,10.2679,-313.731), 62.0],
    ["Le Méridien Panama · Vista aérea", Vector3(-488.3217,223.5931,-428.7457), Vector3(-588.159,93.08,-652.984), 43.0],
    ["Le Méridien Panama · Desde la calle", Vector3(-565.0205,7.4548,-615.3937), Vector3(-584.868,17.2381,-640.495), 62.0],
    ["Le Méridien Panama · Acceso", Vector3(-580.9949,7.639,-628.0854), Vector3(-584.868,9.1202,-640.495), 62.0],
    ["Edificio Vista Marina · Vista aérea", Vector3(-752.0657,223.5831,-431.8419), Vector3(-629.336,93.07,-644.416), 43.0],
    ["Edificio Vista Marina · Desde la calle", Vector3(-606.7614,7.4325,-606.5809), Vector3(-626.212,17.2159,-631.991), 62.0],
    ["Edificio Vista Marina · Acceso", Vector3(-622.5344,7.6193,-619.522), Vector3(-626.212,9.1005,-631.991), 62.0],
    ["BICSA · Vista aérea", Vector3(-118.2282,306.5129,-404.7278), Vector3(-269.762,140.32,-678.102), 43.0],
    ["BICSA · Desde la calle", Vector3(-260.7917,6.2959,-619.5237), Vector3(-272.671,16.0792,-649.237), 62.0],
    ["BICSA · Acceso", Vector3(-272.4914,6.9484,-636.2382), Vector3(-272.671,8.4295,-649.237), 62.0],
    ["Princesa y Condesa del Mar · Vista aérea", Vector3(-487.3728,154.7591,-522.9023), Vector3(-452.31,65.09,-687.86), 43.0],
    ["Princesa y Condesa del Mar · Desde la calle", Vector3(-430.8505,7.084,-642.4485), Vector3(-450.826,16.8674,-667.448), 62.0],
    ["Princesa y Condesa del Mar · Acceso", Vector3(-446.8895,7.14,-655.0583), Vector3(-450.826,8.6212,-667.448), 62.0],
    ["PH Villa del Mar · Vista aérea", Vector3(-590.8952,167.1651,-551.4902), Vector3(-535.126,60.04,-676.75), 43.0],
    ["PH Villa del Mar · Desde la calle", Vector3(-510.1733,7.4351,-633.1807), Vector3(-530.554,17.2185,-657.851), 62.0],
    ["PH Villa del Mar · Acceso", Vector3(-526.4159,7.6609,-645.5272), Vector3(-530.554,9.142,-657.851), 62.0],
    ["Contraloría General de la República · Vista aérea", Vector3(-613.9584,105.3458,-575.0973), Vector3(-672.53,39.47,-635.75), 43.0],
    ["Contraloría General de la República · Desde la calle", Vector3(-661.2949,7.5031,-599.5326), Vector3(-681.233,17.2865,-624.562), 62.0],
    ["Contraloría General de la República · Acceso", Vector3(-677.3151,7.7986,-612.1664), Vector3(-681.233,9.2797,-624.562), 62.0],
    ["Torre Davivienda · Vista aérea", Vector3(-451.9597,145.3449,-568.8757), Vector3(-496.534,52.38,-679.201), 43.0],
    ["Torre Davivienda · Desde la calle", Vector3(-474.0279,7.2625,-641.942), Vector3(-493.853,17.0459,-667.061), 62.0],
    ["Torre Davivienda · Acceso", Vector3(-489.991,7.4871,-654.6479), Vector3(-493.853,8.9683,-667.061), 62.0],
    ["PH Los Delfines · Mar · Vista aérea", Vector3(93.8644,261.1961,-381.4436), Vector3(-14.955,106.74,-650.781), 43.0],
    ["PH Los Delfines · Mar · Desde la calle", Vector3(-28.5227,6.6089,-610.834), Vector3(-21.824,16.3923,-642.125), 62.0],
    ["PH Los Delfines · Mar · Acceso", Vector3(-28.9202,6.5919,-631.2326), Vector3(-21.824,8.0731,-642.125), 62.0],
    ["Edificio Gusromares · Vista aérea", Vector3(-671.8898,73.3408,-665.916), Vector3(-707.787,23.53,-641.703), 43.0],
    ["Edificio Gusromares · Desde la calle", Vector3(-720.1947,7.8485,-599.0969), Vector3(-714.961,15.1187,-630.666), 62.0],
    ["Edificio Gusromares · Acceso", Vector3(-721.542,8.2194,-619.4548), Vector3(-714.961,9.7006,-630.666), 62.0],
    ["PH Waters on the Bay · Vista aérea", Vector3(-241.8716,298.7729,-403.6295), Vector3(-338.459,132.58,-700.895), 43.0],
    ["PH Waters on the Bay · Desde la calle", Vector3(-312.268,7.14,-650.9255), Vector3(-332.484,16.9234,-675.731), 62.0],
    ["PH Waters on the Bay · Acceso", Vector3(-328.4281,7.14,-663.3799), Vector3(-332.484,8.6212,-675.731), 62.0],
    ["PH Los Delfines · Norte · Vista aérea", Vector3(271.3841,261.3656,-740.3983), Vector3(-15.562,106.44,-689.802), 43.0],
    ["PH Los Delfines · Norte · Desde la calle", Vector3(25.4205,3.7799,-677.2846), Vector3(-6.074,13.5633,-682.95), 62.0],
    ["PH Los Delfines · Norte · Acceso", Vector3(5.046,4.938,-676.2161), Vector3(-6.074,6.4191,-682.95), 62.0],
    ["P.H. Parque Urracá · Vista aérea", Vector3(-850.5258,102.3537,-643.2439), Vector3(-793.632,23.07,-652.255), 43.0],
    ["P.H. Parque Urracá · Desde la calle", Vector3(-794.1068,8.5055,-609.3514), Vector3(-792.56,15.7757,-641.314), 62.0],
    ["P.H. Parque Urracá · Acceso", Vector3(-797.8,9.024,-629.4168), Vector3(-792.56,10.5052,-641.314), 62.0],
]
var views: Array = VIEWS.duplicate()
var camera := Camera3D.new()
var caption := Label.new()
var stops := {}
var detail := {}
var members := {}
var coarse := {}
var catalog: Dictionary
var view := 0
var target := Vector3.ZERO
var distance := 1.0
var yaw := 0.0
var pitch := 0.0
var overview_only := false
var refresh := false
var bad := false

func fail(message: String) -> void:
    bad = true
    push_error(message)
    get_tree().quit(1)

func load_glb(record: Dictionary) -> Node3D:
    var path := ROOT + str(record.path)
    if FileAccess.get_sha256(path) != record.sha256:
        fail("Missing or changed GLB " + path)
        return null
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var data := FileAccess.get_file_as_bytes(path)
    # Only terrain and street blocks use gzip. Keep ordinary catalog GLBs
    # directly importable and validate the decoded block before parsing.
    if path.ends_with(".glb.gz"):
        var expected := int(record.get("glbBytes", 0))
        if expected < 20 or expected > 512 * 1024 * 1024:
            fail("Invalid block size " + path)
            return null
        data = data.decompress(expected, FileAccess.COMPRESSION_GZIP)
        var digest := HashingContext.new()
        digest.start(HashingContext.HASH_SHA256)
        digest.update(data)
        if data.size() != expected or digest.finish().hex_encode() != record.get("glbSha256", ""):
            fail("Damaged block " + path)
            return null
    if doc.append_from_buffer(data,ROOT,state) != OK:
        fail("Could not read " + path)
        return null
    var root := doc.generate_scene(state) as Node3D
    if not root: fail("No 3D scene in " + path)
    return root

func setup_map() -> void:
    for file in ["catalog.json", "context.json", "street_views.json"]:
        if not FileAccess.file_exists(ROOT + file):
            fail("Missing scenes/" + file + ". Run npm run godot from the repository root.")
            return
    var data = JSON.parse_string(FileAccess.get_file_as_string(ROOT+"catalog.json"))
    var blocks = JSON.parse_string(FileAccess.get_file_as_string(ROOT+"context.json"))
    if not data is Dictionary or data.get("version") != 1 or not blocks is Array or blocks.is_empty():
        fail("Invalid scene manifests. Rebuild the sample with npm run godot.")
        return
    catalog = data
    for site in catalog.sites: members[site.id] = site
    for block in blocks:
        var geometry := load_glb(block)
        if bad: return
        add_child(geometry)
        geometry.name = "Context_"+str(block.key)
        stops[block.key] = true
    var poses = JSON.parse_string(FileAccess.get_file_as_string(ROOT+"street_views.json"))
    if not poses is Array or poses.is_empty() or poses.size()%3!=0:
        fail("Missing street camera triplets")
        return
    for pose in poses:
        if not pose is Dictionary or not stops.has(pose.get("tile","")):
            fail("Street camera outside exported terrain")
            return
        if not pose.get("eye") is Array or not pose.get("at") is Array or pose.eye.size()!=3 or pose.at.size()!=3:
            fail("Invalid camera coordinates")
            return
        var eye := Vector3(pose.eye[0],pose.eye[1],pose.eye[2])
        var look := Vector3(pose.at[0],pose.at[1],pose.at[2])
        if not eye.is_finite() or not look.is_finite() or eye.distance_to(look)<5:
            fail("Invalid street position")
            return
        views.append([pose.name,eye,look,pose.fov])
    for tile in catalog.tiles:
        if not stops.has(tile.key): continue
        var mesh := load_glb(tile.far)
        if bad: return
        add_child(mesh)
        mesh.name = "Skyline_"+str(tile.key)
        for id in tile.sites:
            var node := mesh.get_node_or_null(NodePath(id)) as Node3D
            var site: Dictionary = members[id]
            if not node or node.position.distance_to(Vector3(site.x,site.groundM,site.z)) > .01:
                fail("Incorrect tile member " + id)
                return
            coarse[id] = node
    if coarse.is_empty(): fail("Missing tile members")

func setup_light() -> void:
    var environment := Environment.new()
    environment.background_mode = Environment.BG_COLOR
    environment.background_color = Color("c4e1ea")
    environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    environment.ambient_light_color = Color("ebf5fa")
    environment.ambient_light_energy = .76
    environment.fog_enabled = true
    environment.fog_light_color = Color("c4e1ea")
    environment.fog_density = .00035
    var sky := WorldEnvironment.new()
    sky.environment = environment
    add_child(sky)
    var sun := DirectionalLight3D.new()
    add_child(sun)
    sun.rotation_degrees = Vector3(-47,43,0)
    sun.light_energy = 1.28
    sun.light_color = Color("fff2db")
    sun.shadow_enabled = true
    sun.directional_shadow_max_distance = 950
    var plane := PlaneMesh.new()
    plane.size = Vector2(2000,2000)
    var material := StandardMaterial3D.new()
    material.albedo_color = Color("539da9")
    plane.material = material
    for key in stops:
        var cells: PackedStringArray = str(key).split("_")
        var sea := MeshInstance3D.new()
        sea.mesh = plane
        sea.position = Vector3((int(cells[0])+.5)*2000,-1.4,(int(cells[1])+.5)*2000)
        sea.name = "IllustrativeSea_"+str(key)
        add_child(sea)
    camera.near = .24
    camera.far = 8000
    add_child(camera)
    camera.current = true

func setup_labels() -> void:
    var hud := CanvasLayer.new()
    add_child(hud)
    var panel := PanelContainer.new()
    panel.position = Vector2(20,16)
    var style := StyleBoxFlat.new()
    style.bg_color = Color("10333ef0")
    style.set_corner_radius_all(6)
    style.content_margin_left = 15
    style.content_margin_right = 15
    style.content_margin_top = 10
    style.content_margin_bottom = 10
    panel.add_theme_stylebox_override("panel",style)
    hud.add_child(panel)
    panel.add_child(caption)
    caption.add_theme_font_size_override("font_size",17)
    caption.add_theme_color_override("font_color",Color("ecfcf8"))
    var credit := Label.new()
    hud.add_child(credit)
    credit.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
    credit.position = Vector2(22,752)
    credit.add_theme_font_size_override("font_size",14)
    credit.add_theme_color_override("font_shadow_color",Color.BLACK)
    credit.add_theme_constant_override("shadow_outline_size",4)
    credit.text = "© OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright\nEstimated elevations · Copernicus GLO-30 · Full credits in scenes/credits.json"

func choose(i: int) -> void:
    view = posmod(i,views.size())
    var start: Vector3 = views[view][1]
    target = views[view][2]
    var delta := start-target
    distance = delta.length()
    pitch = asin(delta.y/distance)
    yaw = atan2(delta.x,delta.z)
    camera.fov = views[view][3]
    frame()

func frame() -> void:
    var r := distance*cos(pitch)
    camera.position = target+Vector3(r*sin(yaw),distance*sin(pitch),r*cos(yaw))
    camera.look_at(target,Vector3.UP)
    caption.text = "OPEN PTY   /   " + str(views[view][0]) + ("   ·   Overview" if overview_only else "") + "\n← →  View      End  Streets      Drag  Orbit      Right drag  Pan      Wheel  Zoom      Space  Detail"
    refresh = true

func install(id: String) -> void:
    var site: Dictionary = members[id]
    var root := load_glb(site.near)
    if bad: return
    root.position = Vector3(site.x,site.groundM,site.z)
    root.name = "Detail_"+id
    add_child(root)
    detail[id] = root
    coarse[id].visible = false

# Load one full-detail landmark per frame. Retain the current level
# briefly across the distance threshold to avoid repeated swaps.
func update_detail() -> void:
    var first := ""
    var nearest := INF
    for id in coarse:
        var d := camera.position.distance_to(coarse[id].global_position)
        if detail.has(id):
            if overview_only or d>780:
                detail[id].queue_free()
                detail.erase(id)
                coarse[id].visible = true
        elif not overview_only and d<700 and d<nearest:
            nearest = d
            first = id
    refresh = not first.is_empty()
    if refresh: install(first)

func verify() -> void:
    for i in views.size():
        choose(i)
        if camera.position.distance_to(views[i][1])>.01:
            fail("Camera pose failed")
            return
    for id in coarse:
        install(id)
        if bad: return
        if detail[id].position.distance_to(coarse[id].position)>.01 or coarse[id].visible:
            fail("Detail swap failed for " + id)
            return
    overview_only = true
    update_detail()
    if not detail.is_empty() or coarse.values().any(func(n): return not n.visible):
        fail("Overview restore failed")
        return
    print("Verified ",stops.size()," terrain blocks, ",coarse.size()," detail swaps and ",views.size()," camera poses")
    get_tree().quit(0)

func _ready() -> void:
    Engine.max_fps = 60
    setup_map()
    if bad: return
    setup_light()
    setup_labels()
    choose(0)
    if "--verify" in OS.get_cmdline_user_args(): verify()

func _process(_delta: float) -> void:
    if refresh and not bad: update_detail()

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_LEFT: choose(view-1)
            KEY_RIGHT: choose(view+1)
            KEY_HOME: choose(0)
            KEY_END: choose(VIEWS.size())
            KEY_SPACE:
                overview_only = not overview_only
                frame()
    elif event is InputEventMouseButton and event.pressed:
        if event.button_index==MOUSE_BUTTON_WHEEL_UP: distance = max(3,distance*.85)
        elif event.button_index==MOUSE_BUTTON_WHEEL_DOWN: distance = min(2600,distance/.85)
        frame()
    elif event is InputEventMouseMotion:
        if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
            yaw -= event.relative.x*.005
            # Keep the full upward angle of the pavement views on first drag.
            var low := -.14*PI if view>=VIEWS.size() else -.18
            pitch = clamp(pitch+event.relative.y*.005,low,1.45)
            frame()
        elif event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
            var pan := Vector3(-event.relative.x,0,-event.relative.y).rotated(Vector3.UP,yaw)
            target += pan*(distance/820.)
            frame()
