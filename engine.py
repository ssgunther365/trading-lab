"""Laborator de strategii + alerte + executie DEMO — versiunea cloud (GitHub Actions, la 15 minute).
Logica e identica cu lab.js de pe Mac (verificata pe aceleasi date). Din 04.12.2026 indicii/aurul pe 5m si 15m
folosesc pretul Capital.com. NU tranzactioneaza pe cont real.
"""
import json, os, time, math, datetime as dt, urllib.request

STATE_DIR = os.environ.get('STATE_DIR', 'state')
NOW = int(time.time())

MK = {
    'BTC': dict(cost=0.00084, fin=0, src='bn', sym='BTCUSDT'),
    'ETH': dict(cost=0.0012, fin=0, src='bn', sym='ETHUSDT'),
    'US100': dict(cost=0.0003, fin=0.00025, src='yh', sym='NQ%3DF', epic='US100'),
    'US500': dict(cost=0.0003, fin=0.00025, src='yh', sym='ES%3DF', epic='US500'),
    'GOLD': dict(cost=0.0004, fin=0.00025, src='yh', sym='GC%3DF', epic='GOLD'),
    'DAX': dict(cost=0.0003, fin=0.00025, src='yh', sym='%5EGDAXI', epic='DE40'),
}
R = [
    ('US100', '15m', 'EMA', dict(a=9, b=21)), ('US100', '15m', 'EMA', dict(a=20, b=50)), ('US100', '5m', 'EMA', dict(a=50, b=200)),
    ('US100', '5m', 'BRK', dict(N=48, tm=3)), ('US100', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '1h', 'RSI2', dict(lo=5, hi=80, tl=100, mb=24, both=0)), ('US100', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '4h', 'SWEEP', dict(N=24, k=2, tl=100)),
    ('US500', '15m', 'EMA', dict(a=9, b=21)), ('US500', '5m', 'EMA', dict(a=50, b=200)), ('US500', '15m', 'SWEEP', dict(N=24, k=3, tl=100)),
    ('US500', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('US500', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US500', '4h', 'SWEEP', dict(N=24, k=2, tl=100)),
    ('GOLD', '15m', 'RSI2', dict(lo=5, hi=80, tl=100, mb=12, both=1)), ('GOLD', '15m', 'BOLL', dict(n=20, k=2, tl=200)),
    ('GOLD', '5m', 'RSI2', dict(lo=5, hi=80, tl=100, mb=12, both=1)), ('GOLD', '15m', 'EMA', dict(a=9, b=21)),
    ('BTC', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('BTC', '5m', 'BOLL', dict(n=20, k=2.5, tl=200)),
    ('BTC', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('BTC', '15m', 'EMA', dict(a=9, b=21)),
    ('ETH', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('ETH', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '15m', 'EMA', dict(a=12, b=26)), ('US100', '15m', 'BRK', dict(N=48, tm=3)),
    ('US500', '15m', 'EMA', dict(a=8, b=21)), ('US500', '15m', 'BRK', dict(N=48, tm=3)), ('US500', '5m', 'BRK', dict(N=48, tm=3)),
    ('DAX', '15m', 'EMA', dict(a=9, b=21)), ('DAX', '15m', 'BRK', dict(N=48, tm=3)), ('DAX', '5m', 'BRK', dict(N=48, tm=3)),
    ('GOLD', '15m', 'BRK', dict(N=48, tm=3)),
]
def sid(m, tf, fam, p): return f"{m}_{tf}_{fam}_" + '-'.join(str(v) for v in p.values())
S = [dict(id=sid(*r), m=r[0], tf=r[1], fam=r[2], p=r[3]) for r in R]
# Strategiile de ALERTA (notificare la fiecare semnal) si cea executata AUTOMAT pe DEMO
ALERT_IDS = ['US100_1h_RSI2_5-80-100-24-0', 'US100_4h_RSI2_10-70-200-24-1', 'US500_4h_RSI2_10-70-200-24-1',
             'US100_4h_SWEEP_24-2-100', 'US500_4h_SWEEP_24-2-100', 'US100_15m_EMA_9-21']
DEMO_IDS = ['US100_15m_EMA_9-21', 'US100_5m_BRK_48-3']   # executate AUTOMAT pe DEMO
DEMO_ID = DEMO_IDS[0]
# Pe 5m si 15m, indicii si aurul folosesc pretul direct de la Capital.com (fara intarzierea Yahoo, acelasi pret ca la executie)
CAP_RES = {'5m': 'MINUTE_5', '15m': 'MINUTE_15'}
TFSEC = {'5m': 300, '15m': 900, '1h': 3600, '4h': 14400}


# ---------------- date ----------------
def http_json(url, headers=None, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers or {'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(3 * (k + 1))


def fetch_cap(cap, epic, tf):
    j = cap.prices(epic, CAP_RES[tf], 1000)
    mid = lambda p: (float(p['bid']) + float(p['ask'])) / 2 if p.get('ask') is not None else float(p['bid'])
    B = []
    for p in j.get('prices', []):
        t = int(dt.datetime.strptime(p['snapshotTimeUTC'][:19], '%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp())
        B.append(dict(t=t, o=mid(p['openPrice']), h=mid(p['highPrice']), l=mid(p['lowPrice']), c=mid(p['closePrice']),
                      v=float(p.get('lastTradedVolume') or 1)))
    B.sort(key=lambda b: b['t'])
    return [b for b in B if b['t'] + TFSEC[tf] <= NOW]


def src_of(m, tf, cap): return 'cap' if cap is not None and MK[m].get('epic') and tf in CAP_RES else MK[m]['src']


def fetch(m, tf, cap=None):
    mk = MK[m]
    if src_of(m, tf, cap) == 'cap': return fetch_cap(cap, mk['epic'], tf)
    if mk['src'] == 'bn':
        j = http_json(f"https://data-api.binance.vision/api/v3/klines?symbol={mk['sym']}&interval={tf}&limit=1000")
        B = [dict(t=k[0] // 1000, o=float(k[1]), h=float(k[2]), l=float(k[3]), c=float(k[4]), v=float(k[5])) for k in j]
        return [b for b in B if b['t'] + TFSEC[tf] <= NOW]
    iv = '1h' if tf == '4h' else tf
    rg = {'5m': '5d', '15m': '30d', '1h': '90d', '4h': '180d'}[tf]
    j = http_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{mk['sym']}?interval={iv}&range={rg}")['chart']['result'][0]
    z = j['indicators']['quote'][0]; B = []
    for i, t in enumerate(j['timestamp']):
        if None in (z['open'][i], z['high'][i], z['low'][i], z['close'][i]): continue
        B.append(dict(t=t, o=z['open'][i], h=z['high'][i], l=z['low'][i], c=z['close'][i], v=z['volume'][i] or 1))
    if tf != '4h': return [b for b in B if b['t'] + TFSEC[tf] <= NOW]
    g = {}
    for b in B: g.setdefault(b['t'] // 14400 * 14400, []).append(b)
    return [dict(t=k, o=a[0]['o'], h=max(x['h'] for x in a), l=min(x['l'] for x in a), c=a[-1]['c'], v=sum(x['v'] for x in a))
            for k, a in sorted(g.items()) if k + 14400 <= NOW]


# ---------------- indicatori ----------------
def sma_arr(v, n):
    o = [math.nan] * len(v); s = 0.0
    for i, x in enumerate(v):
        s += x
        if i >= n: s -= v[i - n]
        if i >= n - 1: o[i] = s / n
    return o
def ema_arr(v, n):
    a = 2 / (n + 1); o = []; e = v[0]
    for i, x in enumerate(v): e = a * x + (1 - a) * e if i else v[0]; o.append(e)
    return o
def rsi2(c):
    o = [math.nan] * len(c); up = dn = 0.0
    for i in range(1, len(c)):
        d = c[i] - c[i - 1]
        up = max(d, 0) if i == 1 else 0.5 * max(d, 0) + 0.5 * up
        dn = max(-d, 0) if i == 1 else 0.5 * max(-d, 0) + 0.5 * dn
        o[i] = 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
    return o
def std_arr(v, n):
    o = [math.nan] * len(v)
    for i in range(n - 1, len(v)):
        w = v[i - n + 1:i + 1]; m = sum(w) / n; o[i] = math.sqrt(sum((x - m) ** 2 for x in w) / (n - 1))
    return o
def roll(v, n, f):
    o = [math.nan] * len(v)
    for i in range(n, len(v)): o[i] = f(v[i - n:i])
    return o
def ny_day(t): return dt.datetime.utcfromtimestamp(t - 5 * 3600).strftime('%Y-%m-%d')


class Ind:
    def __init__(s, B):
        s.T = [b['t'] for b in B]; s.O = [b['o'] for b in B]; s.H = [b['h'] for b in B]; s.L = [b['l'] for b in B]; s.C = [b['c'] for b in B]
        C, H, L = s.C, s.H, s.L
        tr = [H[i] - L[i] if i == 0 else max(H[i] - L[i], abs(H[i] - C[i - 1]), abs(L[i] - C[i - 1])) for i in range(len(C))]
        s.atr = sma_arr(tr, 24); s.rsi = rsi2(C); s.cache = {}
        s.vwap = []; pv = vv = 0.0; day = None
        for b in B:
            d = ny_day(b['t'])
            if d != day: day, pv, vv = d, 0.0, 0.0
            tp = (b['h'] + b['l'] + b['c']) / 3; pv += tp * (b['v'] or 1); vv += (b['v'] or 1); s.vwap.append(pv / vv)
    def get(s, key, fn):
        if key not in s.cache: s.cache[key] = fn()
        return s.cache[key]
    def sma(s, n): return s.get('s%d' % n, lambda: sma_arr(s.C, n))
    def ema(s, n): return s.get('e%d' % n, lambda: ema_arr(s.C, n))
    def hh(s, n): return s.get('hh%d' % n, lambda: roll(s.H, n, max))
    def ll(s, n): return s.get('ll%d' % n, lambda: roll(s.L, n, min))
    def sd(s, n): return s.get('sd%d' % n, lambda: std_arr(s.C, n))


def nan(x): return x is None or (isinstance(x, float) and math.isnan(x))


def signal(st, I, i):
    p, C, a = st['p'], I.C, I.atr[i]
    if nan(a): return None
    f = st['fam']
    if f == 'RSI2':
        s, r = I.sma(p['tl'])[i], I.rsi[i]
        if nan(s): return None
        if C[i] > s and r < p['lo']: return dict(dir=1, mb=p['mb'])
        if p['both'] and C[i] < s and r > 100 - p['lo']: return dict(dir=-1, mb=p['mb'])
    elif f == 'BOLL':
        m, sd, s = I.sma(p['n'])[i], I.sd(p['n'])[i], I.sma(p['tl'])[i]
        if nan(sd) or nan(s): return None
        if C[i] < m - p['k'] * sd and C[i] > s: return dict(dir=1, mb=48)
        if C[i] > m + p['k'] * sd and C[i] < s: return dict(dir=-1, mb=48)
    elif f == 'EMA':
        if i < p['b']: return None
        ea, eb = I.ema(p['a']), I.ema(p['b'])
        if ea[i] > eb[i] and ea[i - 1] <= eb[i - 1]: return dict(dir=1, stop=C[i] - 3 * a, mb=500)
        if ea[i] < eb[i] and ea[i - 1] >= eb[i - 1]: return dict(dir=-1, stop=C[i] + 3 * a, mb=500)
    elif f == 'BRK':
        hh, ll = I.hh(p['N'])[i], I.ll(p['N'])[i]
        if nan(hh): return None
        if C[i] > hh: return dict(dir=1, stop=C[i] - p['tm'] * a, trail=p['tm'] * a, mb=200)
        if C[i] < ll: return dict(dir=-1, stop=C[i] + p['tm'] * a, trail=p['tm'] * a, mb=200)
    elif f == 'SWEEP':
        lo, hi, s = I.ll(p['N'])[i], I.hh(p['N'])[i], I.sma(p['tl'])[i]
        if nan(lo) or nan(s): return None
        if I.L[i] < lo and C[i] > lo and C[i] > s:
            stp = I.L[i] - 0.1 * a; return dict(dir=1, stop=stp, tgt=C[i] + p['k'] * (C[i] - stp), mb=48)
        if I.H[i] > hi and C[i] < hi and C[i] < s:
            stp = I.H[i] + 0.1 * a; return dict(dir=-1, stop=stp, tgt=C[i] - p['k'] * (stp - C[i]), mb=48)
    elif f == 'VWAPDEV':
        if not a: return None
        dev = (C[i] - I.vwap[i]) / a
        if dev < -p['k']: return dict(dir=1, stop=C[i] - 2 * a, mb=96)
        if dev > p['k']: return dict(dir=-1, stop=C[i] + 2 * a, mb=96)
    return None


def exit_signal(st, I, k, pos):
    p, C, f = st['p'], I.C, st['fam']
    if f == 'RSI2': return I.rsi[k] > p['hi'] if pos['dir'] == 1 else I.rsi[k] < 100 - p['hi']
    if f == 'BOLL': m = I.sma(p['n'])[k]; return C[k] >= m if pos['dir'] == 1 else C[k] <= m
    if f == 'EMA': ea, eb = I.ema(p['a']), I.ema(p['b']); return ea[k] < eb[k] if pos['dir'] == 1 else ea[k] > eb[k]
    if f == 'VWAPDEV': return C[k] >= I.vwap[k] if pos['dir'] == 1 else C[k] <= I.vwap[k]
    return False


def close_trade(S_, mk, px, t, why, out, ev):
    pos = S_['pos']; gross = pos['dir'] * (px / pos['e'] - 1)
    net = gross - mk['cost'] - (pos['nights'] * mk['fin'] if pos['dir'] == 1 else 0)
    r = S_['r']; r['n'] += 1; r['w'] += net > 0; r['net'] += net; r['gross'] += gross; r['eq'] += net
    r['peak'] = max(r['peak'], r['eq']); r['dd'] = min(r['dd'], r['eq'] - r['peak'])
    d = dt.datetime.utcfromtimestamp(t).strftime('%Y-%m-%d'); r.setdefault('day', {}); r['day'][d] = r['day'].get(d, 0) + 1
    iso = lambda x: dt.datetime.utcfromtimestamp(x).strftime('%Y-%m-%dT%H:%M:%SZ')
    out.append(','.join([S_['id'], 'LONG' if pos['dir'] == 1 else 'SHORT', iso(pos['et']), iso(t), f"{pos['e']:.4f}", f"{px:.4f}",
                         f"{gross * 100:.4f}", f"{net * 100:.4f}", why]))
    ev.append(dict(id=S_['id'], kind='CLOSE', dir=pos['dir'], t=t, px=px, net=net, why=why))
    S_['pos'] = None


def step(S_, st, I, mk, out, ev):
    O, H, L, C, T = I.O, I.H, I.L, I.C, I.T
    for k in range(len(T)):
        if T[k] <= S_['lastTs']: continue
        if S_.get('pend'):
            S_['pos'] = dict(e=O[k], et=T[k], held=0, nights=0, best=O[k], **S_['pend']); S_['pend'] = None
            ev.append(dict(id=S_['id'], kind='OPEN', dir=S_['pos']['dir'], t=T[k], px=O[k], stop=S_['pos'].get('stop'), tgt=S_['pos'].get('tgt')))
        elif S_.get('pos'):
            if S_['pos'].get('exitNext'): close_trade(S_, mk, O[k], T[k], 'semnal', out, ev)
            else:
                S_['pos']['held'] += 1
                if k and ny_day(T[k]) != ny_day(T[k - 1]): S_['pos']['nights'] += 1
        P = S_.get('pos')
        if P:
            done = False
            if P.get('stop') is not None and ((P['dir'] == 1 and L[k] <= P['stop']) or (P['dir'] == -1 and H[k] >= P['stop'])):
                close_trade(S_, mk, min(O[k], P['stop']) if P['dir'] == 1 else max(O[k], P['stop']), T[k], 'stop', out, ev); done = True
            elif P.get('tgt') is not None and ((P['dir'] == 1 and H[k] >= P['tgt']) or (P['dir'] == -1 and L[k] <= P['tgt'])):
                close_trade(S_, mk, max(O[k], P['tgt']) if P['dir'] == 1 else min(O[k], P['tgt']), T[k], 'tinta', out, ev); done = True
            if not done:
                if P.get('trail'):
                    P['best'] = max(P['best'], C[k]) if P['dir'] == 1 else min(P['best'], C[k])
                    ns = P['best'] - P['dir'] * P['trail']; P['stop'] = max(P['stop'], ns) if P['dir'] == 1 else min(P['stop'], ns)
                if exit_signal(st, I, k, P): P['exitNext'] = True
                elif P['held'] >= P['mb']: close_trade(S_, mk, C[k], T[k], 'timp', out, ev)
        if not S_.get('pos') and not S_.get('pend'):
            sg = signal(st, I, k)
            if sg: S_['pend'] = sg
        S_['lastTs'] = T[k]


def load(name, default):
    try:
        with open(os.path.join(STATE_DIR, name)) as f: return json.load(f)
    except Exception: return default
def save(name, obj):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(os.path.join(STATE_DIR, name), 'w') as f: json.dump(obj, f)


def migrate(L, m, tf, B):
    """Trecere de la pretul futures (Yahoo) la pretul CFD Capital.com: pozitiile deschise din laborator
    sunt rescalate cu raportul dintre cele doua preturi, ca sa nu apara castiguri/pierderi false."""
    key = m + '_' + tf
    sts = [L['s'][st['id']] for st in S if st['m'] == m and st['tf'] == tf and st['id'] in L['s']]
    if any(x.get('pos') or x.get('pend') for x in sts):
        Y = {b['t']: b['c'] for b in fetch(m, tf, None)}
        common = [b for b in B if b['t'] in Y]
        if not common: raise RuntimeError('migrare: nicio lumanare comuna Yahoo/Capital')
        r = common[-1]['c'] / Y[common[-1]['t']]
        for x in sts:
            for d in (x.get('pos'), x.get('pend')):
                if not d: continue
                for f in ('e', 'stop', 'best', 'tgt', 'trail'):
                    if d.get(f) is not None: d[f] = d[f] * r
        L.setdefault('migr', {})[key] = round(r, 6)
    L.setdefault('src', {})[key] = 'cap'


def run_lab(cap=None):
    """Proceseaza toate strategiile; intoarce (evenimente, preturi curente, erori)."""
    L = load('lab_state.json', dict(start=NOW, s={}))
    feeds, errs, out, ev = {}, [], [], []
    for st in S:
        key = st['m'] + '_' + st['tf']
        try:
            if key not in feeds:
                B = fetch(st['m'], st['tf'], cap)
                if len(B) < 260: raise RuntimeError('date putine %d' % len(B))
                if src_of(st['m'], st['tf'], cap) == 'cap' and L.get('src', {}).get(key) != 'cap': migrate(L, st['m'], st['tf'], B)
                feeds[key] = Ind(B)
            I = feeds[key]
            if I is None: continue
            if st['id'] not in L['s']:
                L['s'][st['id']] = dict(lastTs=I.T[-1], pos=None, pend=None, r=dict(n=0, w=0, net=0, gross=0, eq=0, peak=0, dd=0, day={}))
            S_ = L['s'][st['id']]; S_['id'] = st['id']
            step(S_, st, I, MK[st['m']], out, ev)
        except Exception as e:
            errs.append(f'{key}: {e}'); feeds[key] = None
    L['last_run'] = NOW
    save('lab_state.json', L)
    if out:
        p = os.path.join(STATE_DIR, 'lab_trades.csv'); new = not os.path.exists(p)
        with open(p, 'a') as f:
            if new: f.write('strategie,directie,intrare,iesire,pret_intrare,pret_iesire,brut_pct,net_pct,motiv\n')
            f.write('\n'.join(out) + '\n')
    last_px = {k.split('_')[0]: v.C[-1] for k, v in feeds.items() if v is not None}
    return L, ev, last_px, errs
"""Laborator de strategii + alerte + executie DEMO — versiunea cloud (GitHub Actions, la 15 minute).
Logica e identica cu lab.js de pe Mac (verificata pe aceleasi date). NU tranzactioneaza pe cont real.
"""
import json, os, time, math, datetime as dt, urllib.request

STATE_DIR = os.environ.get('STATE_DIR', 'state')
NOW = int(time.time())

MK = {
    'BTC': dict(cost=0.00084, fin=0, src='bn', sym='BTCUSDT'),
    'ETH': dict(cost=0.0012, fin=0, src='bn', sym='ETHUSDT'),
    'US100': dict(cost=0.0003, fin=0.00025, src='yh', sym='NQ%3DF'),
    'US500': dict(cost=0.0003, fin=0.00025, src='yh', sym='ES%3DF'),
    'GOLD': dict(cost=0.0004, fin=0.00025, src='yh', sym='GC%3DF'),
    'DAX': dict(cost=0.0003, fin=0.00025, src='yh', sym='%5EGDAXI'),
}
R = [
    ('US100', '15m', 'EMA', dict(a=9, b=21)), ('US100', '15m', 'EMA', dict(a=20, b=50)), ('US100', '5m', 'EMA', dict(a=50, b=200)),
    ('US100', '5m', 'BRK', dict(N=48, tm=3)), ('US100', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '1h', 'RSI2', dict(lo=5, hi=80, tl=100, mb=24, both=0)), ('US100', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '4h', 'SWEEP', dict(N=24, k=2, tl=100)),
    ('US500', '15m', 'EMA', dict(a=9, b=21)), ('US500', '5m', 'EMA', dict(a=50, b=200)), ('US500', '15m', 'SWEEP', dict(N=24, k=3, tl=100)),
    ('US500', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('US500', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US500', '4h', 'SWEEP', dict(N=24, k=2, tl=100)),
    ('GOLD', '15m', 'RSI2', dict(lo=5, hi=80, tl=100, mb=12, both=1)), ('GOLD', '15m', 'BOLL', dict(n=20, k=2, tl=200)),
    ('GOLD', '5m', 'RSI2', dict(lo=5, hi=80, tl=100, mb=12, both=1)), ('GOLD', '15m', 'EMA', dict(a=9, b=21)),
    ('BTC', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('BTC', '5m', 'BOLL', dict(n=20, k=2.5, tl=200)),
    ('BTC', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('BTC', '15m', 'EMA', dict(a=9, b=21)),
    ('ETH', '15m', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)), ('ETH', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '15m', 'EMA', dict(a=12, b=26)), ('US100', '15m', 'BRK', dict(N=48, tm=3)),
    ('US500', '15m', 'EMA', dict(a=8, b=21)), ('US500', '15m', 'BRK', dict(N=48, tm=3)), ('US500', '5m', 'BRK', dict(N=48, tm=3)),
    ('DAX', '15m', 'EMA', dict(a=9, b=21)), ('DAX', '15m', 'BRK', dict(N=48, tm=3)), ('DAX', '5m', 'BRK', dict(N=48, tm=3)),
    ('GOLD', '15m', 'BRK', dict(N=48, tm=3)),
]
def sid(m, tf, fam, p): return f"{m}_{tf}_{fam}_" + '-'.join(str(v) for v in p.values())
S = [dict(id=sid(*r), m=r[0], tf=r[1], fam=r[2], p=r[3]) for r in R]
# Strategiile de ALERTA (notificare la fiecare semnal) si cea executata AUTOMAT pe DEMO
ALERT_IDS = ['US100_1h_RSI2_5-80-100-24-0', 'US100_4h_RSI2_10-70-200-24-1', 'US500_4h_RSI2_10-70-200-24-1',
             'US100_4h_SWEEP_24-2-100', 'US500_4h_SWEEP_24-2-100', 'US100_15m_EMA_9-21']
DEMO_ID = 'US100_15m_EMA_9-21'
TFSEC = {'5m': 300, '15m': 900, '1h': 3600, '4h': 14400}


# ---------------- date ----------------
def http_json(url, headers=None, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers or {'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(3 * (k + 1))


def fetch(m, tf):
    mk = MK[m]
    if mk['src'] == 'bn':
        j = http_json(f"https://data-api.binance.vision/api/v3/klines?symbol={mk['sym']}&interval={tf}&limit=1000")
        B = [dict(t=k[0] // 1000, o=float(k[1]), h=float(k[2]), l=float(k[3]), c=float(k[4]), v=float(k[5])) for k in j]
        return [b for b in B if b['t'] + TFSEC[tf] <= NOW]
    iv = '1h' if tf == '4h' else tf
    rg = {'5m': '5d', '15m': '30d', '1h': '90d', '4h': '180d'}[tf]
    j = http_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{mk['sym']}?interval={iv}&range={rg}")['chart']['result'][0]
    z = j['indicators']['quote'][0]; B = []
    for i, t in enumerate(j['timestamp']):
        if None in (z['open'][i], z['high'][i], z['low'][i], z['close'][i]): continue
        B.append(dict(t=t, o=z['open'][i], h=z['high'][i], l=z['low'][i], c=z['close'][i], v=z['volume'][i] or 1))
    if tf != '4h': return [b for b in B if b['t'] + TFSEC[tf] <= NOW]
    g = {}
    for b in B: g.setdefault(b['t'] // 14400 * 14400, []).append(b)
    return [dict(t=k, o=a[0]['o'], h=max(x['h'] for x in a), l=min(x['l'] for x in a), c=a[-1]['c'], v=sum(x['v'] for x in a))
            for k, a in sorted(g.items()) if k + 14400 <= NOW]


# ---------------- indicatori ----------------
def sma_arr(v, n):
    o = [math.nan] * len(v); s = 0.0
    for i, x in enumerate(v):
        s += x
        if i >= n: s -= v[i - n]
        if i >= n - 1: o[i] = s / n
    return o
def ema_arr(v, n):
    a = 2 / (n + 1); o = []; e = v[0]
    for i, x in enumerate(v): e = a * x + (1 - a) * e if i else v[0]; o.append(e)
    return o
def rsi2(c):
    o = [math.nan] * len(c); up = dn = 0.0
    for i in range(1, len(c)):
        d = c[i] - c[i - 1]
        up = max(d, 0) if i == 1 else 0.5 * max(d, 0) + 0.5 * up
        dn = max(-d, 0) if i == 1 else 0.5 * max(-d, 0) + 0.5 * dn
        o[i] = 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
    return o
def std_arr(v, n):
    o = [math.nan] * len(v)
    for i in range(n - 1, len(v)):
        w = v[i - n + 1:i + 1]; m = sum(w) / n; o[i] = math.sqrt(sum((x - m) ** 2 for x in w) / (n - 1))
    return o
def roll(v, n, f):
    o = [math.nan] * len(v)
    for i in range(n, len(v)): o[i] = f(v[i - n:i])
    return o
def ny_day(t): return dt.datetime.utcfromtimestamp(t - 5 * 3600).strftime('%Y-%m-%d')


class Ind:
    def __init__(s, B):
        s.T = [b['t'] for b in B]; s.O = [b['o'] for b in B]; s.H = [b['h'] for b in B]; s.L = [b['l'] for b in B]; s.C = [b['c'] for b in B]
        C, H, L = s.C, s.H, s.L
        tr = [H[i] - L[i] if i == 0 else max(H[i] - L[i], abs(H[i] - C[i - 1]), abs(L[i] - C[i - 1])) for i in range(len(C))]
        s.atr = sma_arr(tr, 24); s.rsi = rsi2(C); s.cache = {}
        s.vwap = []; pv = vv = 0.0; day = None
        for b in B:
            d = ny_day(b['t'])
            if d != day: day, pv, vv = d, 0.0, 0.0
            tp = (b['h'] + b['l'] + b['c']) / 3; pv += tp * (b['v'] or 1); vv += (b['v'] or 1); s.vwap.append(pv / vv)
    def get(s, key, fn):
        if key not in s.cache: s.cache[key] = fn()
        return s.cache[key]
    def sma(s, n): return s.get('s%d' % n, lambda: sma_arr(s.C, n))
    def ema(s, n): return s.get('e%d' % n, lambda: ema_arr(s.C, n))
    def hh(s, n): return s.get('hh%d' % n, lambda: roll(s.H, n, max))
    def ll(s, n): return s.get('ll%d' % n, lambda: roll(s.L, n, min))
    def sd(s, n): return s.get('sd%d' % n, lambda: std_arr(s.C, n))


def nan(x): return x is None or (isinstance(x, float) and math.isnan(x))


def signal(st, I, i):
    p, C, a = st['p'], I.C, I.atr[i]
    if nan(a): return None
    f = st['fam']
    if f == 'RSI2':
        s, r = I.sma(p['tl'])[i], I.rsi[i]
        if nan(s): return None
        if C[i] > s and r < p['lo']: return dict(dir=1, mb=p['mb'])
        if p['both'] and C[i] < s and r > 100 - p['lo']: return dict(dir=-1, mb=p['mb'])
    elif f == 'BOLL':
        m, sd, s = I.sma(p['n'])[i], I.sd(p['n'])[i], I.sma(p['tl'])[i]
        if nan(sd) or nan(s): return None
        if C[i] < m - p['k'] * sd and C[i] > s: return dict(dir=1, mb=48)
        if C[i] > m + p['k'] * sd and C[i] < s: return dict(dir=-1, mb=48)
    elif f == 'EMA':
        if i < p['b']: return None
        ea, eb = I.ema(p['a']), I.ema(p['b'])
        if ea[i] > eb[i] and ea[i - 1] <= eb[i - 1]: return dict(dir=1, stop=C[i] - 3 * a, mb=500)
        if ea[i] < eb[i] and ea[i - 1] >= eb[i - 1]: return dict(dir=-1, stop=C[i] + 3 * a, mb=500)
    elif f == 'BRK':
        hh, ll = I.hh(p['N'])[i], I.ll(p['N'])[i]
        if nan(hh): return None
        if C[i] > hh: return dict(dir=1, stop=C[i] - p['tm'] * a, trail=p['tm'] * a, mb=200)
        if C[i] < ll: return dict(dir=-1, stop=C[i] + p['tm'] * a, trail=p['tm'] * a, mb=200)
    elif f == 'SWEEP':
        lo, hi, s = I.ll(p['N'])[i], I.hh(p['N'])[i], I.sma(p['tl'])[i]
        if nan(lo) or nan(s): return None
        if I.L[i] < lo and C[i] > lo and C[i] > s:
            stp = I.L[i] - 0.1 * a; return dict(dir=1, stop=stp, tgt=C[i] + p['k'] * (C[i] - stp), mb=48)
        if I.H[i] > hi and C[i] < hi and C[i] < s:
            stp = I.H[i] + 0.1 * a; return dict(dir=-1, stop=stp, tgt=C[i] - p['k'] * (stp - C[i]), mb=48)
    elif f == 'VWAPDEV':
        if not a: return None
        dev = (C[i] - I.vwap[i]) / a
        if dev < -p['k']: return dict(dir=1, stop=C[i] - 2 * a, mb=96)
        if dev > p['k']: return dict(dir=-1, stop=C[i] + 2 * a, mb=96)
    return None


def exit_signal(st, I, k, pos):
    p, C, f = st['p'], I.C, st['fam']
    if f == 'RSI2': return I.rsi[k] > p['hi'] if pos['dir'] == 1 else I.rsi[k] < 100 - p['hi']
    if f == 'BOLL': m = I.sma(p['n'])[k]; return C[k] >= m if pos['dir'] == 1 else C[k] <= m
    if f == 'EMA': ea, eb = I.ema(p['a']), I.ema(p['b']); return ea[k] < eb[k] if pos['dir'] == 1 else ea[k] > eb[k]
    if f == 'VWAPDEV': return C[k] >= I.vwap[k] if pos['dir'] == 1 else C[k] <= I.vwap[k]
    return False


def close_trade(S_, mk, px, t, why, out, ev):
    pos = S_['pos']; gross = pos['dir'] * (px / pos['e'] - 1)
    net = gross - mk['cost'] - (pos['nights'] * mk['fin'] if pos['dir'] == 1 else 0)
    r = S_['r']; r['n'] += 1; r['w'] += net > 0; r['net'] += net; r['gross'] += gross; r['eq'] += net
    r['peak'] = max(r['peak'], r['eq']); r['dd'] = min(r['dd'], r['eq'] - r['peak'])
    d = dt.datetime.utcfromtimestamp(t).strftime('%Y-%m-%d'); r.setdefault('day', {}); r['day'][d] = r['day'].get(d, 0) + 1
    iso = lambda x: dt.datetime.utcfromtimestamp(x).strftime('%Y-%m-%dT%H:%M:%SZ')
    out.append(','.join([S_['id'], 'LONG' if pos['dir'] == 1 else 'SHORT', iso(pos['et']), iso(t), f"{pos['e']:.4f}", f"{px:.4f}",
                         f"{gross * 100:.4f}", f"{net * 100:.4f}", why]))
    ev.append(dict(id=S_['id'], kind='CLOSE', dir=pos['dir'], t=t, px=px, net=net, why=why))
    S_['pos'] = None


def step(S_, st, I, mk, out, ev):
    O, H, L, C, T = I.O, I.H, I.L, I.C, I.T
    for k in range(len(T)):
        if T[k] <= S_['lastTs']: continue
        if S_.get('pend'):
            S_['pos'] = dict(e=O[k], et=T[k], held=0, nights=0, best=O[k], **S_['pend']); S_['pend'] = None
            ev.append(dict(id=S_['id'], kind='OPEN', dir=S_['pos']['dir'], t=T[k], px=O[k], stop=S_['pos'].get('stop'), tgt=S_['pos'].get('tgt')))
        elif S_.get('pos'):
            if S_['pos'].get('exitNext'): close_trade(S_, mk, O[k], T[k], 'semnal', out, ev)
            else:
                S_['pos']['held'] += 1
                if k and ny_day(T[k]) != ny_day(T[k - 1]): S_['pos']['nights'] += 1
        P = S_.get('pos')
        if P:
            done = False
            if P.get('stop') is not None and ((P['dir'] == 1 and L[k] <= P['stop']) or (P['dir'] == -1 and H[k] >= P['stop'])):
                close_trade(S_, mk, min(O[k], P['stop']) if P['dir'] == 1 else max(O[k], P['stop']), T[k], 'stop', out, ev); done = True
            elif P.get('tgt') is not None and ((P['dir'] == 1 and H[k] >= P['tgt']) or (P['dir'] == -1 and L[k] <= P['tgt'])):
                close_trade(S_, mk, max(O[k], P['tgt']) if P['dir'] == 1 else min(O[k], P['tgt']), T[k], 'tinta', out, ev); done = True
            if not done:
                if P.get('trail'):
                    P['best'] = max(P['best'], C[k]) if P['dir'] == 1 else min(P['best'], C[k])
                    ns = P['best'] - P['dir'] * P['trail']; P['stop'] = max(P['stop'], ns) if P['dir'] == 1 else min(P['stop'], ns)
                if exit_signal(st, I, k, P): P['exitNext'] = True
                elif P['held'] >= P['mb']: close_trade(S_, mk, C[k], T[k], 'timp', out, ev)
        if not S_.get('pos') and not S_.get('pend'):
            sg = signal(st, I, k)
            if sg: S_['pend'] = sg
        S_['lastTs'] = T[k]


def load(name, default):
    try:
        with open(os.path.join(STATE_DIR, name)) as f: return json.load(f)
    except Exception: return default
def save(name, obj):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(os.path.join(STATE_DIR, name), 'w') as f: json.dump(obj, f)


def run_lab():
    """Proceseaza toate strategiile; intoarce (evenimente, preturi curente, erori)."""
    L = load('lab_state.json', dict(start=NOW, s={}))
    feeds, errs, out, ev = {}, [], [], []
    for st in S:
        key = st['m'] + '_' + st['tf']
        try:
            if key not in feeds:
                B = fetch(st['m'], st['tf'])
                if len(B) < 260: raise RuntimeError('date putine %d' % len(B))
                feeds[key] = Ind(B)
            I = feeds[key]
            if I is None: continue
            if st['id'] not in L['s']:
                L['s'][st['id']] = dict(lastTs=I.T[-1], pos=None, pend=None, r=dict(n=0, w=0, net=0, gross=0, eq=0, peak=0, dd=0, day={}))
            S_ = L['s'][st['id']]; S_['id'] = st['id']
            step(S_, st, I, MK[st['m']], out, ev)
        except Exception as e:
            errs.append(f'{key}: {e}'); feeds[key] = None
    L['last_run'] = NOW
    save('lab_state.json', L)
    if out:
        p = os.path.join(STATE_DIR, 'lab_trades.csv'); new = not os.path.exists(p)
        with open(p, 'a') as f:
            if new: f.write('strategie,directie,intrare,iesire,pret_intrare,pret_iesire,brut_pct,net_pct,motiv\n')
            f.write('\n'.join(out) + '\n')
    last_px = {k.split('_')[0]: v.C[-1] for k, v in feeds.items() if v is not None}
    return L, ev, last_px, errs
