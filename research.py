"""Cercetare + pipeline (din 07.12.2026).

Pentru fiecare strategie din engine.S:
  1. BACKTEST pe istoric lung (perioada de antrenament = primele 70% din date)
  2. OUT OF SAMPLE pe ultimele 30% (date pe care strategia nu a fost reglata)
  3. FORWARD = paper trading live in laborator (state/lab_trades.csv)
  4. CANDIDAT = a trecut si forward-ul + Monte Carlo
  5. LIVE = doar manual (Bogdan decide; se seteaza in state/pipeline.json cu "live": true)
Pragurile sunt fixate dinainte, in gates.json. Rezultatele: state/research.json, state/pipeline.json, site/ (dashboard).
"""
import json, os, math, random, time, datetime as dt, csv
import engine
from engine import MK, S, Ind, step, http_json, load, save, NOW

GATES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gates.json')))
STAGES = ['IDEE', 'BACKTEST', 'OUT_OF_SAMPLE', 'FORWARD', 'CANDIDAT', 'LIVE']
TFSEC = engine.TFSEC
BT_EVERY = 20 * 3600          # backtestul complet se reface cel mult o data la 20 de ore


# ---------------- istoric lung ----------------
def hist_binance(sym, tf, n):
    out, end = [], None
    while len(out) < n:
        url = f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={tf}&limit=1000" + (f"&endTime={end}" if end else '')
        j = http_json(url)
        if not j: break
        B = [dict(t=k[0] // 1000, o=float(k[1]), h=float(k[2]), l=float(k[3]), c=float(k[4]), v=float(k[5])) for k in j]
        out = B + out; end = j[0][0] - 1
        if len(j) < 1000: break
    out = {b['t']: b for b in out}
    return [out[t] for t in sorted(out) if t + TFSEC[tf] <= NOW][-n:]


def hist_yahoo(sym, tf):
    iv = '1h' if tf == '4h' else tf
    rg = {'5m': '60d', '15m': '60d', '1h': '730d', '4h': '730d'}[tf]
    j = http_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval={iv}&range={rg}")['chart']['result'][0]
    z = j['indicators']['quote'][0]; B = []
    for i, t in enumerate(j['timestamp']):
        if None in (z['open'][i], z['high'][i], z['low'][i], z['close'][i]): continue
        B.append(dict(t=t, o=z['open'][i], h=z['high'][i], l=z['low'][i], c=z['close'][i], v=z['volume'][i] or 1))
    if tf != '4h': return [b for b in B if b['t'] + TFSEC[tf] <= NOW]
    g = {}
    for b in B: g.setdefault(b['t'] // 14400 * 14400, []).append(b)
    return [dict(t=k, o=a[0]['o'], h=max(x['h'] for x in a), l=min(x['l'] for x in a), c=a[-1]['c'], v=sum(x['v'] for x in a))
            for k, a in sorted(g.items()) if k + 14400 <= NOW]


HIST_VER = 'cap3y-fin'   # schimba valoarea ca sa refaci backtestul imediat (de ex. dupa ce se descarca istoric nou)


def hist_cap_file(epic, tf):
    """Istoric lung descarcat de la Capital.com (workflow 'Istoric preturi', fisierele data/<EPIC>_<TF>.csv.gz)."""
    import gzip
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', f"{epic}_{'1h' if tf == '4h' else tf}.csv.gz")
    if not os.path.exists(f): return None
    with gzip.open(f, 'rt') as fh:
        B = [dict(t=int(x['t']), o=float(x['o']), h=float(x['h']), l=float(x['l']), c=float(x['c']), v=float(x['v'] or 1)) for x in csv.DictReader(fh)]
    if tf != '4h': return [b for b in B if b['t'] + TFSEC[tf] <= NOW]
    g = {}
    for b in B: g.setdefault(b['t'] // 14400 * 14400, []).append(b)
    return [dict(t=k, o=a[0]['o'], h=max(x['h'] for x in a), l=min(x['l'] for x in a), c=a[-1]['c'], v=sum(x['v'] for x in a))
            for k, a in sorted(g.items()) if k + 14400 <= NOW]


def history(m, tf):
    mk = MK[m]
    if mk.get('epic'):
        B = hist_cap_file(mk['epic'], tf)
        if B and len(B) >= 500: return B
    if mk['src'] == 'bn':
        return hist_binance(mk['sym'], tf, {'5m': 20000, '15m': 20000, '1h': 8760, '4h': 4400}[tf])
    return hist_yahoo(mk['sym'], tf)


# ---------------- simulare + metrici ----------------
def simulate(st, I):
    S_ = dict(id=st['id'], lastTs=-1, pos=None, pend=None, r=dict(n=0, w=0, net=0, gross=0, eq=0, peak=0, dd=0, day={}))
    out = []
    step(S_, st, I, MK[st['m']], out, [])
    tr = []
    for line in out:
        f = line.split(',')
        tr.append(dict(et=f[2], xt=f[3], net=float(f[7])))      # net in %, dupa costuri
    return tr


def ts(iso): return int(dt.datetime.strptime(iso, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp())


def max_dd(xs):
    eq = peak = dd = 0.0
    for x in xs:
        eq += x; peak = max(peak, eq); dd = max(dd, peak - eq)
    return dd


def monte_carlo(nets, runs=2000, q=0.95, seed=7):
    """Amesteca ordinea tranzactiilor de multe ori: caderea maxima 'realista' (percentila 95)."""
    if len(nets) < 5: return None
    rnd = random.Random(seed); xs = list(nets); dds = []
    for _ in range(runs):
        rnd.shuffle(xs); dds.append(max_dd(xs))
    dds.sort(); return round(dds[int(q * (len(dds) - 1))], 2)


def metrics(trades, closes=None):
    nets = [t['net'] for t in trades]; n = len(nets)
    if not n: return dict(n=0)
    pos = sum(x for x in nets if x > 0); neg = -sum(x for x in nets if x < 0)
    mean = sum(nets) / n
    down = math.sqrt(sum(min(x, 0) ** 2 for x in nets) / n)
    r = dict(n=n, win=round(100 * sum(x > 0 for x in nets) / n, 1), net=round(sum(nets), 2),
             pf=round(pos / neg, 2) if neg else (99.0 if pos else 0.0), dd=round(max_dd(nets), 2),
             sortino=round(mean / down, 3) if down else (9.9 if mean > 0 else 0.0),
             best=round(max(nets), 2), net_fara_best=round(sum(nets) - max(nets), 2))
    if closes and len(closes) > 1:
        hold = 100 * (closes[-1] / closes[0] - 1)
        hdd = max_dd([100 * (closes[i] / closes[i - 1] - 1) for i in range(1, len(closes))])
        r.update(hold=round(hold, 2), hold_dd=round(hdd, 2))
        mine = r['net'] / max(r['dd'], 0.5); theirs = hold / max(hdd, 0.5)
        r['bate_hold'] = mine > theirs
    return r


def hold_cu_finantare(r, m, t0, t1):
    """Hold-ul pe CFD plateste finantare in fiecare noapte (si pentru weekend): o scadem, ca sa comparam corect."""
    if not r.get('n') or r.get('hold') is None: return r
    fin = MK[m].get('fin', 0) * 100 * (t1 - t0) / 86400
    r['hold_brut'] = r['hold']; r['hold'] = round(r['hold'] - fin, 2); r['finantare_hold'] = round(fin, 2)
    r['bate_hold'] = r['net'] / max(r['dd'], 0.5) > r['hold'] / max(r['hold_dd'], 0.5)
    return r


def check(r, g):
    """Intoarce lista de praguri picate (goala = a trecut)."""
    if not r.get('n'): return ['nicio tranzacție']
    bad = []
    if r['n'] < g['min_trades']: bad.append(f"{r['n']} tranzacții < {g['min_trades']}")
    if r['pf'] < g['min_pf']: bad.append(f"profit factor {r['pf']} < {g['min_pf']}")
    if r['dd'] > g['max_dd']: bad.append(f"cădere {r['dd']}% > {g['max_dd']}%")
    if g.get('min_net') is not None and r['net'] <= g['min_net']: bad.append(f"net {r['net']}% ≤ {g['min_net']}%")
    if g.get('min_sortino') is not None and r['sortino'] < g['min_sortino']: bad.append(f"Sortino {r['sortino']} < {g['min_sortino']}")
    if g.get('beat_hold') and r.get('bate_hold') is False: bad.append('nu bate hold-ul la același risc')
    if g.get('no_lucky') and r['net_fara_best'] <= 0: bad.append('profitul vine dintr-o singură tranzacție norocoasă')
    if g.get('max_mc_dd') is not None and r.get('mc_dd95') is not None and r['mc_dd95'] > g['max_mc_dd']:
        bad.append(f"Monte Carlo: cădere probabilă {r['mc_dd95']}% > {g['max_mc_dd']}%")
    return bad


def backtest_all():
    res, feeds, errs = {}, {}, []
    for st in S:
        key = st['m'] + '_' + st['tf']
        try:
            if key not in feeds:
                B = history(st['m'], st['tf'])
                if len(B) < 500: raise RuntimeError(f'istoric scurt ({len(B)} lumânări)')
                feeds[key] = (B, Ind(B))
            B, I = feeds[key]
            ref = st['p'].get('ref')                     # perechi (din 13.12.2026): pretul pietei de referinta
            if ref and ref not in getattr(I, 'refs', {}):
                Br = history(ref, st['tf']); engine.attach_ref(I, ref, [b['t'] for b in Br], [b['c'] for b in Br])
            cut = B[int(len(B) * GATES['is_share'])]['t']
            tr = simulate(st, I)
            ins = [t for t in tr if ts(t['et']) < cut]; oos = [t for t in tr if ts(t['et']) >= cut]
            cin = [b['c'] for b in B if b['t'] < cut]; cout = [b['c'] for b in B if b['t'] >= cut]
            day = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m-%d')
            res[st['id']] = dict(
                perioada=[day(B[0]['t']), day(cut), day(B[-1]['t'])], bars=len(B),
                is_=hold_cu_finantare(metrics(ins, cin), st['m'], B[0]['t'], cut), oos=hold_cu_finantare(metrics(oos, cout), st['m'], cut, B[-1]['t']),
                mc_dd95=monte_carlo([t['net'] for t in tr]),
                curba=[round(sum(x['net'] for x in tr[:i + 1]), 2) for i in range(len(tr))][-300:])
        except Exception as e:
            errs.append(f'{key}: {e}'); feeds[key] = feeds.get(key) or (None, None)
            if feeds[key][0] is None: res[st['id']] = dict(err=str(e))
    return res, errs


# ---------------- forward (paper trading live) ----------------
def forward_trades():
    p = os.path.join(engine.STATE_DIR, 'lab_trades.csv'); F = {}
    if not os.path.exists(p): return F
    with open(p) as f:
        for row in csv.DictReader(f):
            try: F.setdefault(row['strategie'], []).append(dict(et=row['intrare'], xt=row['iesire'], net=float(row['net_pct'])))
            except Exception: pass
    return F


# ---------------- pipeline ----------------
def advance(P, sid, stage, why):
    cur = P.get(sid, {})
    if cur.get('stage') == stage and cur.get('why') == why: return False
    changed = cur.get('stage') != stage
    hist = cur.get('istoric', [])
    if changed: hist = (hist + [dict(t=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M'), din=cur.get('stage'), in_=stage, motiv=why)])[-20:]
    P[sid] = dict(cur, stage=stage, why=why, since=cur.get('since') if not changed else NOW, istoric=hist)
    return changed


def run(force=False):
    R = load('research.json', {})
    errs = []
    if force or NOW - R.get('t', 0) > BT_EVERY or R.get('v') != HIST_VER:
        bt, errs = backtest_all()
        R = dict(t=NOW, bt=bt, errs=errs, v=HIST_VER)
        save('research.json', R)
    bt = R.get('bt', {})
    P = load('pipeline.json', {})
    F = forward_trades(); L = load('lab_state.json', dict(s={}))
    news = []
    for st in S:
        sid = st['id']; b = bt.get(sid, {}); fw_tr = F.get(sid, [])
        fw = metrics(fw_tr); fw['mc_dd95'] = monte_carlo([t['net'] for t in fw_tr])
        start = L.get('s', {}).get(sid) and L.get('start')
        fw['zile'] = round((NOW - (ts(fw_tr[0]['et']) if fw_tr else NOW)) / 86400, 1)
        P.setdefault(sid, {})['forward'] = fw
        P[sid].update(m=st['m'], tf=st['tf'], fam=st['fam'], p=st['p'], demo=sid in engine.DEMO_IDS)
        if P[sid].get('live'):                      # decizie manuala, nu o atingem
            advance(P, sid, 'LIVE', 'pornit manual cu bani reali'); continue
        if not b or b.get('err'):
            advance(P, sid, 'IDEE', 'fără istoric pentru backtest' + (f" ({b['err']})" if b.get('err') else '')); continue
        P[sid]['backtest'] = b['is_']; P[sid]['oos'] = b['oos']; P[sid]['mc_dd95_bt'] = b.get('mc_dd95'); P[sid]['perioada'] = b.get('perioada')
        bad = check(b['is_'], GATES['backtest'])
        if bad: advance(P, sid, 'BACKTEST', 'respinsă: ' + '; '.join(bad)); P[sid]['respinsa'] = True; continue
        bad = check(b['oos'], GATES['oos'])
        if bad: advance(P, sid, 'OUT_OF_SAMPLE', 'respinsă: ' + '; '.join(bad)); P[sid]['respinsa'] = True; continue
        P[sid]['respinsa'] = False
        g = GATES['forward']
        bad = check(fw, g)
        if fw.get('zile', 0) < g['min_days']: bad.append(f"doar {fw.get('zile', 0)} zile de forward < {g['min_days']}")
        if not bad:
            if advance(P, sid, 'CANDIDAT', 'a trecut backtest, out of sample, forward și Monte Carlo'): news.append(sid)
        elif fw.get('n', 0) >= g['min_trades'] and fw.get('net', 0) < 0:
            advance(P, sid, 'FORWARD', 'respinsă în forward: ' + '; '.join(bad)); P[sid]['respinsa'] = True
        else:
            advance(P, sid, 'FORWARD', 'în paper trading: ' + '; '.join(bad))
    # strategii scoase din laborator
    for sid in list(P):
        if sid not in {s['id'] for s in S}: P[sid]['scoasa'] = True
    save('pipeline.json', P)
    return P, R, news, errs


if __name__ == '__main__':
    import sys
    P, R, news, errs = run(force='--force' in sys.argv)
    cnt = {}
    for v in P.values():
        if v.get('scoasa'): continue
        k = v['stage'] + (' (respinsă)' if v.get('respinsa') else ''); cnt[k] = cnt.get(k, 0) + 1
    print(json.dumps(cnt, ensure_ascii=False, indent=1))
    if errs: print('ERORI:', errs)
    if news:
        try:
            import run as runner
            meta = load('meta.json', {})
            runner.notify('## 🎯 Strategii noi în stadiul CANDIDAT\n' + '\n'.join(f'- **{s}**' for s in news) +
                          '\n\nAu trecut backtest, out of sample, forward și Monte Carlo. Decizia de LIVE e a ta.', meta)
            save('meta.json', meta)
        except Exception as e: print('notificare esuata', e)
