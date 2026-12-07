"""Scanner de piete + perspectiva statistica (din 07.12.2026). Rulat din bucla, o data pe ora.
Pentru fiecare instrument: trend (fata de mediile de 50/200 ore), RSI2 si RSI14, volatilitate (ATR si percentila ei),
miscarea pe 24h si 5 zile, sentimentul clientilor Capital.com, si o perspectiva pe 24h construita din istoricul de ~3 ani:
din toate momentele trecute cu aceeasi stare (trend + zona RSI), cat de des a crescut pretul in urmatoarele 24h si cu cat.
Plus Fear & Greed (crypto: alternative.me; actiuni: CNN, daca raspunde). Scrie state/scanner.json si adauga in state/sentiment.csv.
Nu deschide pozitii. ATENTIE: perspectiva e statistica (frecvente din trecut), nu o certitudine."""
import csv, datetime as dt, gzip, json, math, os, time, urllib.request
import engine
from engine import STATE_DIR, ema_arr, rsi2, sma_arr

EPICS = ['US100', 'US500', 'US30', 'DE40', 'UK100', 'GOLD', 'SILVER', 'OIL_CRUDE', 'EURUSD', 'GBPUSD', 'USDJPY', 'BTCUSD']
H = 24   # orizontul perspectivei, in ore


def rsi_n(c, n): return engine.rsi_n(c, n)


def atr_arr(B, n=14):
    tr = [B[i]['h'] - B[i]['l'] if i == 0 else max(B[i]['h'] - B[i]['l'], abs(B[i]['h'] - B[i - 1]['c']), abs(B[i]['l'] - B[i - 1]['c'])) for i in range(len(B))]
    o, a = [], tr[0]
    for x in tr: a = a + (x - a) / n; o.append(a)
    return o


def state_of(c, s50, s200, r2):
    tr = 'sus' if c > s200 and s50 > s200 else 'jos' if c < s200 and s50 < s200 else 'mixt'
    rz = 'foarte jos' if r2 < 10 else 'jos' if r2 < 30 else 'sus' if r2 > 70 else 'foarte sus' if r2 > 90 else 'neutru'
    if r2 > 90: rz = 'foarte sus'
    return tr, rz


def hist_file(epic):
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', f'{epic}_1h.csv.gz')
    if not os.path.exists(f): return []
    with gzip.open(f, 'rt') as fh:
        return [dict(t=int(r['t']), o=float(r['o']), h=float(r['h']), l=float(r['l']), c=float(r['c'])) for r in csv.DictReader(fh)]


def outlook(B):
    """Frecventele din istoric pentru fiecare stare (trend, zona RSI2): P(sus in 24h), randament median si intervalul 10-90%."""
    C = [b['c'] for b in B]; s50, s200, r2 = sma_arr(C, 50), sma_arr(C, 200), rsi2(C); T = [b['t'] for b in B]
    idx = {b['t']: i for i, b in enumerate(B)}; G = {}
    for i in range(200, len(B)):
        j = idx.get(T[i] + H * 3600)
        if j is None:
            for k in range(1, 4):                       # weekend / pauze: urmatoarea lumanare disponibila
                j = idx.get(T[i] + (H + k) * 3600)
                if j is not None: break
        if j is None or math.isnan(s200[i]) or math.isnan(r2[i]): continue
        G.setdefault(state_of(C[i], s50[i], s200[i], r2[i]), []).append(100 * (C[j] / C[i] - 1))
    out = {}
    for k, v in G.items():
        v = sorted(v); n = len(v)
        if n < 30: continue
        out[k] = dict(n=n, p_sus=round(100 * sum(x > 0 for x in v) / n, 1), med=round(v[n // 2], 2), p10=round(v[n // 10], 2), p90=round(v[9 * n // 10], 2))
    return out


def http_json(url, hdr=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', **(hdr or {})})
    with urllib.request.urlopen(req, timeout=20) as r: return json.loads(r.read())


def fear_greed():
    fg = {}
    try:
        j = http_json('https://api.alternative.me/fng/?limit=1')['data'][0]; fg['crypto'] = dict(v=int(j['value']), txt=j['value_classification'])
    except Exception as e: fg['crypto_err'] = str(e)[:80]
    try:
        j = http_json('https://production.dataviz.cnn.io/index/fearandgreed/graphdata', {'Referer': 'https://edition.cnn.com/'})['fear_and_greed']
        fg['actiuni'] = dict(v=round(float(j['score'])), txt=j['rating'])
    except Exception as e: fg['actiuni_err'] = str(e)[:80]
    return fg


def run(dm):
    now = int(time.time()); rows = []; errs = []
    for epic in EPICS:
        try:
            j = dm._req('GET', f'/api/v1/prices/{epic}?resolution=HOUR&max=400')[0]
            mid = lambda p: (float(p['bid']) + float(p['ask'])) / 2 if p.get('ask') is not None else float(p['bid'])
            B = [dict(t=int(dt.datetime.strptime(p['snapshotTimeUTC'][:19], '%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp()),
                      o=mid(p['openPrice']), h=mid(p['highPrice']), l=mid(p['lowPrice']), c=mid(p['closePrice'])) for p in j.get('prices', [])]
            B.sort(key=lambda b: b['t'])
            C = [b['c'] for b in B]; i = len(C) - 1
            s50, s200, r2, r14, atr = sma_arr(C, 50)[i], sma_arr(C, 200)[i], rsi2(C)[i], rsi_n(C, 14)[i], atr_arr(B)
            ap = round(100 * sum(a <= atr[i] for a in atr[-300:]) / len(atr[-300:]))
            tr, rz = state_of(C[i], s50, s200, r2)
            ol = outlook(hist_file(epic)).get((tr, rz))
            sent = None
            try:
                s = dm._req('GET', f'/api/v1/clientsentiment/{epic}')[0]
                sent = dict(long=float(s.get('longPositionPercentage')), short=float(s.get('shortPositionPercentage')))
            except Exception: pass
            ch = lambda n: round(100 * (C[i] / C[max(0, i - n)] - 1), 2)
            rows.append(dict(epic=epic, pret=C[i], trend=tr, rsi2=round(r2, 1), rsi14=round(r14, 1), zona=rz, atr_pct=round(100 * atr[i] / C[i], 3), atr_perc=ap,
                             ch24=ch(24), ch120=ch(120), fata_de_200=round(100 * (C[i] / s200 - 1), 2), sentiment=sent, perspectiva=ol))
        except Exception as e:
            errs.append(f'{epic}: {str(e)[:80]}')
        time.sleep(0.2)
    out = dict(t=now, randuri=rows, fear_greed=fear_greed(), erori=errs, orizont_h=H)
    engine.save('scanner.json', out)
    p = os.path.join(STATE_DIR, 'sentiment.csv'); new = not os.path.exists(p)
    with open(p, 'a', newline='') as f:
        w = csv.writer(f)
        if new: w.writerow(['t', 'epic', 'pret', 'long_pct', 'rsi2', 'trend'])
        for r in rows:
            if r['sentiment']: w.writerow([now, r['epic'], r['pret'], r['sentiment']['long'], r['rsi2'], r['trend']])
    return out


if __name__ == '__main__':
    import capital_demo
    o = run(capital_demo.Demo().login())
    print(len(o['randuri']), 'piete', o['fear_greed'], o['erori'])
