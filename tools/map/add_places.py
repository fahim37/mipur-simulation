"""Puts the known places of Airport Road that OpenStreetMap or the cantonment rule left out into assets/map/dhaka.dhk: houses, their drives and forecourts; changes a few houses that stand there.
    python tools/map/add_places.py [dhaka.dhk]      after every tools/map/join_map.py; a second run changes nothing
What stands ON them (shells, boards, gates) is src/world/bishwa_places.js. x z in metres as in docs/DESIGN.md. Only public places: nothing of the military ground beside the road."""
import json, math, os, struct, sys, numpy as np, shapely
from shapely.geometry import Polygon, LineString, MultiPolygon, Point, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from dhk import write_dhk
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'assets', 'map', 'dhaka.dhk'); CH = 256
# ---- new houses: outline, floors, type (see build.js kinds()), walls that are a front (index of the first corner)
HOUSES = [
    dict(ring=[(4098.6, -1409.3), (4199.5, -1410.5), (4200.3, -1334.6), (4168.7, -1334.2), (4168.3, -1372.1), (4159, -1366.9), (4149.7, -1364.3), (4139.8, -1366.2), (4129.2, -1373.4), (4129.6, -1333.7), (4099.5, -1333.3)], lv=11, ty='tower:0:2850c8'),
    dict(ring=[(4176, -1419), (4179, -1509), (4224, -1508), (4221, -1417)], lv=5, ty='hospital:0:d9cfba')]
# ---- houses that stand there: [x, z, floors, type]
CHANGE = [[2178.7, 5554, 5, 'tower:1:e4e0d6'], [2205, 5562.1, 3, 'comm'], [-1969, 1135.4, 2, 'comm'], [-1951.6, 1103.3, 2, 'comm'], [4080, -1012, 7, 'tower:0:6a6458'], [4259, -999, 1, 'house:4:e4d6b4'], [3277.7, 1229.5, 1, 'house:4:a5533f'], [3581, 869, 1, 'house:0:d9d2c0'],
    [2238, 6172.4, 9, 'tower:1:c3c5c2'], [2283.6, 6214.1, 22, 'tower:2:c3c5c2'], [2288.8, 6223.6, 20, 'tower:0:5f93b8'],
    [2636.5, 6374.7, 8, 'tower:1:e2c8b8'], [2638.8, 6353.1, 2, 'tower:1:e2c8b8'],
    [1101.3, 3178, 20, 'tower:0:3a444c'], [1081.9, 3131.3, 4, 'tower:1:c9c4b6'], [542, 3440.6, 4, 'tower:0:3a3330'], [38.9, 3481.5, 6, 'tower:1:b8b2a4'],
    [-687.3, 354.1, 12, 'tower:1:d9cba8'], [-2025.7, 1059.6, 3, 'tower:1:e2d3b2'], [-2025.4, 1096.1, 1, 'tower:1:e2d3b2']]
GONE = [[2374.3, 5268.3], [2398.6, 5309.6], [3314.7, 3765.2], [-232.8, -524.5], [-317.6, 8.8], [-309.3, -24.6], [-353.2, -2.6], [-281.7, -40.8], [-2337.8, 1522.0], [-1998.1, 1145.6], [-2009.2, 1138.3], [-1991.2, 1137.8], [-2002.2, 1154.4], [1291.1, 4178.8], [74.3, 3470.4], [1892.9, 4800.3], [2611.6, 6347.8],  # houses that city_places.js builds itself: planetarium, pavilion in the hotel's court
    [1892.9, 4781.0], [1863.0, 4763.9], [1919.9, 4760.6], [1929.7, 4782.0], [1853.9, 4786.2], [1854.5, 4731.0], [2601.9, 6305.8], [2613.7, 6302.5], [2589.6, 6309.3], [2624.8, 6299.4], [2573.5, 6313.8], [2643.7, 6292.3], [2558.7, 6318.0],
    [2610.9, 6409.1], [2560.0, 6366.6], [2564.3, 6378.5], [2555.9, 6355.0], [2568.5, 6390.4], [2552.7, 6346.2], [2573.8, 6405.0], [2615.3, 6420.8], [2590.6, 6418.0]]  # fillers that stand where there is a garden
