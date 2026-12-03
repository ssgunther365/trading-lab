"""Executie AUTOMATA pe contul DEMO Capital.com pentru o singura strategie (US100 trend 15m).
Siguranta: adresa serverului DEMO e fixata in cod; doar instrumentul US100; marime plafonata; limita de ordine pe zi.
Cheile vin DOAR din secretele GitHub (CAP_API_KEY, CAP_IDENTIFIER, CAP_PASSWORD) si nu sunt scrise nicaieri.
"""
import json, os, time, urllib.request, urllib.error

BASE = 'https://demo-api-capital.backend-capital.com'   # DEMO — nu se schimba niciodata in cont real
EPIC = 'US100'
MAX_SIZE = 0.10          # plafon de siguranta (contracte)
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
        return dict(bid=float(snap['bid']), offer=float(snap['offer']),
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


def size_for(dm, price_usd):
    """Expunere ~1x soldul contului (fara levier), rotunjita la pasul pietei, plafonata."""
    bal, cur = dm.balance()
    fx = 1.0
    if cur == 'EUR':
        try: e = dm.market('EURUSD'); fx = (e['bid'] + e['offer']) / 2
        except Exception: fx = 1.08
    m = dm.market(EPIC)
    raw = bal * fx / price_usd
    sz = max(m['min_size'], int(raw / m['step']) * m['step'])
    return round(min(sz, MAX_SIZE), 4)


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
            sz = size_for(dm, e['px'])
            r = dm.open(e['dir'], sz, e.get('stop'))
            dt_ = 'LONG' if e['dir'] == 1 else 'SHORT'
            demo_state['deal'] = dict(r, dir=e['dir'], dir_txt=dt_, t=now)
            demo_state['opens'][day] = demo_state['opens'].get(day, 0) + 1
            msgs.append(f"{'🟢' if e['dir'] == 1 else '🟠'} DEMO: am DESCHIS {dt_} US100, {sz} contracte la ~{r['level']:.1f}" +
                        (f", stop {e['stop']:.1f}" if e.get('stop') else '') + '.')
    # siguranta: daca laboratorul e flat dar noi avem pozitie deschisa (iesire ratata), inchidem
    if demo_state.get('deal') and not lab_pos and demo_state['deal'].get('t', 0) < now - 1800:
        lvl = dm.close(demo_state['deal']['dealId']); msgs.append(f'🔴 DEMO: am închis poziția rămasă deschisă (sincronizare) la ~{lvl:.1f}.')
        demo_state['deal'] = None
    return msgs
