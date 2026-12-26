#!/usr/bin/env python3
"""Counts the players from the web server's log and writes the numbers for /dashboard. Runs once a minute (cron).
An open game asks for "/" once a minute (src/ui/fresh.js), so whoever asked in the last 150 s is playing.
Who is who: nginx gives every browser a cookie (gjid, snippet for the game) and writes it at the end of each log line. A line without it
(the question once a minute of older versions) goes to the last browser seen with the same address and device.
The file for the page holds whole addresses: /dashboard and /dashboard.json must stay behind the login."""
import ipaddress, json, mmap, os, re, struct, sys, time
from datetime import datetime
E = os.environ.get
LOG, STATE, OUT = E('DASH_LOG', '/var/log/nginx/mirpur.log'), E('DASH_STATE', '/var/lib/mirpur-dash/state.json'), E('DASH_OUT', '/var/www/mirpur-dash/data.json')
GEO = E('DASH_GEO', '/var/lib/mirpur-geo/city.mmdb')  # DB-IP City Lite (db-ip.com, CC BY 4.0), looked up here, no address leaves the server
LINE = re.compile(r'^(\S+) \S+ \S+ \[([^\]]+)\] "GET (\S+) [^"]*" (\d+) \S+ "([^"]*)" "([^"]*)"(?: "(?:gjid=)?([0-9A-F]{32}|-)" "([^"]*)")?')
BOT = re.compile(r'bot|crawl|spider|externalhit|facebookcatalog|meta-external|whatsapp|telegram|preview|curl|wget|python|headless|scan|monitor|http-client|^-?$', re.I)
META = ('57.141.', '57.142.', '69.63.', '69.171.', '66.220.', '173.252.', '31.13.', '2a03:2880:')  # Facebook's preview robots, some call themselves Windows
DAY = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t + 6 * 3600))  # days as in Dhaka
def device(ua):
    d = 'iPhone' if 'iPhone' in ua else 'iPad' if 'iPad' in ua else 'Android' if 'Android' in ua else 'Windows' if 'Windows' in ua else 'Mac' if 'Macintosh' in ua else 'Linux' if 'Linux' in ua else 'Other'
    return d + (' · Facebook' if 'FBAN' in ua or 'FB_IAB' in ua else '')
def detail(ua):
    """Model, system and browser as far as the browser tells them (Chrome on Android hides the model behind "K")."""
    g = lambda r: (re.search(r, ua) or [None, ''])[1]
    model = g(r'Android [\d.]+; (?:[a-z]{2}[-_][A-Za-z]{2}; )?([^;)]+?)(?: Build/[^;)]*)?(?:; wv)?\)')
    osv = 'Android' if model == 'K' else 'Android ' + g(r'Android ([\d.]+)') if 'Android' in ua else 'iOS ' + g(r'OS (\d+[_\d]*)').replace('_', '.') if 'iPhone' in ua or 'iPad' in ua else 'Windows' if 'Windows' in ua else 'macOS' if 'Macintosh' in ua else 'Linux' if 'Linux' in ua else ''
    for n, k in (('Messenger', 'Orca-Android|MessengerForiOS|MessengerLite'), ('Facebook', 'FBAN|FB_IAB|FBAV'), ('Instagram', 'Instagram'), ('Samsung Internet', 'SamsungBrowser'), ('Edge', 'Edg'), ('Opera', 'OPR'), ('Firefox', 'Firefox|FxiOS'), ('Chrome', 'Chrome|CriOS'), ('Safari', 'Safari')):
        if re.search(k, ua): v = g(r'(?:%s)/(\d+)' % k); return ['' if model == 'K' else model[:40], osv.strip(), (n + ' ' + v).strip()]
    return ['' if model == 'K' else model[:40], osv.strip(), '']
class Geo:
    """Reads a MaxMind DB file: a tree over the bits of the address, then the record."""
    def __init__(self, path):
        with open(path, 'rb') as f: self.b = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        i = self.b.rfind(b'\xab\xcd\xefMaxMind.com') + 14; self.base = i; M = self.val(i)[0]
        self.n, self.w, self.v6 = M['node_count'], M['record_size'], M['ip_version'] == 6; self.base = self.n * self.w // 4 + 16
    def node(self, n, bit):
        w = self.w; o = n * w // 4
        if w == 28:
            c = self.b[o:o + 7]; return (c[3] >> 4) << 24 | int.from_bytes(c[:3], 'big') if not bit else (c[3] & 15) << 24 | int.from_bytes(c[4:], 'big')
        k = w // 8; return int.from_bytes(self.b[o + bit * k:o + bit * k + k], 'big')
    def val(self, o):
        b = self.b; c = b[o]; o += 1; t = c >> 5
        if t == 1:
            k = (c >> 3) & 3; x = int.from_bytes(b[o:o + k + 1], 'big')
            if k < 3: x |= (c & 7) << (8 * (k + 1))
            return self.val(self.base + x + (0, 2048, 526336, 0)[k])[0], o + k + 1
        if t == 0: t = 7 + b[o]; o += 1
        z = c & 31
        if z > 28: k = z - 28; z = (29, 285, 65821)[k - 1] + int.from_bytes(b[o:o + k], 'big'); o += k
        if t == 7:
            d = {}
            for _ in range(z): k, o = self.val(o); d[k], o = self.val(o)
            return d, o
        if t == 11:
            l = []
            for _ in range(z): v, o = self.val(o); l.append(v)
            return l, o
        if t == 14: return bool(z), o
        x = b[o:o + z]; o += z
        return (x.decode('utf-8', 'replace') if t == 2 else struct.unpack('>d', x)[0] if t == 3 else struct.unpack('>f', x)[0] if t == 15 else x if t == 4 else int.from_bytes(x, 'big')), o
    def get(self, ip):
        """[place, country, latitude, longitude] or None"""
        a = ipaddress.ip_address(ip); a = getattr(a, 'ipv4_mapped', None) or a
        if a.version == 6 and not self.v6: return None
        bits, k = (int(a), 128) if self.v6 else (int(a), 32); n = 0
        for i in range(k - 1, -1, -1):
            n = self.node(n, bits >> i & 1)
            if n >= self.n: break
        if n <= self.n: return None
        R = self.val(self.base - 16 + n - self.n)[0]; L = R.get('location') or {}; en = lambda k: ((R.get(k) or {}).get('names') or {}).get('en', '')
        sub = ((R.get('subdivisions') or [{}])[0].get('names') or {}).get('en', '')
        return [', '.join(dict.fromkeys(x for x in (en('city'), sub) if x)), en('country'), L.get('latitude'), L.get('longitude')]