GONE += [[2555, 5918.2], [2550.2, 5911.4]]; CHANGE += [[2567, 5940, 2, 'comm'], [2638.4, 6202.2, 15, 'tower:0:3a444c'], [2449.9, 6355.7, 12, 'tower:0:5f93b8'], [2711.6, 6109, 4, 'comm']]  # vegetable market and towers of Karwan Bazar
CHANGE += [[x, z, 20, 'tower:0:2c5f93'] for x, z in ((3738.2, 1481.5), (3763, 1483.4), (3725.5, 1479.1), (3776.3, 1484.7))] + [[4833.1, 3763.5, 5, 'comm:-1:dcc3ad'], [4792, 1614.3, 7, 'tower:0:9fb4bd'], [3814.6, 1518.2, 5, 'comm:-1:d9cdb8'], [4228.9, 3429.4, 3, 'hospital:0:d9cfba']]  # blue tower in Banani, shop house at the lake, pink market, Banani market, chest hospital
HOUSES.append(dict(ring=[(4834 + u * .97 - v * .24, 3766 + u * .24 + v * .97) for u, v in ((-22, -20), (-2.5, -20), (-2.5, -13), (2.5, -13), (2.5, -20), (22, -20), (22, 20), (2.5, 20), (2.5, 13), (-2.5, 13), (-2.5, 20), (-22, 20))], lv=16, ty='tower:1:dcc3ad'))  # the two towers on the podium
CHANGE += [[1605.1, 8225, 1, 'comm:-1:e6e3d8'], [1463.1, 8220.7, 1, 'comm:-1:e6e3d8'], [1569.9, 8102.1, 1, 'comm:-1:e6e3d8'], [1490.9, 8208.7, 1, 'comm:-1:e6e3d8'], [1577, 8164.1, 1, 'comm:-1:e6e3d8'], [601.8, 3204.3, 14, 'tower:0:e8ebe9'], [301.1, 3103.4, 3, 'comm:-1:e6e4dc'], [-420.3, -1397.5, 4, 'comm:-1:d3c19a'], [4702.8, 1229.1, 4, 'comm:-1:d6d2c6']]  # the old triangular market, round office house, science museum, picture house, market at Gulshan 2
CHANGE += [[5839.7, -585.1, 7, 'tower:0:8fb0bd'], [2148.8, 5446, 6, 'comm:-1:c9a45a'], [2126.9, 5414.8, 5, 'comm:-1:9fb2aa']]; GONE += [[2910, 3713]]  # telephone house, Farmgate's markets; a hut under the flyover at Mohakhali
CHANGE += [[x, z, 0, None] for x, z in GONE]  # the domed mall at Karwan Bazar and its tower (city_places.js)
# ---- ground: (kind, shape). Later ones lie on top of earlier ones, all on top of the grass
def lane(p, w): return LineString(p).buffer(w / 2, join_style=1, cap_style=2)
DRIVE = [(4246, -1118), (4248, -1128), (4243, -1152), (4229, -1193), (4216, -1225), (4204, -1250), (4191, -1272), (4176, -1283)]
GROUND = [
    ('lot', box(4092, -1332.5, 4207, -1290)), ('lot', box(4204, -1395, 4236, -1296)), ('grass', box(4094, -1330.5, 4133, -1291)), ('grass', box(4175, -1311, 4200, -1290)), ('grass', box(4224.5, -1395, 4236, -1296)), ('walk', box(4096.5, -1413, 4202.5, -1331)), ('walk', box(4094, -1331, 4134, -1322)),
    ('lane', unary_union([lane(DRIVE, 7), lane([(4191, -1272), (4214, -1284), (4221, -1300), (4221, -1413), (4085, -1413), (4085, -1322), (4108, -1300), (4138, -1290), (4176, -1283)], 6), lane([(4138, -1292), (4138, -1330), (4170, -1330), (4170, -1283)], 6.5)]))]
DRY = [box(2160, 6218, 2282, 6256)]  # water of the map data that is not there: the green bed with palms before the domed mall
# the parliament's grounds (city_places.js: sangsad, plazas, brick houses): drives, the clipped lawn before the plaza, tree rows as in the map data
PLAZA = Polygon([(930, 5050), (1097, 5040), (1108, 5150), (939, 5161)])
GROUND += [('pitch', Polygon([(933, 5203), (1124, 5191), (1132, 5311), (939, 5322)])), ('lane', unary_union([lane([(640, 5091), (779, 5083), (902.7, 5071.4), (912.6, 5195.6), (924, 5337)], 7), lane([(912.6, 5195.6), (961.7, 5190.9), (1090, 5178.6), (1131.8, 5174.6)], 7), lane([(1486, 5018.5), (1279.3, 5036.9), (1119.2, 5051.2), (1131.8, 5174.6), (1143, 5324)], 7)])),
    ('path', PLAZA), ('path', Polygon([(953, 4777), (1037, 4771), (1043, 4851), (958, 4857)])), ('path', unary_union([lane([(922, 5088), (930, 5180)], 4), lane([(1109, 5072), (1120, 5166)], 4)])), ('lane', unary_union([lane([(640, 4706), (827, 4864.7), (836, 4868.5), (949.5, 4858.9), (943, 4779.2), (1037.6, 4770.9), (1044.4, 4841.9), (1138, 4833), (1262, 4693)], 5), lane([(985, 4684), (991, 4775)], 14)]))]
