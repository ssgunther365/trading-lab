"""Executie AUTOMATA pe contul DEMO Capital.com pentru strategiile din engine.DEMO_IDS (din 07.12.2026: mai multe piete, long si short).
Siguranta: adresa serverului DEMO e fixata in cod; doar instrumentele din EPICS; marime plafonata; limite de pierdere si de ordine.
Cheile vin DOAR din secretele GitHub (CAP_API_KEY, CAP_IDENTIFIER, CAP_PASSWORD) si nu sunt scrise nicaieri.

Principiu (din 04.12.2026): contul DEMO urmeaza STAREA laboratorului, nu evenimentele trecute.
 - semnal nou la inchiderea lumanarii (pend)      -> deschidem imediat, la pretul pietei
 - laboratorul cere iesire (exitNext) / e flat      -> inchidem imediat
 - stopul din laborator s-a mutat (trailing)        -> mutam si stopul pe Capital.com
"""
import json, os, time, urllib.request, urllib.error

BASE = 'https://demo-api-capital.backend-capital.com'   # DEMO — nu se schimba niciodata in cont real
EPICS = {'US100', 'US500', 'US30', 'DE40', 'UK100', 'GOLD', 'SILVER', 'OIL_CRUDE', 'EURUSD', 'GBPUSD', 'USDJPY', 'BTCUSD', 'EURJPY', 'GBPJPY'}   # instrumentele permise
JPY_CROSS = {'EURJPY', 'GBPJPY'}   # din 21.12.2026: perechi cotate in yeni, dar fara USD (valoarea in USD se calculeaza prin USDJPY)
_UJ = [155.0]            # ultimul pret USDJPY cunoscut (se actualizeaza la fiecare dimensionare)


def usd_base(epic): return epic.startswith('USD')          # perechi cotate in alta moneda (USDJPY): notional in USD = marimea


def notional_usd(epic, size, level):
    if epic in JPY_CROSS: return abs(size) * level / _UJ[0]
    return abs(size) if usd_base(epic) else abs(size) * level
RISK_PCT = 0.005         # risc 0,5% din cont pe tranzactie (pana la stop) - din 11.12.2026, cu ~27 de strategii pe demo
MAX_LEVERAGE = 6.0       # expunere TOTALA maxima (toate pozitiile, toate pietele) = 6x soldul contului
DAILY_LOSS_LIMIT = 0.03  # -3% in ziua curenta -> fara intrari noi pana maine
WEEKLY_LOSS_LIMIT = 0.06 # -6% in saptamana curenta -> fara intrari noi pana luni
MAX_SIZE = {'US100': 5.0, 'US500': 20.0, 'US30': 2.0, 'DE40': 5.0, 'UK100': 10.0, 'GOLD': 20.0, 'SILVER': 500.0, 'OIL_CRUDE': 500.0,
            'EURUSD': 200000.0, 'GBPUSD': 200000.0, 'USDJPY': 200000.0, 'BTCUSD': 1.0, 'EURJPY': 200000.0, 'GBPJPY': 200000.0}   # plafon tehnic absolut pe pozitie
MAX_OPENS_PER_DAY = 16   # pentru toate strategiile la un loc
FRESH_SEC = 600          # deschidem doar pe semnale aparute in ultimele 10 minute
TFSEC = {'5m': 300, '15m': 900, '1h': 3600, '2h': 7200, '4h': 14400, '1d': 86400}
NAMES = {'US100_15m_EMA_9-21': 'US100 trend 15m', 'US100_5m_BRK_48-3': 'US100 breakout 5m',
         'EURUSD_15m_X_kel-35-2.4-0-0-48-5-19-23': 'EURUSD Keltner 15m seara', 'USDJPY_15m_X_z-60-2-0-0-48-5-25-7-13': 'USDJPY z-score 15m dimineata',
         'UK100_1h_X_z-20-2-200-1-24-5-25-9-15': 'UK100 z-score 1h la pranz',
         'USDJPY_1h_X_kel-10-2.5-0-1-24-5-1-4': 'USDJPY Keltner inversat 1h (cu stop)', 'USDJPY_4h_X_z-10-2-0-1-12-5-1-4': 'USDJPY z-score inversat 4h (cu stop)',
         'BTCC_1h_X_z-10-2.5-0-1-24-5-1-4': 'BTCC z-score inversat 1h (cu stop)',
         'EURJPY_15m_X_z-25-2.25-0-0-48-5-19-23': 'EURJPY z-score 15m seara',
         'GBPJPY_2h_X_rel-USDJPY-50-2.5-0-0-24-5': 'GBPJPY pereche cu USDJPY 2h',
         'US30_15m_X_gap-1-0.75-0-0-9-5': 'US30 golul de la deschidere 15m'}
