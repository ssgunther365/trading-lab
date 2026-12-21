"""Descarca istoric lung de lumanari de la Capital.com (DEMO, doar citire de preturi) pentru cercetare.
Rulat manual din GitHub Actions (workflow 'Istoric preturi'). Salveaza data/<EPIC>_<TF>.csv.gz (UTC, pret mijlociu).
Nu deschide si nu modifica pozitii."""
import csv, datetime as dt, gzip, os, sys, time
from capital_demo import Demo, DemoError

EPICS = os.environ.get('EPICS', 'US100,US500,US30,DE40,UK100,GOLD,SILVER,OIL_CRUDE,EURUSD,GBPUSD,USDJPY,BTCUSD').split(',')
RES = {'15m': ('MINUTE_15', 900), '1h': ('HOUR', 3600)}
TFS = os.environ.get('TFS', '15m,1h').split(',')
YEARS = float(os.environ.get('YEARS', '3'))
F = '%Y-%m-%dT%H:%M:%S'


def mid(p): return (float(p['bid']) + float(p['ask'])) / 2 if p.get('ask') is not None else float(p['bid'])


def main():
    dm = Demo().login(); os.makedirs('data', exist_ok=True); rep = []
    for epic in EPICS:
        for tf in TFS:
            res, sec = RES[tf]; span = dt.timedelta(seconds=sec * 900)   # ~900 lumanari pe cerere (limita API: 1000)
            to = dt.datetime.utcnow().replace(second=0, microsecond=0); stop = to - dt.timedelta(days=365 * YEARS)
            B, empty, err = {}, 0, ''
            while to > stop and empty < 4:
                fr = to - span
                try:
                    j = dm._req('GET', f'/api/v1/prices/{epic}?resolution={res}&max=1000&from={fr.strftime(F)}&to={to.strftime(F)}')[0]
                    ps = j.get('prices', [])
                except DemoError as e:
                    ps = []; err = str(e)[:120]
                    if 'error.invalid.daterange' not in err and '404' not in err and '400' not in err: time.sleep(2)
                if ps:
                    empty = 0
                    for p in ps:
                        t = int(dt.datetime.strptime(p['snapshotTimeUTC'][:19], F).replace(tzinfo=dt.timezone.utc).timestamp())
                        B[t] = (t, mid(p['openPrice']), mid(p['highPrice']), mid(p['lowPrice']), mid(p['closePrice']), p.get('lastTradedVolume') or 0)
                else:
                    empty += 1
                to = fr; time.sleep(0.15)
            rows = [B[t] for t in sorted(B)]
            with gzip.open(f'data/{epic}_{tf}.csv.gz', 'wt') as f:
                w = csv.writer(f); w.writerow(['t', 'o', 'h', 'l', 'c', 'v']); w.writerows(rows)
            a = dt.datetime.utcfromtimestamp(rows[0][0]).strftime('%Y-%m-%d') if rows else '-'
            rep.append(f'{epic} {tf}: {len(rows)} lumanari de la {a}' + (f' (ultima eroare: {err})' if err else ''))
            print(rep[-1], flush=True)
    old = []                                    # pastram randurile pietelor care nu s-au descarcat acum
    if os.path.exists('data/README.txt'):
        new = {r.split(' ')[0] + ' ' + r.split(' ')[1].rstrip(':') for r in rep}
        for r in open('data/README.txt').read().splitlines()[1:]:
            p = r.split(' ')
            if len(p) > 1 and p[0] + ' ' + p[1].rstrip(':') not in new: old.append(r)
    open('data/README.txt', 'w').write('Istoric Capital.com (pret mijlociu, UTC), actualizat ' + dt.datetime.utcnow().strftime('%Y-%m-%d %H:%M') + '\n' + '\n'.join(old + rep) + '\n')


if __name__ == '__main__':
    main()