# hotel at the fountain of Karwan Bazar: garden with palms round it, the drive from the fountain to the porch
_hd = unary_union([lane([(2628.9, 6279.2), (2632.1, 6287.8), (2638.4, 6304.4), (2554.3, 6336.3), (2547.6, 6317.0), (2544.4, 6308.2)], 6), lane([(2554.3, 6336.3), (2541, 6341.7), (2542.0, 6350.6), (2562.2, 6405.9), (2550.6, 6409.9)], 6)])
_hg = Polygon([(2549, 6312), (2626, 6286), (2634, 6303), (2681, 6298), (2706, 6361), (2694, 6368), (2700, 6384), (2672, 6420), (2640, 6440), (2606, 6426), (2566, 6416), (2546, 6352), (2543, 6338)])
_hw = Polygon([(2563, 6340), (2588, 6407), (2693, 6367), (2706, 6362), (2682, 6297), (2620, 6320)]).buffer(1.5, join_style=2)
GROUND += [('grass', _hg.difference(_hw.union(_hd.buffer(.7)))), ('walk', _hw), ('path', unary_union([lane([(2640, 6386), (2646, 6402)], 3), Polygon([(2624, 6406), (2652, 6396), (2667, 6420), (2640, 6441), (2628, 6436)])])), ('lane', _hd)]
# planetarium at Bijoy Sarani: brown paving round the halls and before the dome, beds of grass in it as in the map data, a drive to the street
NOVO = Polygon([(1851.8, 4759.2), (1852.4, 4781.5), (1849, 4786), (1854.4, 4812.5), (1859.5, 4816.1), (1870, 4816), (1860.7, 4831.5), (1871.1, 4840.3), (1919.5, 4837.8), (1928.4, 4828.7), (1917, 4814), (1928.1, 4812.2), (1932.7, 4808.5), (1935, 4782), (1930.8, 4777), (1930, 4754.9)])
_fore = unary_union([Point(1890.5, 4757).buffer(41).intersection(box(1840, 4712, 1945, 4775)), NOVO.buffer(6), box(1885, 4700, 1896, 4725)])
_beds = [Polygon(p) for p in ([(1912.4, 4741.3), (1915.1, 4742.5), (1914.0, 4744.9), (1911.3, 4743.7)], [(1919.1, 4728.3), (1914.2, 4735.5), (1918.7, 4738.6), (1923.7, 4731.4)], [(1897.7, 4738.5), (1907.3, 4739.2), (1906.9, 4743.6), (1897.3, 4742.8)], [(1879.2, 4741.0), (1889.6, 4738.1), (1890.9, 4742.7), (1880.5, 4745.6)], [(1861.8, 4734.2), (1866.2, 4731.1), (1871.9, 4739.1), (1867.6, 4742.2)])]
GROUND += [('path', _fore)] + [('grass', b) for b in _beds]
def rect(X, Z, yaw, cx, cz, w, d): c, s = math.cos(yaw), math.sin(yaw); return Polygon([(X + a * c + b * s, Z - a * s + b * c) for a, b in ((cx - w, cz - d), (cx + w, cz - d), (cx + w, cz + d), (cx - w, cz + d))])
_sw = lambda *a: rect(-336.5, -26.1, .519, *a); _ht = lambda *a: rect(2636.5, 6374.7, .3641, *a)
GROUND += [('walk', _sw(12, 10, 52, 40)), ('grass', _sw(35, 10, 9, 34)), *[('water', _sw(*a)) for a in ((0, 0, 12.5, 25), (-3.3, 37.7, 10.8, 7.5), (55.4, 14.9, 7.2, 12.8))], ('water', _ht(-13.5, 41, 6.5, 7)), ('water', _ht(1, 37.5, 6, 3.5)),  # pools one can swim in
    ('walk', rect(-232.8, -524.5, .2257, 4, 0, 46, 46)), ('grass', box(-2420, 1470, -2256, 1572)), ('path', box(-2342, 1440, -2333.5, 1504)), ('path', Polygon([(-2003, 1144), (-1992, 1150), (-1966, 1112), (-1972, 1070), (-2004, 1072), (-2006, 1086), (-2006, 1106)]))]
