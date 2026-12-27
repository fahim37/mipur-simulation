# Inside Blender: exec(open('.../tools/air/run.py').read(), {'WHAT': ['jet'], 'SHOTS': [...]}) builds the aircraft into the scene AIR9 and takes pictures.
import sys
HERE = 'E:/fahim/Game/mirpur-map/tools/air'; g = {'HERE': HERE, '__file__': HERE+'/aircraft.py', '__name__': 'air9'}; exec(open(HERE+'/aircraft.py', encoding='utf8').read(), g); v = {}; exec(open(HERE+'/show.py', encoding='utf8').read(), v); S = v['scene'](); v['light'](S)
AT = {'jet': 0, 'plane': 14, 'heli': 28}; HUB = {'plane': [(0, 1.18, -2.72)], 'heli': [(0, 3.02, .35), (.02, 1.72, 6.35)]}
for k in WHAT:
    if k.startswith('seat'): v['put'](S, g['cockpit'](k[5:]), 'A9_seat', g['MAT'], (50, 0, 2)); continue
    q = g[k](LV if 'LV' in globals() else 2); print(k, {a: len(b.T)*(2 if b.half else 1) for a, b in q.items()}); v['put'](S, q['body'], 'A9_'+k, g['MAT'], (AT[k], 0, 0))
    for i, o in enumerate(HUB.get(k, [])): v['put'](S, q['spin%d' % i], 'A9_%s%d' % (k, i), g['MAT'], (AT[k], 0, 0), o)
for n, k, eye, to, fov in SHOTS: x = 50 if k == 'seat' else AT[k]; v['shot'](S, 'E:/fahim/Game/mirpur-map/wip/air9/b_%s.jpg' % n, (eye[0]+x, eye[1], eye[2]), (to[0]+x, to[1], to[2]), fov)
