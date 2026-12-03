"""Executie AUTOMATA pe contul DEMO Capital.com pentru o singura strategie (US100 trend 15m).
Siguranta: adresa serverului DEMO e fixata in cod; doar instrumentul US100; marime plafonata; limita de ordine pe zi.
Cheile vin DOAR din secretele GitHub (CAP_API_KEY, CAP_IDENTIFIER, CAP_PASSWORD) si nu sunt scrise nicaieri.
"""
import json, os, time, urllib.request, urllib.error

BASE = 'https://demo-api-capital.backend-capital.com'   # DEMO — nu se schimba niciodata in cont real
EPIC = 'US100'
RISK_PCT = 0.01          # risc maxim 1% din cont pe tranzactie (pana la stop)
MAX_LEVERAGE = 3.0       # expunere maxima = 3x soldul contului
DAILY_LOSS_LIMIT = 0.03  # -3% in ziua curenta -> fara intrari noi pana maine
WEEKLY_LOSS_LIMIT = 0.06 # -6% in saptamana curenta -> fara intrari noi pana luni
MAX_SIZE = 5.0           # plafon tehnic absolut (contracte)
MAX_OPENS_PER_DAY = 8


class DemoError(Exception): pass


class Demo:
    def __init__(self):
        self.key, self.ident, self.pwd = (os.environ.get(k, '') for k in ('CAP_API_KEY', 'CAP_IDENTIFIER', 'CAP_PASSWORD'))
        if not (self.key and self.ident and self.pwd): raise DemoError('lipsesc secretele CAP_API_KEY / CAP_IDENTIFIER / CAP_PASSWORD')
        self.h = {}

    def _req(self, method, path, body=None, auth=True):
        hdr = {'X-CAP-API-KEY': self.key, 'Content-Type': 'application/json'}
        if auth: hdr.update(self.h)
        req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, headers=hdr, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read() or b'{}'), r.headers
        except urllib.error.HTTPError as e:
            raise DemoError(f'{method} {path}: HTTP {e.code} {e.read()[:200]!r}')

    def login(self):
        _, hd = self._req('POST', '/api/v1/session', dict(identifier=self.ident, password=self.pwd, encryptedPassword=False), auth=False)
        self.h = {'CST': hd['CST'], 'X-SECURITY-TOKEN': hd['X-SECURITY-TOKEN']}
        return self

    def balance(self):
        j, _ = self._req('GET', '/api/v1/accounts')
        a = next((x for x in j['accounts'] if x.get('preferred')), j['accounts'][0])
        return float(a['balance']['balance']), a.get('currency', 'EUR')

    def market(self, epic):
        j, _ = self._req('GET', f'/api/v1/markets/{epic}')
        snap = j['snapshot']; rules = j.get('dealingRules', {})
        return dict(bid=float(snap['bid']), offer=float(snap['offer']), lot=float(j.get('instrument', {}).get('lotSize') or 1),
                    min_size=float(rules.get('minDealSize', {}).get('value', 0.01)),
                    step=float(rules.get('minSizeIncrement', {}).get('value', 0.01)))

    def positions(self):
        j, _ = self._req('GET', '/api/v1/positions')
        return [p for p in j.get('positions', []) if p['market']['epic'] == EPIC]

    def open(self, direction, size, stop_level=None):
        body = dict(epic=EPIC, direction='BUY' if direction == 1 else 'SELL', size=size, guaranteedStop=False)
        if stop_level: body['stopLevel'] = round(stop_level, 1)
        j, _ = self._req('POST', '/api/v1/positions', body)
        time.sleep(1)
        c, _ = self._req('GET', f"/api/v1/confirms/{j['dealReference']}")
        if c.get('dealStatus') != 'ACCEPTED': raise DemoError('ordin respins: ' + json.dumps(c)[:300])
        deal = (c.get('affectedDeals') or [{}])[0].get('dealId') or c.get('dealId')
        return dict(dealId=deal, level=float(c.get('level') or 0), size=size)

    def close(self, deal_id):
        j, _ = self._req('DELETE', f'/api/v1/positions/{deal_id}')
        time.sleep(1)
        try:
            c, _ = self._req('GET', f"/api/v1/confirms/{j['dealReference']}")
            return float(c.get('level') or 0)
        except Exception:
            return 0.0


def size_for(dm, price_usd, stop):
    """Marimea dupa risc: pierderea pana la stop = RISK_PCT din sold; expunerea plafonata la MAX_LEVERAGE x sold.
    Creste automat odata cu soldul (capitalizare)."""
    bal, cur = dm.balance()
    fx = 1.0
    if cur == 'EUR':
        try: e = dm.market('EURUSD'); fx = (e['bid'] + e['offer']) / 2
        except Exception: fx = 1.08
    m = dm.market(EPIC)
    dist = abs(price_usd - stop) if stop else price_usd * 0.01
    by_risk = bal * RISK_PCT * fx / (dist * m['lot'])
    by_lev = bal * MAX_LEVERAGE * fx / (price_usd * m['lot'])
    raw = min(by_risk, by_lev, MAX_SIZE)
    sz = max(m['min_size'], int(raw / m['step']) * m['step'])
    risk_pct = sz * dist * m['lot'] / fx / bal * 100
    return round(sz, 4), round(risk_pct, 2), bal