_tm = lambda *a: rect(3314.7, 3765.2, .3699, *a)
GROUND += [('lane', _tm(60, 12, 28, 66)), ('lane', _tm(9, 34.5, 21, 25)), ('lane', _tm(-33, 12, 7, 60)), ('walk', _tm(-26, 12, 1.4, 61)), ('path', Polygon([(2394, 5255), (2434, 5251), (2437, 5275), (2396, 5279)])), ('walk', Polygon([(2349, 5257), (2396, 5253), (2398, 5278), (2351, 5281)]))]  # yard of the bus terminal, forecourt of the old church
# the highest court (four wings round a yard, model `court`), the terrace of the glass tower in the old race course, the island with the two birds
_ct = lambda *P: Polygon([(3540.3 + a * -.1510 + b * .9885, 8390.2 - a * .9885 + b * -.1510) for a, b in P])
HOUSES += [dict(ring=r, lv=3, ty='flat:0:e9ece8') for r in ([(3508.7, 8336.6), (3530.8, 8328.1), (3549.8, 8452.3), (3529.1, 8450.6), (3526.1, 8433.7), (3511.5, 8356.5)], [(3449.6, 8346.4), (3508.6, 8336.7), (3511.4, 8356.5), (3448.6, 8366.8)], [(3449.2, 8446.3), (3526, 8433.8), (3529, 8450.6), (3476.8, 8459.3), (3463, 8471), (3446, 8468.5), (3441.4, 8450.3)], [(3425, 8354), (3434, 8341.5), (3449.5, 8346.5), (3448.5, 8366.9), (3437.5, 8373), (3449.1, 8446.2), (3441.3, 8450.2), (3432.8, 8452.2)])]
GROUND += [('walk', _ct((-14, 0), (14, 0), (14, 21), (-14, 21))), ('walk', _ct((-3, 21), (3, 21), (3, 31), (-3, 31))), ('walk', Point(3578, 8384).buffer(10.5)), ('walk', Polygon([(2993.1, 7996.4), (3023.2, 8156.8), (3061.5, 8149.6), (3031.5, 7989.3)])), ('grass', Point(3218, 8738).buffer(11))]
DRY.append(box(3562, 8366, 3596, 8402))
# the stadium in Banani (model `stad`), the brick mosque at Mohakhali, the hospital at the lake
_so = lambda w, l, e=0: Polygon([(3614.9 + a * .98824 - b * .1529, 146.9 + a * .1529 + b * .98824) for a, b in [(-w, -62), (-w, 62), *[(-math.cos(i * math.pi / 14) * w, 62 + math.sin(i * math.pi / 14) * (l - 62)) for i in range(1, 14)], (w, 62), (w, -62), *[(math.cos(i * math.pi / 14) * w, -62 - math.sin(i * math.pi / 14) * (l - 62)) for i in range(1, 14)]]])
CHANGE += [[4672.7, 1860, 3, 'flat:0:e9e8e2'], [3785.1, 1573.5, 7, 'flat:0:b9bab5'], [4807.5, 3386.3, 8, 'flat:0:cfcabc'], [2054.1, 5261.7, 5, 'comm:-1:e4e5e0']]  # mosques of Gulshan and Banani, farm office
CHANGE += [[2713.9, 6196.2, 10, 'tower:1:c3beb2'], [2574.8, 6237.7, 9, 'tower:1:cfc0a0'], [2374.2, 6241.4, 18, 'tower:2:b9c4c8']]  # trade building and its neighbours at Karwan Bazar
CHANGE += [[4782.3, 3018.1, 3, 'comm:-1:d8d4c6'], [4852.9, 2989.8, 4, 'comm:-1:e2d8c2'], [4216.1, 2999.4, 20, 'tower:1:a3a59e'], [2853.6, 3153.7, 7, 'tower:1:dfe4e6']]
HOUSES.append(dict(ring=[(2836 + u * .907 + v * .42, 3150 - u * .42 + v * .907) for u, v in ((-13, -17), (13, -17), (13, 17), (-13, 17))], lv=14, ty='tower:1:dcd8cc'))  # tower on the shopping house at Mohakhali
CHANGE += [[4112.8, 2893.4, 3, 'flat:0:a8604a'], [4775.8, 232.2, 7, 'tower:1:c79a84']]
GROUND += [('walk', unary_union([_so(72, 109), rect(3614.9, 146.9, -.1535, -78, 0, 8, 38)])), ('pitch', _so(54.5, 92.5))]
# ---- 27 Dec, evening (CITY): campus at Badda, university at Bashundhara, bank tower at Mirpur 2, hospital with the bridge, national theatre, brick university (tools/landmarks/city.py)
HOUSES.append(dict(ring=[(5662 + x, 3718 + z) for x, z in ((-54, -48), (54, -48), (54, 50), (14, 50), (14, -8), (-14, -8), (-14, 50), (-54, 50))], lv=13, ty='tower:1:cfccc4'))
CHANGE += [[5845.4, -911.1, 8, 'tower:1:c9a374'], [-782.4, 481, 21, 'tower:0:3c464c'], [1315.8, 5963.7, 15, 'tower:0:5f93b8'], [3814.9, 8058.4, 5, 'comm:-1:e6dcc4']]
CHANGE += [[x, z, lv, 'tower:1:a8523f'] for x, z, lv in ((5792.9, 4255.2, 8), (5806.2, 4212, 9), (5824, 4261, 8), (5757.9, 4236.2, 8), (5839.3, 4229, 9), (5773.7, 4196.1, 9), (5772.7, 4218.7, 8))]
CHANGE += [[2218.9, 8642.3, 3, 'flat:0:e8dabb'], [2221, 8551.2, 3, 'flat:0:e8dabb'], [2306.1, 8602.8, 3, 'flat:0:e8dabb'], [3942.6, 4088.4, 40, 'tower:0:7fa3b5'], [3892.3, 4096.4, 24, 'tower:0:9fb8bf']]  # the old hall with two yards; glass towers at Tejgaon
GROUND += [('walk', rect(5662, 3718, 0, 0, 36, 14, 28)), ('grass', rect(5662, 3718, 0, -33, 59, 18, 6)), ('grass', rect(5662, 3718, 0, 33, 59, 18, 6))]
AWAY = unary_union([g for _, g in GROUND] + [PLAZA, _ct((-64, 0), (64, 0), (64, 17), (16, 27), (12, 50), (-12, 50), (-16, 27), (-64, 17)), Point(3218, 8738).buffer(19), Point(3578, 8384).buffer(24)]).buffer(1.5)  # no trees here
# the hotel's garden: lawns between the drives that are there, a terrace, a service drive round the back; `garden` runs when the map is read, as it needs the drives
HPLOT = Polygon([(3981, -1096), (4056, -1092), (4066, -1092), (4107, -1088.5), (4123.5, -1063), (4127, -1055), (4133, -1041), (4143, -1018), (4147, -1009), (4141.5, -985), (4106.5, -961), (4100, -939), (4031.5, -936.5), (3980, -1052)])
HHOUSE = Polygon([(4027.2, -1005.4), (4054.0, -998.3), (4062.3, -983.2), (4079.0, -978.0), (4095.5, -986.5), (4100.5, -1000.0), (4140.5, -1020.5), (4138.2, -1024.5), (4141.3, -1035.9), (4131.4, -1039.2), (4092.6, -1020.5), (4075.3, -1026.4), (4058.9, -1017.9), (4033.6, -1025.3), (4021.8, -1019.5)])
SERVICE = lane([(4150, -1018), (4142, -1007), (4108, -988), (4097, -973), (4080, -966), (4058, -971), (4046, -988), (4020, -996), (4012, -1010), (4014, -1039)], 5.2)
def garden(lanes):
    d = unary_union([lanes, SERVICE]); court = unary_union([Point(4063.5, -1044.4).buffer(13.5), box(4056, -1034, 4090, -1018)]); terr = unary_union([HHOUSE.buffer(3.2, join_style=2), box(4074, -972, 4084, -962), box(4070, -958, 4088, -950)]); path = unary_union([lane([(4079, -964), (4079, -940)], 2.6), lane([(4040, -947), (4098, -947)], 2.6)])
    lawn = HPLOT.difference(unary_union([d.buffer(.7), terr, path, court])); return [('grass', Polygon([(4032, -933), (4100, -935.5), (4103, -925), (4080, -885), (4064, -874), (4058, -872)])), ('grass', lawn), ('walk', terr.intersection(HPLOT).difference(d)), ('path', path.intersection(HPLOT).difference(unary_union([d.buffer(.7), terr]))), ('lane', SERVICE)]
