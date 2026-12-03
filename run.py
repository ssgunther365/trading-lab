"""Punctul de intrare rulat de GitHub Actions la fiecare 15 minute."""
import json, os, time, urllib.request, datetime as dt
import engine
from engine import NOW, load, save

REPO = os.environ.get('GITHUB_REPOSITORY', '')
TOKEN = os.environ.get('GITHUB_TOKEN', '')
LOGP = os.path.join(engine.STATE_DIR, 'log.txt')


def log(m):
    os.makedirs(engine.STATE_DIR, exist_ok=True)
    with open(LOGP, 'a') as f: f.write(time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + ' ' + m + '\n')


def gh(method, path, body=None):
    req = urllib.request.Request('https://api.github.com' + path, data=json.dumps(body).encode() if body else None, method=method,
                                 headers={'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'lab'})
    with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read() or b'{}')


def notify(text, meta):
    """Comentariu pe issue-ul 'Semnale trading' -> notificare push in aplicatia GitHub."""
    if not (REPO and TOKEN): print(text); return
    try:
        if not meta.get('issue'):
            meta['issue'] = gh('POST', f'/repos/{REPO}/issues', dict(title='📣 Semnale trading', body='Aici apar semnalele, execuțiile DEMO și raportul zilnic.'))['number']
        owner = os.environ.get('GITHUB_REPOSITORY_OWNER') or REPO.split('/')[0]
        gh('POST', f"/repos/{REPO}/issues/{meta['issue']}/comments", dict(body=text + f"\n\n@{owner}"))   # mentiune -> push pe telefon
    except Exception as e:
        log(f'EROARE notificare: {e}')


def fmt_ev(e):
    st = next(s for s in engine.S if s['id'] == e['id'])
    lab = f"{st['m']} · {st['fam']} {st['tf']}"
    when = dt.datetime.fromtimestamp(e['t'], dt.timezone(dt.timedelta(hours=2))).strftime('%d.%m %H:%M')
    if e['kind'] == 'OPEN':
        s = f"{'🟢 LONG' if e['dir'] == 1 else '🟠 SHORT'} **{lab}** la {when}, preț ~{e['px']:.1f}"
        if e.get('stop'): s += f", stop ~{abs(e['px'] - e['stop']):.1f} puncte"
        if e.get('tgt'): s += f", țintă ~{abs(e['tgt'] - e['px']):.1f} puncte"
        return s
    return f"🔴 ÎNCHIDE {'LONG' if e['dir'] == 1 else 'SHORT'} **{lab}** la {when} ({e['why']}): {e['net'] * 100:+.2f}%"


def daily_report(L, meta, demo_state, errs):
    ro = dt.datetime.utcnow() + dt.timedelta(hours=2); day = ro.strftime('%Y-%m-%d')
    if ro.hour < 9 or meta.get('report_day') == day: return
    rk = sorted([(s, L['s'][s['id']]['r']) for s in engine.S if s['id'] in L['s'] and L['s'][s['id']]['r']['n'] > 0], key=lambda x: -x[1]['net'])
    row = lambda s, r: f"| {s['m']} {s['fam']} {s['tf']} {'/'.join(str(v) for v in s['p'].values())} | {r['n']} | {100 * r['w'] / r['n']:.0f}% | {r['net'] * 100:+.2f}% | {r['dd'] * 100:.1f}% |"
    tot_n = sum(r['n'] for _, r in rk); tot = sum(r['net'] for _, r in rk)
    runs = [x for x in meta.get('runs', []) if x > NOW - 86400]
    closed = demo_state.get('closed', [])
    txt = [f"## 📊 Raport zilnic {day}", f"Rulări reușite în 24h: **{len(runs)}/96** · Strategii: {len(engine.S)} · Tranzacții virtuale: {tot_n} (net total {tot * 100:+.1f}%)",
           '', '| Strategie | Tr. | Câșt. | Net | Cădere max |', '|---|---|---|---|---|'] + [row(s, r) for s, r in rk[:8]]
    if len(rk) > 8: txt += ['| … | | | | |'] + [row(s, r) for s, r in rk[-3:]]
    if demo_state.get('armed_at'): txt += ['', f"**DEMO US100 trend 15m:** cont **{demo_state.get('equity_pct', 0):+.2f}%** de la start · {len(closed)} tranzacții închise" +
                       (f" ({sum(1 for c in closed if c['pnl'] > 0)} câștigătoare)" if closed else '') +
                       (f" · poziție deschisă: {demo_state['deal']['dir_txt']}" if demo_state.get('deal') else '')]
    if errs: txt += ['', '⚠️ Erori date: ' + '; '.join(errs[:5])]
    notify('\n'.join(txt), meta); meta['report_day'] = day


def main():
    meta = load('meta.json', {})
    L, ev, px, errs = engine.run_lab()
    if errs: log('EROARE date: ' + '; '.join(errs))
    else: meta['runs'] = [x for x in meta.get('runs', []) if x > NOW - 172800] + [NOW]
    # alerte: doar evenimente proaspete (max 1h) ale strategiilor de alerta
    fresh = [e for e in ev if e['id'] in engine.ALERT_IDS and e['t'] >= NOW - 3600]
    stale = [e for e in ev if e['id'] in engine.ALERT_IDS and e['t'] < NOW - 3600]
    msgs = [fmt_ev(e) for e in fresh]
    if stale: log(f'{len(stale)} semnale vechi neanuntate (rulare intarziata)')
    # executie DEMO
    demo_state = load('demo_state.json', {})
    if os.environ.get('CAP_API_KEY'):
        try:
            lab_pos = L['s'].get(engine.DEMO_ID, {}).get('pos')
            msgs += __import__('capital_demo').sync([e for e in ev if e['id'] == engine.DEMO_ID], lab_pos, demo_state, NOW, log)
        except Exception as e:
            log(f'EROARE demo: {e}'); msgs.append(f'⚠️ DEMO: eroare la execuție ({e}).')
        save('demo_state.json', demo_state)
    if msgs: notify('\n'.join('- ' + m for m in msgs), meta)
    daily_report(L, meta, demo_state, errs)
    save('meta.json', meta)
    log(f"ok {len(ev)} evenimente, {len(fresh)} alerte" + (f", erori: {len(errs)}" if errs else ''))


if __name__ == '__main__':
    main()