def sync(events, lab_pos, demo_state, now, log):
    """Oglindeste pe DEMO intrarile/iesirile strategiei. Intoarce mesaje pentru notificare."""
    msgs = []
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    if 'armed_at' not in demo_state:
        demo_state.update(armed_at=now, deal=None, opens={})       # pornim curat: doar semnale NOI
        msgs.append('🤖 Execuția automată pe DEMO e activă pentru US100 trend 15m. Aștept primul semnal nou.')
    try:
        dm = Demo().login()
    except DemoError as e:
        log(f'DEMO login: {e}'); return msgs + [f'⚠️ DEMO: nu mă pot conecta la Capital.com ({e}).']
    open_ids = {p['position']['dealId'] for p in dm.positions()}
    bal, _ = dm.balance()
    demo_state.setdefault('start_bal', bal)
    wk = time.strftime('%G-W%V', time.gmtime(now))
    dbal = demo_state.setdefault('day_bal', {}); wbal = demo_state.setdefault('week_bal', {})
    dbal.setdefault(day, bal); wbal.setdefault(wk, bal)
    for k in [k for k in dbal if k < time.strftime('%Y-%m-%d', time.gmtime(now - 14 * 86400))]: del dbal[k]
    demo_state['equity_pct'] = round((bal / demo_state['start_bal'] - 1) * 100, 2)
    blocked = bal <= dbal[day] * (1 - DAILY_LOSS_LIMIT) or bal <= wbal[wk] * (1 - WEEKLY_LOSS_LIMIT)
    if demo_state.get('deal') and demo_state['deal']['dealId'] not in open_ids:
        msgs.append(f"ℹ️ DEMO: poziția {demo_state['deal']['dir_txt']} US100 nu mai e deschisă (închisă de stop sau manual).")
        demo_state['deal'] = None
    for e in events:
        if e['t'] < demo_state['armed_at'] or e['t'] < now - 3600: continue    # doar evenimente proaspete (max 1h, GitHub poate intarzia rularile)
        if e['kind'] == 'CLOSE' and demo_state.get('deal'):
            lvl = dm.close(demo_state['deal']['dealId'])
            d = demo_state['deal']; pnl = d['dir'] * (lvl / d['level'] - 1) * 100 if lvl and d['level'] else 0
            msgs.append(f"🔴 DEMO: am ÎNCHIS {d['dir_txt']} US100 la ~{lvl:.1f} (intrare {d['level']:.1f}) → {pnl:+.2f}% ({e['why']}).")
            demo_state.setdefault('closed', []).append(dict(d, exit=lvl, pnl=pnl, t=now)); demo_state['deal'] = None
        elif e['kind'] == 'OPEN' and not demo_state.get('deal'):
            if demo_state['opens'].get(day, 0) >= MAX_OPENS_PER_DAY:
                msgs.append('⚠️ DEMO: limita zilnică de ordine atinsă; sar peste semnal.'); continue
            if blocked:
                msgs.append(f"🛑 DEMO: limita de pierdere atinsă (zi -{DAILY_LOSS_LIMIT*100:.0f}% / săptămână -{WEEKLY_LOSS_LIMIT*100:.0f}%); sar peste semnal."); continue
            sz, rp, _ = size_for(dm, e['px'], e.get('stop'))
            r = dm.open(e['dir'], sz, e.get('stop'))
            dt_ = 'LONG' if e['dir'] == 1 else 'SHORT'
            demo_state['deal'] = dict(r, dir=e['dir'], dir_txt=dt_, t=now)
            demo_state['opens'][day] = demo_state['opens'].get(day, 0) + 1
            msgs.append(f"{'🟢' if e['dir'] == 1 else '🟠'} DEMO: am DESCHIS {dt_} US100, {sz} contracte la ~{r['level']:.1f}" +
                        (f", stop {e['stop']:.1f}" if e.get('stop') else '') + f" · risc {rp}% din cont · cont {demo_state['equity_pct']:+.2f}% de la start.")
    # siguranta: daca laboratorul e flat dar noi avem pozitie deschisa (iesire ratata), inchidem
    if demo_state.get('deal') and not lab_pos and demo_state['deal'].get('t', 0) < now - 1800:
        lvl = dm.close(demo_state['deal']['dealId']); msgs.append(f'🔴 DEMO: am închis poziția rămasă deschisă (sincronizare) la ~{lvl:.1f}.')
        demo_state['deal'] = None
    return msgs