MRN = {'r3': 'RSI3', 'cum': 'RSI2 cumulat', 'pb': 'Bollinger %b'}
XN = {'wr': 'Williams %R', 'z': 'z-score', 'kel': 'Keltner', 'don': 'Donchian', 'ibs': 'IBS', 'dn': 'scaderi la rand', 'mom': 'momentum', 'macd': 'MACD', 'sqz': 'squeeze', 'rel': 'pereche'}
INVK = {'kel', 'z', 'don'}


def name_of(sid):
    if sid in NAMES: return NAMES[sid]
    f = sid.split('_'); m, tf, fam = f[0], f[1], f[2]
    if fam == 'MR': fam = MRN.get(f[3].split('-')[0], 'MR')
    if fam == 'X':
        k = f[3].split('-')[0]; fam = XN.get(k, k) + (' inversat' if f[3].endswith('-1') and k in INVK else '')
    return f'{m} {fam} {tf}'


def engine_mk(st): return __import__('engine').MK[st['m']]['epic']


def dec(x): return 5 if abs(x) < 50 else 3 if abs(x) < 1000 else 1     # FX 5 zecimale; USDJPY / petrol 3 (din 18.12.2026, inainte 1); indici 1
def rnd(x): return round(x, dec(x))
def fx_(x): return f'{x:.{dec(x)}f}'
def eps_(x): return {5: 0.00005, 3: 0.005, 1: 0.5}[dec(x)]              # cat trebuie sa se miste stopul ca sa-l mutam si pe Capital.com


class DemoError(Exception): pass


class Demo:
    def __init__(self):
        self.key, self.ident, self.pwd = (os.environ.get(k, '') for k in ('CAP_API_KEY', 'CAP_IDENTIFIER', 'CAP_PASSWORD'))
        if not (self.key and self.ident and self.pwd): raise DemoError('lipsesc secretele CAP_API_KEY / CAP_IDENTIFIER / CAP_PASSWORD')
        self.h = {}

    def _req(self, method, path, body=None, auth=True):
        hdr = {'X-CAP-API-KEY': self.key, 'Content-Type': 'application/json'}
        if auth: hdr.update(self.h)
        for k in range(3):
            req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, headers=hdr, method=method)
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read() or b'{}'), r.headers
            except urllib.error.HTTPError as e:
                if e.code == 429 and k < 2: time.sleep(2 * (k + 1)); continue
                raise DemoError(f'{method} {path}: HTTP {e.code} {e.read()[:200]!r}')
            except urllib.error.URLError as e:
                if k < 2 and method == 'GET': time.sleep(2 * (k + 1)); continue
                raise DemoError(f'{method} {path}: {e}')

    def login(self):
        _, hd = self._req('POST', '/api/v1/session', dict(identifier=self.ident, password=self.pwd, encryptedPassword=False), auth=False)
        self.h = {'CST': hd['CST'], 'X-SECURITY-TOKEN': hd['X-SECURITY-TOKEN']}
        return self

    def prices(self, epic, res, n):
        j, _ = self._req('GET', f'/api/v1/prices/{epic}?resolution={res}&max={n}')
        return j

    def balance(self):
        j, _ = self._req('GET', '/api/v1/accounts')
        a = next((x for x in j['accounts'] if x.get('preferred')), j['accounts'][0])
        return float(a['balance']['balance']), a.get('currency', 'EUR')

    def hedging(self):
        try:
            j, _ = self._req('GET', '/api/v1/accounts/preferences'); return bool(j.get('hedgingMode'))
        except DemoError:
            return False

    def market(self, epic):
        j, _ = self._req('GET', f'/api/v1/markets/{epic}')
        snap = j['snapshot']; rules = j.get('dealingRules', {})
        return dict(bid=float(snap['bid']), offer=float(snap['offer']), lot=float(j.get('instrument', {}).get('lotSize') or 1),
                    min_size=float(rules.get('minDealSize', {}).get('value', 0.01)),
                    step=float(rules.get('minSizeIncrement', {}).get('value', 0.01)))

    def positions(self):
        j, _ = self._req('GET', '/api/v1/positions')
        return [p for p in j.get('positions', []) if p['market']['epic'] in EPICS]

    def open(self, epic, direction, size, stop_level=None, profit_level=None):
        if epic not in EPICS: raise DemoError(f'instrument nepermis: {epic}')
        body = dict(epic=epic, direction='BUY' if direction == 1 else 'SELL', size=size, guaranteedStop=False)
        if stop_level: body['stopLevel'] = rnd(stop_level)
        if profit_level: body['profitLevel'] = rnd(profit_level)
        j, _ = self._req('POST', '/api/v1/positions', body)
        time.sleep(1)
        c, _ = self._req('GET', f"/api/v1/confirms/{j['dealReference']}")
        if c.get('dealStatus') != 'ACCEPTED': raise DemoError('ordin respins: ' + json.dumps(c)[:300])
        deal = (c.get('affectedDeals') or [{}])[0].get('dealId') or c.get('dealId')
        return dict(dealId=deal, level=float(c.get('level') or 0), size=size)

    def update_stop(self, deal_id, stop_level, profit_level=None):
        body = dict(stopLevel=rnd(stop_level))
        if profit_level: body['profitLevel'] = rnd(profit_level)
        self._req('PUT', f'/api/v1/positions/{deal_id}', body)

    def close(self, deal_id):
        j, _ = self._req('DELETE', f'/api/v1/positions/{deal_id}')
        time.sleep(1)
        try:
            c, _ = self._req('GET', f"/api/v1/confirms/{j['dealReference']}")
            return float(c.get('level') or 0)
        except Exception:
            return 0.0