TREES = [(4006, -1071, 9), (4022, -1071.5, 8), (4048, -1071, 8.5), (4092, -1072, 9), (4103, -1069, 8), (4004, -1053, 10), (4030, -1038.6, 7), (4100, -1052, 8), (4004, -1022, 10), (4005, -1000, 9), (4022, -985, 9.5), (4034, -962, 10), (4041, -941, 9), (4058, -942, 8.5), (4068, -953, 8), (4092, -954, 8), (4096, -942, 9), (4116, -975, 9), (4131, -983, 8.5), (4050, -958, 9), (4052, -915, 10), (4075, -921, 9), (4066, -892, 9.5), (4090, -912, 8.5)]
def row(p, step, h, off=0.):
    l = LineString(p); o = []; n = int(l.length / step)
    for i in range(n + 1): q = l.interpolate(min(l.length, i * step + off)); k = (int(q.x) * 7 + int(q.y) * 13) % 10; o.append((q.x + (k - 5) * .14, q.y + (k % 4 - 2) * .2, h * (.88 + k * .026)))
    return o
TREES += [t for r, s, h in (([(880, 5322), (865, 5101)], 9.5, 9.5), ([(1152.5, 5078), (1172, 5315)], 9.5, 9.5), ([(460, 5126), (640, 5112), (862, 5094)], 10, 10), ([(1172, 5314), (1498, 5306), (1480, 5040), (1154, 5071)], 11, 10), ([(1051, 4838.5), (1136, 4829)], 9, 8), ([(1147, 4819), (1258, 4691)], 9, 9), ([(946, 4866.5), (836, 4876)], 9, 8.5), ([(824, 4869), (644, 4721)], 9, 9), ([(834, 4857), (934, 4848), (918, 4692)], 10, 8.5), ([(1057, 4830), (1042, 4682)], 10, 8.5), ([(662, 4716), (832, 4852)], 10, 9), ([(910, 5078), (920, 5190)], 11, 6.5), ([(1125, 5062), (1137, 5172)], 11, 6.5), ([(1160, 4990), (1210, 4985), (1262, 4975), (1256, 4910)], 9, 11), ([(1262, 4864), (1330, 4850), (1370, 4790), (1372, 4742)], 9, 11), ([(1165, 5038), (1270, 5028)], 9, 10), ([(780, 5046), (900, 5036)], 9, 11), ([(770, 4972), (775, 5030)], 9, 11), ([(724, 4938), (764, 4966)], 8, 10), ([(676, 4898), (722, 4932)], 8, 10), ([(632, 4858), (674, 4892)], 8, 10), ([(1172, 5012), (1262, 5004)], 10, 9), ([(1290, 4870), (1390, 4860), (1392, 4760)], 10, 10)) for t in row(r, s, h)]
TREES = [(x, z, h + (200 if 860 < x < 1180 and 5060 < z < 5330 else 100 if (int(x) * 3 + int(z)) % 5 < 2 else 0)) if 600 < x < 1500 and 4680 < z < 5330 and h > 7 else (x, z, h) for x, z, h in TREES]  # kinds as in dhaka_green.js: mahogany along the drives, rain trees between the others
TREES += [t for r, s, h in (([(2550, 6316), (2560, 6331), (2624, 6307)], 12, 8), ([(2536, 6349), (2556, 6404)], 11, 9), ([(2660, 6420), (2690, 6392)], 10, 8), ([(1950, 4735), (1965, 4716), (2040, 4737)], 13, 9), ([(1815, 4697), (1842, 4699)], 13, 9)) for t in row(r, s, h)]
def spot(x, z, yaw, x0, x1, z0, z1): c, s = math.cos(yaw), math.sin(yaw); return Polygon([(x + a * c + b * s, z - a * s + b * c) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
# office and hospital campuses round Agargaon: what the map data leaves as bare ground is lawn there, with old trees; a paved strip stays round every house
GREEN = [box(440, 3372, 722, 3500), box(520, 3160, 760, 3345), box(225, 3035, 470, 3172), box(62, 3426, 146, 3545), box(600, 2885, 885, 3012), box(150, 3490, 420, 3800), box(110, 4085, 370, 4300), box(990, 3165, 1080, 3230), box(1050, 3085, 1135, 3205), box(800, 3180, 1000, 3345), box(560, 3500, 700, 3640)]
GATES = [box(4095, -1126, 4283.2, -1112), spot(5137, -1597, .8, -4.5, 14.9, 11, 17.5), Point(3543, 875.4).buffer(4.3), box(2958, 3160, 2976, 3176), box(3606, 2862, 3616, 2876)]  # openings in the walls: hospital gate with its row of shops and the view over the lake (the low road fence stays), footpath over the rails and the mosque, graveyard
VIEW = Polygon([(4100, -1105), (4238, -1105), (4246, -1160), (4225, -1290), (4085, -1290)])  # from the road one sees the hospital over the water: no trees in between

raw = open(F, 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); T = dict(f32='f4', u32='u4', i16='i2', u8='u1', i8='i1', u16='u2')
A = {k: np.frombuffer(raw, T[a['t']], a['n'], 8 + n + a['o']).copy() for k, a in H['arrays'].items()}; meta = {k: v for k, v in H.items() if k != 'arrays'}
if meta.get('places') == 1: print('already there'); sys.exit()
meta['places'] = 1
slot = lambda cx, cz: int(A['cMap'][(cz - meta['cz0']) * meta['nx'] + cx - meta['cx0']])
def ty(t):
    if t not in meta['btypes']: meta['btypes'].append(t); assert len(meta['btypes']) < 256
    return meta['btypes'].index(t)
bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; S = A['bStart'].astype(int); own = {}
for h in HOUSES:
    p = np.array(h['ring'], float); q = Polygon(p); 
    if not shapely.LinearRing(p).is_ccw: p = p[::-1]
    c = q.centroid; cx, cz = int(c.x // CH), int(c.y // CH); own.setdefault(slot(cx, cz), []).append((p - (cx * CH, cz * CH), h))
# which way round do the rings of the map run?
a0 = A['bXZ'][:bO[1] * 2].reshape(-1, 2) / 32.; CCW = bool(shapely.LinearRing(a0).is_ccw)
bn, blv, bty, bsh, bxz, bro = [], [], [], [], [], []; add = np.zeros(len(S), int); last = 0
for k in sorted(own):
    e = S[k + 1]
    for arr, name, m in ((bn, 'bN', 0), (blv, 'bLv', 0), (bty, 'bTy', 0), (bsh, 'bShop', 0)): arr.append(A[name][last:e])
    bxz.append(A['bXZ'][bO[last] * 2:bO[e] * 2]); bro.append(A['bRole'][bO[last]:bO[e]]); last = e
    for p, h in own[k]:
        if not CCW: p = p[::-1]
        bn.append([len(p)]); blv.append([h['lv']]); bty.append([ty(h['ty'])]); bsh.append([0]); bxz.append(np.round(p * 32).astype(np.int16).ravel()); d = np.roll(p, -1, 0) - p; nz = -d[:, 0] if CCW else d[:, 0]; bro.append(np.ones(len(p), np.uint8)); add[k + 1:] += 1  # every side open: windows all round, no shop boards
for arr, name in ((bn, 'bN'), (blv, 'bLv'), (bty, 'bTy'), (bsh, 'bShop')): arr.append(A[name][last:]); A[name] = np.concatenate(arr).astype(np.uint8)
bxz.append(A['bXZ'][bO[last] * 2:]); bro.append(A['bRole'][bO[last]:]); A['bXZ'] = np.concatenate(bxz).astype(np.int16); A['bRole'] = np.concatenate(bro).astype(np.uint8); A['bStart'] = (S + add).astype(np.uint32)
bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; S = A['bStart'].astype(int)
gone = []
for x, z, lv, t in CHANGE:
    best = (9, -1)
    for cx in range(int(x // CH) - 1, int(x // CH) + 2):
        for cz in range(int(z // CH) - 1, int(z // CH) + 2):
            k = slot(cx, cz)
            if k < 0: continue
            for b in range(S[k], S[k + 1]): m = Polygon(A['bXZ'][bO[b] * 2:bO[b + 1] * 2].reshape(-1, 2) / 32. + (cx * CH, cz * CH)).centroid; best = min(best, (m.distance(Point(x, z)), b))
    if t is None and best[0] > 5: print('already gone', x, z); continue  # it gave way to a broader road
    assert best[1] >= 0, (x, z); b = best[1]
    if t is None: gone.append(b); print('taken out', x, z, 'off by', round(best[0], 1)); continue
    print('changed', x, z, meta['btypes'][A['bTy'][b]], A['bLv'][b], '->', t, lv, 'off by', round(best[0], 1)); A['bLv'][b] = lv; A['bTy'][b] = ty(t); A['bShop'][b] = 0
if gone:
    k = np.ones(len(A['bN']), bool); k[gone] = False; kv = np.repeat(k, A['bN'].astype(int)); A['bXZ'] = A['bXZ'].reshape(-1, 2)[kv].ravel(); A['bRole'] = A['bRole'][kv]; A['bStart'] = (S - np.array([sum(1 for g in gone if g < s) for s in S])).astype(np.uint32)
    for name in ('bN', 'bLv', 'bTy', 'bShop'): A[name] = A[name][k]
# ---- ground: cut out of what lies there, square by square
GK = meta['ground']; done = []; top = None; _p = []
_g, _r, _l, _x = A['gStart'].astype(int), np.r_[0, np.cumsum(A['gRings'].astype(int))], np.r_[0, np.cumsum(A['gLen'].astype(int))], A['gXZ'].reshape(-1, 2)
for cx in range(int(HPLOT.bounds[0] // CH), int(HPLOT.bounds[2] // CH) + 1):
    for cz in range(int(HPLOT.bounds[1] // CH), int(HPLOT.bounds[3] // CH) + 1):
        for g in range(_g[slot(cx, cz)], _g[slot(cx, cz) + 1]):
            if GK[A['gKind'][g]] == 'lane': R = [_x[_l[r]:_l[r + 1]] / 64. + (cx * CH, cz * CH) for r in range(_r[g], _r[g + 1])]; _p.append(shapely.make_valid(Polygon(R[0], R[1:])))
GROUND += garden(unary_union(_p).intersection(HPLOT.buffer(12)))
STRIPS = unary_union([Polygon(r) for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lake_strips.json')))])  # pavement of the old flat road left beside the raised lake bridges: water (found with wip/night27/lake.py)
GROUND += [('water', p) for p in STRIPS.geoms]
for k, g in reversed(GROUND): g2 = g if top is None else g.difference(top); done.append((GK.index(k), g2)); top = g if top is None else top.union(g)
G0 = A['gStart'].astype(int); gr = np.r_[0, np.cumsum(A['gRings'].astype(int))]; gl = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2); sq = {}
polys = lambda g: [] if g.is_empty else [g] if g.geom_type == 'Polygon' else [q for v in getattr(g, 'geoms', []) for q in polys(v)]
b = top.bounds
for cx in range(int(b[0] // CH), int(b[2] // CH) + 1):
    for cz in range(int(b[1] // CH), int(b[3] // CH) + 1):
        if top.intersects(box(cx * CH, cz * CH, cx * CH + CH, cz * CH + CH)): sq[slot(cx, cz)] = (cx, cz)  # only squares that get something
for d in DRY:
    for cx in range(int(d.bounds[0] // CH), int(d.bounds[2] // CH) + 1):
        for cz in range(int(d.bounds[1] // CH), int(d.bounds[3] // CH) + 1): sq[slot(cx, cz)] = (cx, cz)
_hs = []
for x0, z0, x1, z1 in [g.bounds for g in GREEN]:
    for cx in range(int(x0 // CH) - 1, int(x1 // CH) + 2):
        for cz in range(int(z0 // CH) - 1, int(z1 // CH) + 2):
            k = slot(cx, cz)
            if k < 0: continue
            if x0 // CH <= cx <= x1 // CH and z0 // CH <= cz <= z1 // CH: sq[k] = (cx, cz)
            for b in range(S[k], S[k + 1]):
                p = A['bXZ'][bO[b] * 2:bO[b + 1] * 2].reshape(-1, 2) / 32. + (cx * CH, cz * CH)
                if p[:, 0].max() > x0 - 5 and p[:, 0].min() < x1 + 5 and p[:, 1].max() > z0 - 5 and p[:, 1].min() < z1 + 5: _hs.append(Polygon(p).buffer(0))
HS = unary_union(_hs); APRON = HS.buffer(3.2, join_style=2); GREENS = unary_union(GREEN).difference(APRON); lawn = []
ok, orr, oln, oxz, st = [], [], [], [], [0]; water = GK.index('water'); road = {GK.index('road'), GK.index('walk'), GK.index('median')}
def put(k, g, cx, cz):
    for q in polys(g):
        if q.area < 0.3: continue
        q = shapely.geometry.polygon.orient(q, 1.0); R = [q.exterior, *q.interiors]; ok.append([k]); orr.append([len(R)])
        for r in R: p = shapely.get_coordinates(r)[:-1] - (cx * CH, cz * CH); oln.append([len(p)]); oxz.append(np.clip(np.round(p * 64), -32768, 32767).astype(np.int16))
for k in range(len(G0) - 1):
    g0, g1 = G0[k], G0[k + 1]
    if k not in sq: ok.append(A['gKind'][g0:g1]); orr.append(A['gRings'][g0:g1]); oln.append(A['gLen'][gr[g0]:gr[g1]]); oxz.append(X[gl[gr[g0]]:gl[gr[g1]]]); st.append(st[-1] + g1 - g0); continue
    cx, cz = sq[k]; n0 = sum(len(v) for v in ok); keep = []; wet = [STRIPS.intersection(box(cx * CH, cz * CH, cx * CH + CH, cz * CH + CH))]; wet = wet if wet[0].area > .5 else []
    for g in range(g0, g1):
        R = [X[gl[r]:gl[r + 1]] / 64. + (cx * CH, cz * CH) for r in range(gr[g], gr[g + 1])]; P = shapely.make_valid(Polygon(R[0], R[1:])); kd = int(A['gKind'][g])
        if kd == water and any(P.intersects(d) for d in DRY): kd = GK.index('grass')
        if kd == GK.index('lot') and P.intersects(GREENS):
            q = P.intersection(GREENS).buffer(-1.2).buffer(1.2).intersection(P).difference(top); lawn.append(q); put(GK.index('grass'), q, cx, cz); P = P.difference(q)
        if wet: P = P if kd == water else P.difference(STRIPS)
        if wet and kd == water: wet.append(P); continue
        if kd in road or kd == water: keep.append(P); put(kd, P, cx, cz)
        else: put(kd, P.difference(top), cx, cz)
    if wet: q = unary_union([w.buffer(.04) for w in wet]).buffer(-.04).intersection(box(cx * CH, cz * CH, cx * CH + CH, cz * CH + CH)); keep.append(q); put(water, q, cx, cz)
    hard = unary_union(keep) if keep else Polygon(); me = box(cx * CH, cz * CH, cx * CH + CH, cz * CH + CH)
    for kd, g in done: put(kd, g.intersection(me).difference(hard), cx, cz)
    st.append(st[-1] + sum(len(v) for v in ok) - n0)
A['gKind'] = np.concatenate(ok).astype(np.uint8); A['gRings'] = np.concatenate(orr).astype(A['gRings'].dtype); A['gLen'] = np.concatenate(oln).astype(A['gLen'].dtype); A['gXZ'] = np.concatenate(oxz).astype(np.int16).ravel(); A['gStart'] = np.array(st, np.uint32)
sys.path.insert(0, HERE); from greens import green; PLOTS = green(A, meta, slot, CH, unary_union([top, *GREEN]))  # grass between the houses
# old trees on those lawns: a jittered grid, 4 m off the houses and the kerbs
_lw = unary_union(lawn).buffer(.05).buffer(-2.2).difference(HS.buffer(5)); shapely.prepare(_lw); n_t = len(TREES)
for i in range(int(_lw.bounds[0] // 15), int(_lw.bounds[2] // 15) + 1):
    for j in range(int(_lw.bounds[1] // 15), int(_lw.bounds[3] // 15) + 1):
        u = (i * 73856093 ^ j * 19349663) & 0xffff; x, z = i * 15 + (u % 97) / 9, j * 15 + (u // 97 % 89) / 8
        if u % 10 < 7 and shapely.contains_xy(_lw, x, z): TREES.append((x, z, 8 + (u % 23) / 8 + (100 if u % 5 == 0 else 200 if u % 5 == 1 else 0)))
print('campus lawns', round(_lw.area), 'm2, trees', len(TREES) - n_t)
# ---- no tree in a drive or a house, no wall across a gate
t = A['wT'].reshape(-1, 3); no = shapely.contains_xy(unary_union([AWAY, *GATES, *[Polygon(h['ring']).buffer(3) for h in HOUSES]]), t[:, 0], t[:, 1]); no |= shapely.contains_xy(unary_union([Point(x, z).buffer(r) for x, z, r in ((4894, -1494, 11), (4882, -1502, 9), (4906, -1486, 9), (3292, 1178, 9))]), t[:, 0], t[:, 1])  # round the LED boards
_rl = A['rXZ'].reshape(-1, 2); _ro = np.r_[0, np.cumsum(A['rN'].astype(int))]; no |= shapely.contains_xy(unary_union([shapely.LineString(_rl[a:b]).buffer(4.2) for a, b in zip(_ro, _ro[1:]) if b - a > 1]), t[:, 0], t[:, 1])  # nothing grows on the railway
no |= shapely.contains_xy(VIEW, t[:, 0], t[:, 1]) | shapely.contains_xy(box(926, 5155, 1128, 5335), t[:, 0], t[:, 1]); A['wT'] = np.concatenate([t[~no], np.array(TREES, t.dtype)]).ravel(); W = A['wXZ'].reshape(-1, 2); o = 0; wn, wx, wk = [], [], []; HOLE = unary_union(GATES); cutn = 0
for i, c in enumerate(A['wN'].astype(int)):
    l = LineString(W[o:o + c]); o += c
    if not l.intersects(HOLE): wn.append(c); wx.append(W[o - c:o]); wk.append(A['wK'][i]); continue
    cutn += 1
    for q in getattr(l.difference(HOLE), 'geoms', [l.difference(HOLE)]):
        p = shapely.get_coordinates(q)
        if q.length > 0.6: wn.append(len(p)); wx.append(p); wk.append(A['wK'][i])
A['wN'] = np.array(wn, A['wN'].dtype); A['wXZ'] = np.concatenate(wx).astype(np.float32).ravel(); A['wK'] = np.array(wk, np.uint8)
# ---- trees of parks, woods and playing fields (woods.py). oT: those of the first map, which is always there; wT: those of the parts that come and go
sys.path.insert(0, HERE); from woods import plant
_t = A['wT'].reshape(-1, 3); _n = plant(A, meta, slot, CH, _t, unary_union([AWAY, *GATES, VIEW, *[Polygon(h['ring']).buffer(3) for h in HOUSES]]), PLOTS); _o = np.array([0 <= slot(int(x // CH), int(z // CH)) < 806 for x, z, _ in _n], bool); _n = np.array(_n, _t.dtype)
A['wT'] = np.concatenate([_t, _n[~_o]]).ravel(); A['oT'] = _n[_o].ravel(); print('in the first map', int(_o.sum()), 'in the parts', int((~_o).sum()))
# ---- no tree in the carriageway of a main road, whatever planted it (ROAD, 27 Dec)
_eo = np.r_[0, np.cumsum(A['eN'].astype(int))]; _ex = A['eXZ'].reshape(-1, 2).astype(float); _cw = unary_union([LineString(_ex[_eo[i]:_eo[i + 1]]).buffer(A['eW'][i] / 20 + .3, cap_style=2) for i in range(len(A['eN'])) if A['eK'][i] <= 3 and not A['eF'][i] & 2]); shapely.prepare(_cw)
for _k in ('wT', 'oT'): _t = A[_k].reshape(-1, 3); _in = shapely.contains_xy(_cw, _t[:, 0], _t[:, 1]); A[_k] = _t[~_in].ravel(); print(_k, 'trees out of main roads', int(_in.sum()))
# ---- a street that runs against the wall of an expressway ramp (Tejgaon) is closed to cars: kind 8, no traffic and no way shown along it; walkers still go there (FLY, 27 Dec)
_ek = A['eK'].copy()
for _p in ((2930, 3653), (3085, 6017)):  # the second: a service road through the foot of a ramp (CITY)
    _d = [(LineString(_ex[_eo[i]:_eo[i + 1]]).distance(Point(*_p)), i) for i in range(len(_ek)) if not A['eF'][i] & 2 and _ek[i] in (4, 7, 8) and _eo[i + 1] - _eo[i] > 1]; _q = min(_d); assert _q[0] < 2, _q; _ek[_q[1]] = 8; print('closed to cars', _q[1])
A['eK'] = _ek
_hB = []; _hO = np.r_[0, np.cumsum(A['bN'].astype(int))]; _hX = A['bXZ'].reshape(-1, 2) / 32.  # no tree stands in a house
for _i, _k in enumerate(A['cMap']):
    if 0 <= _k < len(A['bStart']) - 1: _hB += [Polygon(_hX[_hO[b]:_hO[b + 1]] + ((meta['cx0'] + _i % meta['nx']) * CH, (meta['cz0'] + _i // meta['nx']) * CH)) for b in range(int(A['bStart'][_k]), int(A['bStart'][_k + 1]))]
_hT = shapely.STRtree(_hB)
for _k in ('wT', 'oT'): _t = A[_k].reshape(-1, 3); _in = np.unique(_hT.query(shapely.points(_t[:, 0], _t[:, 1]), predicate='within')[0]).astype(int); A[_k] = np.delete(_t, _in, 0).ravel(); print(_k, 'trees out of houses', len(_in))
write_dhk(F + '.tmp', A, meta); os.replace(F + '.tmp', F); print('houses +', len(HOUSES), 'trees -', int(no.sum()), 'walls cut', cutn, 'types', len(meta['btypes']))