def join(a, b):
    """Two records of one browser become one."""
    for d, n in b['days'].items(): a['days'][d] = a['days'].get(d, 0) + n
    a.update(first=min(a['first'], b['first']), last=max(a['last'], b['last']), m=max(a['m'], b['m']), min=a['min'] + b['min'], ok=a['ok'] | b['ok'])
    if b.get('no'): a['no'] = min(a.get('no') or b['no'], b['no'])
def who(S, key, uid, t):
    W, L = S['who'], S.setdefault('link', {})
    if uid:
        p = W.setdefault(uid, {'first': t, 'last': 0, 'min': 0, 'm': 0, 'ok': 0, 'days': {}}); L[key] = uid
        if key in W: join(p, W.pop(key))
        return p
    return W.setdefault(L.get(key) if L.get(key) in W else key, {'first': t, 'last': 0, 'min': 0, 'm': 0, 'ok': 0, 'days': {}})
def read(f, S, since=0, shared=False):
    for raw in f:
        if not raw.endswith(b'\n'): break
        S['pos'] += len(raw); m = LINE.match(raw.decode('utf-8', 'replace'))
        if not m: continue
        ip, when, path, code, ref, ua, uid, lang = m.groups(); path = path.split('?')[0]
        file = path.startswith('/a/') and not path.startswith('/a/share-')
        if code not in ('200', '206', '304') or BOT.search(ua) or ip.startswith(META) or not (file or (path == '/' and not shared)): continue
        t = int(datetime.strptime(when, '%d/%b/%Y:%H:%M:%S %z').timestamp())
        if t < since: continue
        p = who(S, ip + '|' + ua, uid if uid != '-' else None, t); p['ua'] = ua; I = p.setdefault('ips', {}); I.pop(ip, None); I[ip] = t  # newest last
        while len(I) > 8: del I[next(iter(I))]
        if lang and lang != '-': p['lang'] = re.sub(r'[^\w-]', '', lang.split(',')[0])[:12]
        h = re.match(r'https?://([\w.-]+)', ref)
        if h and not h[1].endswith('famstack.cloud') and 'ref' not in p: p['ref'] = h[1][:60]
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
    for k, p in P:  # records from before the cookie
        if 'ips' not in p: p['ips'] = {k.split('|')[0]: p['last']}; p['ua'] = k.split('|', 1)[1]
    for k, p in sorted(P, key=lambda x: x[1]['first']):  # a number for each player, for good
        if not p.get('no'): S['n'] = p['no'] = S.get('n', 0) + 1
    if '--full' in sys.argv:
        for k, p in P: print(f"P-{p['no']:04}  {time.strftime('%d %b %H:%M', time.gmtime(p['last'] + 21600))}  {p['min']:4} min  {list(p['ips'])[-1]:39} {device(p['ua'])}")
        return
    on = lambda p: now - p['last'] < 150; ips = lambda f: len({i for _, p in P if f(p) for i in p['ips']})
    try: geo = Geo(GEO)
    except (OSError, ValueError): geo = None
    seen = {}
    def place(ip):
        if ip not in seen:
            try: seen[ip] = geo and geo.get(ip)
            except Exception: seen[ip] = None  # a strange address or record must not stop the counting
        return seen[ip]
    def row(k, p):
        model, osv, br = detail(p['ua'])
        return {'no': p['no'], 'sure': int('|' not in k), 'dev': device(p['ua']), 'model': model, 'os': osv, 'br': br, 'ips': [[i, place(i)] for i in list(p['ips'])[::-1]], 'lang': p.get('lang', ''), 'ref': p.get('ref', ''),
                'first': p['first'], 'last': p['last'], 'min': p['min'], 'today': p['days'].get(today, 0), 'days': len(p['days']), 'on': int(on(p)), 'ua': p['ua'][:300]}
    D = {'at': int(now), 'now': sum(on(p) for _, p in P), 'nowIps': ips(on), 'today': sum(today in p['days'] for _, p in P), 'todayIps': ips(lambda p: today in p['days']),
         'all': len(P), 'allIps': ips(lambda p: 1), 'minToday': sum(p['days'].get(today, 0) for _, p in P), 'since': min((p['first'] for _, p in P), default=int(now)),
         'list': [row(k, p) for k, p in P[:300]]}
    for path, data in ((STATE, S), (OUT, D)):
        with open(path + '.tmp', 'w') as f: json.dump(data, f, ensure_ascii=False)
        os.replace(path + '.tmp', path)
os.umask(0o027)
main()