def size_for(dm, epic, bal, cur, price, stop, exposure_usd):
    """Marimea dupa risc: pierderea pana la stop = RISK_PCT din sold; expunerea TOTALA plafonata la MAX_LEVERAGE x sold.
    Creste automat odata cu soldul (capitalizare). Intoarce (marime, risc %) sau (0, 0) daca nu mai e loc."""
    fx = 1.0
    if cur == 'EUR':
        try: e = dm.market('EURUSD'); fx = (e['bid'] + e['offer']) / 2
        except Exception: fx = 1.08
    m = dm.market(epic)
    dist = abs(price - stop) if stop else price * 0.01
    q = (1 / price) if usd_base(epic) else 1.0            # cat valoreaza in USD o unitate din moneda de cotare
    unit = 1.0 if usd_base(epic) else price               # valoarea in USD a unei unitati din pozitie
    if epic in JPY_CROSS:
        u = dm.market('USDJPY'); _UJ[0] = (u['bid'] + u['offer']) / 2
        q = 1 / _UJ[0]; unit = price / _UJ[0]
    by_risk = bal * RISK_PCT * fx / (dist * q * m['lot'])
    by_lev = (bal * MAX_LEVERAGE * fx - exposure_usd) / (unit * m['lot'])
    raw = min(by_risk, by_lev, MAX_SIZE.get(epic, 5.0))
    if raw < m['min_size']: return 0, 0
    sz = int(raw / m['step'] + 1e-9) * m['step']
    return round(sz, 4), round(sz * dist * q * m['lot'] / fx / bal * 100, 2)


def _want(S_):
    """Directia dorita acum de laborator: +1 / -1 / 0 si daca e un semnal NOU (pend)."""
    pend, pos = S_.get('pend'), S_.get('pos')
    if pend: return pend['dir'], True
    if pos and not pos.get('exitNext'): return pos['dir'], False
    return 0, False


