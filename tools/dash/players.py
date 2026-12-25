#!/usr/bin/env python3
"""Counts the players from the web server's log and writes the numbers for /dashboard. Runs once a minute (cron).
An open game asks for "/" once a minute (src/ui/fresh.js), so whoever asked in the last 150 s is playing.
The public file holds shortened addresses only. `players.py --full` prints the whole ones on the server."""
import json, os, re, sys, time
from datetime import datetime
LOG, STATE, OUT = '/var/log/nginx/mirpur.log', '/var/lib/mirpur-dash/state.json', '/var/www/mirpur-dash/data.json'
LINE = re.compile(r'^(\S+) \S+ \S+ \[([^\]]+)\] "GET (\S+) [^"]*" (\d+) \S+ "[^"]*" "([^"]*)"')
BOT = re.compile(r'bot|crawl|spider|externalhit|facebookcatalog|meta-external|whatsapp|telegram|preview|curl|wget|python|headless|scan|monitor|http-client|^-?$', re.I)
META = ('57.141.', '57.142.', '69.63.', '69.171.', '66.220.', '173.252.', '31.13.', '2a03:2880:')  # Facebook's preview robots, some call themselves Windows
DAY = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t + 6 * 3600))  # days as in Dhaka
def device(ua):
    d = 'iPhone' if 'iPhone' in ua else 'iPad' if 'iPad' in ua else 'Android' if 'Android' in ua else 'Windows' if 'Windows' in ua else 'Mac' if 'Macintosh' in ua else 'Linux' if 'Linux' in ua else 'Other'
    return d + (' · Facebook' if 'FBAN' in ua or 'FB_IAB' in ua else '')
def short(ip):
    return ':'.join(ip.split(':')[:2]) + ':…' if ':' in ip else '.'.join(ip.split('.')[:2]) + '.x.x'
def read(f, S, since=0, shared=False):
    for raw in f:
        if not raw.endswith(b'\n'): break
        S['pos'] += len(raw); m = LINE.match(raw.decode('utf-8', 'replace'))
        if not m: continue
        ip, when, path, code, ua = m.groups(); path = path.split('?')[0]
        file = path.startswith('/a/') and not path.startswith('/a/share-')
        if code not in ('200', '206', '304') or BOT.search(ua) or ip.startswith(META) or not (file or (path == '/' and not shared)): continue
        t = int(datetime.strptime(when, '%d/%b/%Y:%H:%M:%S %z').timestamp())
        if t < since: continue
        p = S['who'].setdefault(ip + '|' + ua, {'first': t, 'last': 0, 'min': 0, 'm': 0, 'ok': 0, 'days': {}})
        if t // 60 > p['m']:
            p['m'] = t // 60; p['min'] += 1; d = DAY(t); p['days'][d] = p['days'].get(d, 0) + 1
        p['last'] = max(p['last'], t); p['ok'] |= file or p['min'] > 1  # loaded the game, or stayed (files kept by the browser)
def main():
    try: S = json.load(open(STATE))
    except FileNotFoundError: S = {'ino': 0, 'pos': 0, 'who': {}}
    if len(sys.argv) > 2 and sys.argv[1] == '--seed':
        read(open(sys.argv[2], 'rb'), S, int(sys.argv[3]), True); S['pos'] = 0
    ino = os.stat(LOG).st_ino
    if S['ino'] and S['ino'] != ino:  # the log was changed for a new one overnight: finish the old one
        try:
            if os.stat(LOG + '.1').st_ino == S['ino']:
                with open(LOG + '.1', 'rb') as f: f.seek(S['pos']); read(f, S)
        except FileNotFoundError: pass
        S['pos'] = 0
    S['ino'] = ino
    if S['pos'] > os.path.getsize(LOG): S['pos'] = 0
    with open(LOG, 'rb') as f: f.seek(S['pos']); read(f, S)
    now = time.time(); today = DAY(now); P = sorted(((k, p) for k, p in S['who'].items() if p['ok']), key=lambda x: -x[1]['last'])
    if '--full' in sys.argv:
        for k, p in P: ip, ua = k.split('|', 1); print(f"{time.strftime('%d %b %H:%M', time.gmtime(p['last'] + 21600))}  {p['min']:4} min  {ip:39} {device(ua)}")
        return
    ips = lambda f: len({k.split('|')[0] for k, p in P if f(p)}); on = lambda p: now - p['last'] < 150
    D = {'at': int(now), 'now': sum(on(p) for _, p in P), 'nowIps': ips(on), 'today': sum(today in p['days'] for _, p in P), 'todayIps': ips(lambda p: today in p['days']),
         'all': len(P), 'allIps': ips(lambda p: 1), 'minToday': sum(p['days'].get(today, 0) for _, p in P), 'since': min((p['first'] for _, p in P), default=int(now)),
         'list': [[short(k.split('|')[0]), device(k.split('|', 1)[1]), p['last'], p['min'], int(on(p))] for k, p in P[:100]]}
    for path, data in ((STATE, S), (OUT, D)):
        with open(path + '.tmp', 'w') as f: json.dump(data, f, ensure_ascii=False)
        os.replace(path + '.tmp', path)
main()