def sync(L, strategies, demo_state, now, log, dm=None):
    """Aliniaza contul DEMO la starea laboratorului pentru fiecare strategie din strategies (lista de dict-uri din engine.S).
    Intoarce mesaje pentru notificare."""
    msgs = []
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    # --- migrare din versiunea cu o singura strategie
    deals = demo_state.setdefault('deals', {})
    if 'deal' in demo_state:
        if demo_state['deal']: deals.setdefault('US100_15m_EMA_9-21', dict(demo_state['deal'], sid='US100_15m_EMA_9-21'))
        del demo_state['deal']
    demo_state.setdefault('armed_at', now); demo_state.setdefault('opens', {})
    armed = demo_state.setdefault('armed_ids', ['US100_15m_EMA_9-21'] if demo_state.get('start_bal') else [])
    acted = demo_state.setdefault('acted', {})
    for st in strategies:
        if st['id'] not in armed:
            armed.append(st['id'])
            msgs.append(f"🤖 Execuția automată pe DEMO e activă pentru {name_of(st['id'])}. Aștept primul semnal nou.")
    try:
        dm = dm or Demo().login()
    except DemoError as e:
        log(f'DEMO login: {e}'); return msgs + [f'⚠️ DEMO: nu mă pot conecta la Capital.com ({e}).']
    P = dm.positions()
    open_ids = {p['position']['dealId'] for p in P}
    bal, cur = dm.balance()
    demo_state.setdefault('start_bal', bal)
    wk = time.strftime('%G-W%V', time.gmtime(now))
    dbal = demo_state.setdefault('day_bal', {}); wbal = demo_state.setdefault('week_bal', {})
    dbal.setdefault(day, bal); wbal.setdefault(wk, bal)
    for k in [k for k in dbal if k < time.strftime('%Y-%m-%d', time.gmtime(now - 14 * 86400))]: del dbal[k]
    for k in sorted(wbal)[:-4]: del wbal[k]
    demo_state['equity_pct'] = round((bal / demo_state['start_bal'] - 1) * 100, 2)
    blocked = bal <= dbal[day] * (1 - DAILY_LOSS_LIMIT) or bal <= wbal[wk] * (1 - WEEKLY_LOSS_LIMIT)
    nm = name_of

    def record_close(sid, d, lvl, why):
        pnl = d['dir'] * (lvl / d['level'] - 1) * 100 if lvl and d['level'] else None
        demo_state.setdefault('closed', []).append(dict(d, sid=sid, exit=lvl, pnl=pnl, t_exit=now, why=why))
        demo_state['closed'] = demo_state['closed'][-300:]
        return pnl

    # 1) pozitii inchise pe Capital.com (stop/tinta atinse sau manual)
    for sid, d in list(deals.items()):
        if d and d['dealId'] not in open_ids:
            try: m = dm.market(d['epic']); lvl0 = (m['bid'] + m['offer']) / 2      # aproximare: stopul / tinta au fost atinse in ultimele ~5 minute
            except Exception: lvl0 = 0
            record_close(sid, d, lvl0, 'stop/țintă Capital')
            msgs.append(f"ℹ️ DEMO {nm(sid)}: poziția {d['dir_txt']} s-a închis pe Capital.com (stop/țintă atinse sau manual).")
            deals[sid] = None
    # 2) inchideri: contul are pozitie, laboratorul nu mai vrea (sau vrea directia opusa)
    want = {st['id']: _want(L['s'].get(st['id'], {})) for st in strategies}
    for sid, d in list(deals.items()):
        if not d: continue
        w = want.get(sid, (0, False))[0]
        if d['dir'] != w:
            lvl = dm.close(d['dealId']); pnl = record_close(sid, d, lvl, 'semnal')
            msgs.append(f"🔴 DEMO {nm(sid)}: am ÎNCHIS {d['dir_txt']} la ~{fx_(lvl)} (intrare {fx_(d['level'])})" +
                        (f" → {pnl:+.2f}% din preț" if pnl is not None else '') + '.')
            deals[sid] = None; open_ids.discard(d['dealId'])
    # 3) mutarea stopului (trailing) pentru pozitiile ramase
    for sid, d in list(deals.items()):
        if not d: continue
        pos = L['s'].get(sid, {}).get('pos') or {}
        ns = pos.get('stop')
        if ns is None or pos.get('dir') != d['dir']: continue
        old = d.get('stop')
        eps = eps_(ns)
        better = old is None or (ns > old + eps if d['dir'] == 1 else ns < old - eps)
        if better:
            try:
                dm.update_stop(d['dealId'], ns, pos.get('tgt')); d['stop'] = rnd(ns)
            except DemoError as e:
                trecut = False
                if 'invalid.stoploss' in str(e):                             # pretul a trecut deja de stopul din laborator -> inchidem acum
                    m = dm.market(d['epic']); trecut = m['bid'] <= ns if d['dir'] == 1 else m['offer'] >= ns
                if not trecut: log(f'DEMO stop {sid}: {e}'); continue
                lvl = dm.close(d['dealId']); pnl = record_close(sid, d, lvl, 'stop depasit')
                msgs.append(f"🔴 DEMO {nm(sid)}: prețul a trecut de stop; am ÎNCHIS {d['dir_txt']} la ~{fx_(lvl)} (intrare {fx_(d['level'])})" +
                            (f" → {pnl:+.2f}% din preț" if pnl is not None else '') + '.')
                deals[sid] = None; open_ids.discard(d['dealId'])
    # 4) deschideri pe semnale NOI
    hedge = None
    exposure = sum(notional_usd(p['market']['epic'], float(p['position']['size']), float(p['position']['level'])) for p in dm.positions()) if any(w[1] for w in want.values()) else 0
    for st in strategies:
        sid = st['id']; S_ = L['s'].get(sid, {}); w, fresh = want[sid]
        if not (w and fresh) or deals.get(sid): continue
        if acted.get(sid) == S_.get('lastTs'): continue                         # deja tratat semnalul acesta
        if now - (S_.get('lastTs', 0) + TFSEC[st['tf']]) > FRESH_SEC: continue    # semnal vechi (rulare intarziata / piata inchisa)
        acted[sid] = S_.get('lastTs')
        if demo_state['opens'].get(day, 0) >= MAX_OPENS_PER_DAY:
            msgs.append(f'⚠️ DEMO {nm(sid)}: limita zilnică de ordine atinsă; sar peste semnal.'); continue
        if blocked:
            msgs.append(f"🛑 DEMO {nm(sid)}: limita de pierdere atinsă (zi -{DAILY_LOSS_LIMIT*100:.0f}% / săptămână -{WEEKLY_LOSS_LIMIT*100:.0f}%); sar peste semnal."); continue
        epic = engine_mk(st)
        opp = [p for p in dm.positions() if p['market']['epic'] == epic and (1 if p['position']['direction'] == 'BUY' else -1) == -w]
        if opp:
            if hedge is None: hedge = dm.hedging()
            if not hedge:
                msgs.append(f"⏭️ DEMO {nm(sid)}: semnal {'LONG' if w == 1 else 'SHORT'} ignorat — există deja o poziție opusă pe {epic}, iar contul nu are modul hedging (s-ar compensa)."); continue
        pend = S_['pend']; m = dm.market(epic); px = m['offer'] if w == 1 else m['bid']
        stop, tgt = pend.get('stop'), pend.get('tgt')
        if stop is not None and (stop >= px if w == 1 else stop <= px):
            msgs.append(f"⏭️ DEMO {nm(sid)}: prețul a trecut deja de stop; sar peste semnal."); continue
        sz, rp = size_for(dm, epic, bal, cur, px, stop, exposure)
        if not sz:
            msgs.append(f"⏭️ DEMO {nm(sid)}: nu mai e loc sub plafonul de expunere {MAX_LEVERAGE:.0f}x; sar peste semnal."); continue
        try:
            r = dm.open(epic, w, sz, stop, tgt)
        except DemoError as e:
            if 'currently closed' in str(e):         # 24.12.2026: piata in pauza (ex. indicii SUA 22:00-22:05 UTC): reincercam la rularea urmatoare, cat semnalul e proaspat
                acted.pop(sid, None); log(f'DEMO open {sid}: piata inchisa, reincerc'); continue
            log(f'DEMO open {sid}: {e}'); msgs.append(f'⚠️ DEMO {nm(sid)}: ordin eșuat ({e}).'); continue
        dt_ = 'LONG' if w == 1 else 'SHORT'
        deals[sid] = dict(r, dir=w, dir_txt=dt_, t=now, stop=rnd(stop) if stop else None, sid=sid, quote=px, epic=epic)
        exposure += notional_usd(epic, sz, r['level'])
        demo_state['opens'][day] = demo_state['opens'].get(day, 0) + 1
        msgs.append(f"{'🟢' if w == 1 else '🟠'} DEMO {nm(sid)}: am DESCHIS {dt_} {epic}, mărime {sz} la ~{fx_(r['level'])}" +
                    (f", stop {fx_(stop)}" if stop else '') + f" · risc {rp}% din cont · cont {demo_state['equity_pct']:+.2f}% de la start.")
    for k in [k for k in demo_state['opens'] if k < time.strftime('%Y-%m-%d', time.gmtime(now - 14 * 86400))]: del demo_state['opens'][k]
    return msgs
