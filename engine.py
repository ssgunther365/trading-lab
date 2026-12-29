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
    'EURUSD': dict(cost=0.0001, fin=0.0001, src='yh', sym='EURUSD%3DX', epic='EURUSD'),
    # piete noi (11.12.2026), doar cu preturi Capital.com
    'US30': dict(cost=0.0003, fin=0.00025, src='yh', sym='YM%3DF', epic='US30'),
    'UK100': dict(cost=0.0003, fin=0.00025, src='yh', sym='%5EFTSE', epic='UK100'),
    'SILVER': dict(cost=0.0006, fin=0.00025, src='yh', sym='SI%3DF', epic='SILVER'),
    'OIL': dict(cost=0.0006, fin=0.00025, src='yh', sym='CL%3DF', epic='OIL_CRUDE'),
    'GBPUSD': dict(cost=0.00015, fin=0.0001, src='yh', sym='GBPUSD%3DX', epic='GBPUSD'),
    'USDJPY': dict(cost=0.00012, fin=0.0001, src='yh', sym='JPY%3DX', epic='USDJPY'),
    'BTCC': dict(cost=0.00084, fin=0, src='yh', sym='BTC-USD', epic='BTCUSD'),
    # piete noi (21.12.2026), istoric Capital.com descarcat azi
    'EURJPY': dict(cost=0.00015, fin=0.0001, src='yh', sym='EURJPY%3DX', epic='EURJPY'),
    'AUDUSD': dict(cost=0.00015, fin=0.0001, src='yh', sym='AUDUSD%3DX', epic='AUDUSD'),
    # 23.12.2026: GBPJPY (pereche fata de USDJPY), istoric Capital.com descarcat pe 22.12
    'GBPJPY': dict(cost=0.0002, fin=0.0001, src='yh', sym='GBPJPY%3DX', epic='GBPJPY'),
}
R = [
    ('US100', '15m', 'EMA', dict(a=9, b=21)), ('US100', '15m', 'EMA', dict(a=20, b=50)), ('US100', '5m', 'EMA', dict(a=50, b=200)),
    ('US100', '5m', 'BRK', dict(N=48, tm=3)),
    ('US100', '1h', 'RSI2', dict(lo=5, hi=80, tl=100, mb=24, both=0)), ('US100', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '4h', 'SWEEP', dict(N=24, k=2, tl=100)),
    ('US500', '15m', 'EMA', dict(a=9, b=21)), ('US500', '5m', 'EMA', dict(a=50, b=200)), ('US500', '15m', 'SWEEP', dict(N=24, k=3, tl=100)),
    ('US500', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US500', '4h', 'SWEEP', dict(N=24, k=2, tl=100)),
    ('GOLD', '15m', 'RSI2', dict(lo=5, hi=80, tl=100, mb=12, both=1)), ('GOLD', '15m', 'BOLL', dict(n=20, k=2, tl=200)),
    ('GOLD', '15m', 'EMA', dict(a=9, b=21)),
    ('BTC', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('ETH', '4h', 'RSI2', dict(lo=10, hi=70, tl=200, mb=24, both=1)),
    ('US100', '15m', 'EMA', dict(a=12, b=26)), ('US100', '15m', 'BRK', dict(N=48, tm=3)),
    ('US500', '15m', 'EMA', dict(a=8, b=21)), ('US500', '15m', 'BRK', dict(N=48, tm=3)), ('US500', '5m', 'BRK', dict(N=48, tm=3)),
    ('DAX', '15m', 'EMA', dict(a=9, b=21)), ('DAX', '15m', 'BRK', dict(N=48, tm=3)), ('DAX', '5m', 'BRK', dict(N=48, tm=3)),
    ('GOLD', '15m', 'BRK', dict(N=48, tm=3)),
    ('US100', '15m', 'EMA', dict(a=9, b=21, tr=3)), ('US500', '15m', 'EMA', dict(a=9, b=21, tr=3)),   # trend + trailing-stop 3xATR
    # Filtru de regim (din 07.12.2026): long doar peste media lunga, short doar sub ea (rg = lungimea mediei, in lumanari)
    ('US100', '15m', 'EMA', dict(a=9, b=21, rg=400)), ('US500', '15m', 'EMA', dict(a=9, b=21, rg=400)),
    ('GOLD', '15m', 'EMA', dict(a=9, b=21, rg=400)),
    ('US100', '5m', 'BRK', dict(N=48, tm=3, rg=600)), ('US500', '5m', 'BRK', dict(N=48, tm=3, rg=600)),
    ('US100', '15m', 'BRK', dict(N=48, tm=3, rg=400)), ('DAX', '5m', 'BRK', dict(N=48, tm=3, rg=600)),
    # Vot intre strategii (din 07.12.2026): intra doar cand cel putin k strategii de pe aceeasi piata si interval sunt de acord
    ('US100', '15m', 'VOTE', dict(k=2)), ('US100', '15m', 'VOTE', dict(k=3)), ('US500', '15m', 'VOTE', dict(k=2)),
    ('US100', '5m', 'VOTE', dict(k=2)),
    # RSI2 validate pe ~3 ani de istoric Capital.com (07.12.2026): 62-74% tranzactii pe plus, profit factor 1,4-1,8
    ('US100', '1h', 'RSI2', dict(lo=5, hi=80, tl=100, mb=24, both=0, sk=5)), ('US500', '4h', 'RSI2', dict(lo=5, hi=70, tl=100, mb=24, both=1, sk=3)),
    ('EURUSD', '4h', 'RSI2', dict(lo=5, hi=70, tl=200, mb=24, both=1, sk=3)), ('BTC', '4h', 'RSI2', dict(lo=10, hi=80, tl=100, mb=24, both=0)),
    # Revenire la medie, alte declansatoare (07.12.2026, din testul pe ~3 ani): RSI(3), RSI2 cumulat pe 2 lumanari, %b Bollinger
    ('EURUSD', '1h', 'MR', dict(ind='r3', th=10, tl=200, mb=24, both=0, sk=5)), ('EURUSD', '1h', 'MR', dict(ind='cum', th=10, tl=200, mb=24, both=0, sk=5)),
    ('US500', '1h', 'MR', dict(ind='cum', th=10, tl=100, mb=24, both=0, sk=5)), ('US100', '1h', 'MR', dict(ind='pb', th=0.1, tl=200, mb=24, both=0, sk=5)),
    ('US500', '4h', 'MR', dict(ind='r3', th=20, tl=100, mb=24, both=0, sk=5)),
    # Filtru de volatilitate (10.12.2026): aceleasi 8 strategii, dar fara intrari cand piata e prea calma
    # (vf = ATR pe 24 de lumanari / media ATR pe 120 de lumanari trebuie sa fie cel putin 0,75)
    ('US100', '1h', 'RSI2', dict(lo=5, hi=80, tl=100, mb=24, both=0, sk=5, vf=0.75)), ('US500', '4h', 'RSI2', dict(lo=5, hi=70, tl=100, mb=24, both=1, sk=3, vf=0.75)),
    ('EURUSD', '4h', 'RSI2', dict(lo=5, hi=70, tl=200, mb=24, both=1, sk=3, vf=0.75)),
    ('EURUSD', '1h', 'MR', dict(ind='r3', th=10, tl=200, mb=24, both=0, sk=5, vf=0.75)), ('EURUSD', '1h', 'MR', dict(ind='cum', th=10, tl=200, mb=24, both=0, sk=5, vf=0.75)),
    ('US500', '1h', 'MR', dict(ind='cum', th=10, tl=100, mb=24, both=0, sk=5, vf=0.75)), ('US100', '1h', 'MR', dict(ind='pb', th=0.1, tl=200, mb=24, both=0, sk=5, vf=0.75)),
    ('US500', '4h', 'MR', dict(ind='r3', th=20, tl=100, mb=24, both=0, sk=5, vf=0.75)),
    # Familia X (11.12.2026): din ~18.000 de variante testate pe ~3 ani (16.320 noi + 1.663 inversate), cele care trec
    # toate pragurile si au vecini care trec si ei (platou). Revenire la medie (Williams %R, z-score, Keltner) cu filtru de
    # trend si ADX, pe indici si FX, plus cateva INVERSATE (momentum) pe USDJPY, GBPUSD si BTC.
    ('USDJPY', '4h', 'X', dict(k='wr', n=14, th=15, tl=100, both=0, mb=12, sk=5)),
    ('UK100', '1h', 'X', dict(k='wr', n=28, th=10, tl=400, both=0, mb=24, sk=5, amax=25)),
    ('US100', '1h', 'X', dict(k='wr', n=28, th=10, tl=100, both=0, mb=24, sk=5, amax=25)),
    ('US100', '1h', 'X', dict(k='wr', n=28, th=5, tl=100, both=1, mb=24, sk=5, amax=25)),
    ('EURUSD', '1h', 'X', dict(k='kel', n=20, th=2.5, tl=400, both=1, mb=24, sk=3)),
    ('EURUSD', '1h', 'X', dict(k='kel', n=10, th=1.5, tl=200, both=0, mb=24, sk=3)),
    ('EURUSD', '1h', 'X', dict(k='z', n=40, th=2.5, tl=400, both=1, mb=24, sk=5)),
    ('GBPUSD', '4h', 'X', dict(k='wr', n=14, th=5, tl=200, both=1, mb=12, sk=5, amax=25)),
    ('US30', '4h', 'X', dict(k='wr', n=14, th=5, tl=400, both=0, mb=12, sk=5, amax=25)),
    ('UK100', '4h', 'X', dict(k='wr', n=14, th=10, tl=400, both=0, mb=12, sk=3, amax=25)),
    ('GBPUSD', '4h', 'X', dict(k='kel', n=10, th=2.5, tl=0, both=1, mb=12, sk=3)),
    ('US500', '4h', 'X', dict(k='wr', n=5, th=5, tl=100, both=0, mb=12, sk=5)),
    ('US100', '1h', 'X', dict(k='z', n=40, th=2.5, tl=200, both=0, mb=24, sk=3)),
    ('DAX', '4h', 'X', dict(k='wr', n=28, th=20, tl=0, both=0, mb=12, sk=5, amax=25)),
    ('UK100', '1h', 'X', dict(k='z', n=40, th=2, tl=200, both=1, mb=24, sk=3)),
    ('USDJPY', '1h', 'X', dict(k='kel', n=10, th=2.5, tl=0, both=1, mb=24, sk=5, inv=1)),
    ('USDJPY', '4h', 'X', dict(k='z', n=10, th=2, tl=0, both=1, mb=12, sk=5, inv=1)),
    ('BTCC', '1h', 'X', dict(k='z', n=10, th=2.5, tl=0, both=1, mb=24, sk=5, inv=1)),
    ('GBPUSD', '4h', 'X', dict(k='don', n=55, tl=200, both=1, mb=500, sk=3, inv=1)),
    # 12.12.2026: FX pe 15m (din ~6.000 de variante testate azi). Platou larg: toate cele 14 variante vecine trec.
    ('EURUSD', '15m', 'X', dict(k='kel', n=50, th=2.75, tl=600, both=0, mb=48, sk=5)),
    ('USDJPY', '15m', 'X', dict(k='z', n=25, th=3.25, tl=0, both=0, mb=48, sk=5, amax=20)),
    # 13.12.2026: perechi (k='rel' = z-score al raportului fata de alta piata, ref). Din ~16.000 de variante testate azi.
    # Long pe piata ramasa in urma fata de pereche, in piata fara trend (ADX <= 25); iesire cand raportul revine la medie.
    ('GBPUSD', '1h', 'X', dict(k='rel', ref='EURUSD', n=75, th=1.5, tl=0, both=0, mb=24, sk=5, amax=25)),
    ('DAX', '4h', 'X', dict(k='rel', ref='UK100', n=75, th=1.5, tl=0, both=0, mb=12, sk=5, amax=25)),
    # 15.12.2026: momentum MACD pe USDJPY 4h, long SI short, doar cand ADX >= 25 (piata in trend), stop 3 ATR + trailing 2 ATR.
    # Din ~5.100 de variante testate azi; platou: ADX 25-28, stop 2-3, trailing 0-3 trec aproape toate. Doar pe USDJPY merge.
    ('USDJPY', '4h', 'X', dict(k='macd', tl=0, both=1, mb=48, sk=3, tr=2, amin=25)),
    # 18.12.2026: FX pe 15m cu filtru de ora (din ~3.900 de variante testate azi; trec si cu costuri duble).
    # EURUSD seara (19-23 UTC): long sub banda Keltner. USDJPY dimineata (7-13 UTC): long la z-score < -2, doar cand ADX <= 25.
    ('EURUSD', '15m', 'X', dict(k='kel', n=35, th=2.4, tl=0, both=0, mb=48, sk=5, h1=19, h2=23)),
    ('USDJPY', '15m', 'X', dict(k='z', n=60, th=2, tl=0, both=0, mb=48, sk=5, amax=25, h1=7, h2=13)),
    # 18.12.2026 (3): filtru de ora pe 1h (din ~13.700 de variante testate), semnale intre 9 si 15 UTC, long si short.
    # UK100: si pe demo. US100: doar in laborator (74% din tranzactii se suprapun cu ce e pe demo, iar aceeasi regula pica pe US500).
    ('UK100', '1h', 'X', dict(k='z', n=20, th=2, tl=200, both=1, mb=24, sk=5, amax=25, h1=9, h2=15)),
    ('US100', '1h', 'X', dict(k='wr', n=28, th=10, tl=200, both=1, mb=24, sk=5, h1=9, h2=15)),
    # 19.12.2026: prima strategie pe 2h (din ~24.600 de variante noi testate azi). Williams %R sub -93, doar long, peste media de 300, ADX <= 25.
    # Varianta din mijlocul platoului; trece si cu costuri triple, si cu lumanarile de 2h decalate cu o ora.
    ('USDJPY', '2h', 'X', dict(k='wr', n=20, th=7, tl=300, both=0, mb=24, sk=5, amax=25)),
    # 20.12.2026: 'cumpara scaderea adanca' pe indicii SUA, 4h, fara filtru de trend (Keltner 50, prag 2,5 ATR), doar long.
    # US100: si pe demo. US500 / US30: doar laborator (acelasi pariu: 68 din 86 de intrari US500 vin cand US100 e deja deschisa).
    # Placebo: 12-31% sansa sa fie doar noroc; hotaraste forward-ul.
    ('US100', '4h', 'X', dict(k='kel', n=50, th=2.5, tl=0, both=0, mb=12, sk=5)),
    ('US500', '4h', 'X', dict(k='kel', n=50, th=2.5, tl=0, both=0, mb=12, sk=3)),
    ('US30', '4h', 'X', dict(k='kel', n=50, th=2.5, tl=0, both=0, mb=12, sk=3)),
    # 20.12.2026: strategiile inversate, cu stop de protectie la 4 ATR (tk la inversate = stopul). Pe demo din 21.12.2026, in locul celor fara stop.
    ('USDJPY', '1h', 'X', dict(k='kel', n=10, th=2.5, tl=0, both=1, mb=24, sk=5, inv=1, tk=4)),
    ('USDJPY', '4h', 'X', dict(k='z', n=10, th=2, tl=0, both=1, mb=12, sk=5, inv=1, tk=4)),
    ('BTCC', '1h', 'X', dict(k='z', n=10, th=2.5, tl=0, both=1, mb=24, sk=5, inv=1, tk=4)),
    # 21.12.2026: revenirea la medie de SEARA pe FX se repeta pe perechi noi (testate pe 6 perechi noi, ~7.500 de variante).
    # EURJPY seara (19-23 UTC): long la z-score < -2,25. Trece la costuri triple, pe plus in fiecare semestru; placebo: 52 trec real vs ~2 la intamplare.
    ('EURJPY', '15m', 'X', dict(k='z', n=25, th=2.25, tl=0, both=0, mb=48, sk=5, h1=19, h2=23)),
    # AUDUSD 1h z-score cu trend, long si short: doar laborator (pica la lumanarile decalate, placebo ~10%).
    ('AUDUSD', '1h', 'X', dict(k='z', n=20, th=2.5, tl=150, both=1, mb=24, sk=5)),
    # 23.12.2026: perechi pe crucile FX noi (~4.300 de variante). GBPJPY fata de USDJPY pe 2h (raportul = practic GBPUSD):
    # long GBPJPY cand raportul e la z < -2,5 pe 50 de lumanari. Placebo (referinta decalata in timp): 0,3 treceri vs 11 reale;
    # z-score simplu pe GBPJPY: 1 din 240. Trece la toate 4 decalajele de lumanare; la costuri x3 trece la 3 din 4.
    ('GBPJPY', '2h', 'X', dict(k='rel', ref='USDJPY', n=50, th=2.5, tl=0, both=0, mb=24, sk=5)),
    # aceeasi idee, long si short, n=100: doar laborator (la costuri x3 trece doar la 2 din 4 decalaje).
    ('GBPJPY', '2h', 'X', dict(k='rel', ref='USDJPY', n=100, th=2.5, tl=0, both=1, mb=24, sk=5)),
    # 24.12.2026: interval nou, ZILNIC (1d, ziua incepe la 22:00 UTC). IBS = unde s-a inchis ziua in intervalul ei (0 = la minim, 1 = la maxim).
    # Cumpara dupa o zi inchisa aproape de minim, iese dupa o zi inchisa sus (IBS > 0,7). Grila: 14.400 de variante pe 15 piete;
    # IBS: 116 treceri reale fata de 6-68 pe 12 rulari placebo (zile amestecate). Probat si cu inceputul zilei mutat (20-02 UTC) si la costuri x3.
    ('US500', '1d', 'X', dict(k='ibs', th=20, tl=0, both=0, mb=10, sk=3)),        # demo: trece la 5 din 6 ore de inceput, placebo 0/12
    ('EURJPY', '1d', 'X', dict(k='ibs', th=30, tl=200, both=1, mb=5, sk=3)),      # demo: long si short cu trendul; 5 din 6 ore, placebo 0/12
    ('US500', '1d', 'X', dict(k='ibs', th=30, tl=0, both=0, mb=10, sk=3)),        # doar laborator (aceeasi idee, prag mai larg)
    ('UK100', '1d', 'X', dict(k='ibs', th=30, tl=0, both=0, mb=10, sk=5)),        # doar laborator (placebo ~8%)
    ('US30', '1d', 'X', dict(k='ibs', th=20, tl=0, both=0, mb=10, sk=3)),         # doar laborator (placebo ~17%, ~55% intrari comune cu US500)
    ('EURUSD', '1d', 'X', dict(k='ibs', th=20, tl=0, both=1, mb=10, sk=3)),       # doar laborator (trece doar la 3 din 6 ore de inceput)
    # 26.12.2026: IBS zilnic pe DOUA zile la rand (k='ibs2'): long dupa 2 zile inchise in treimea de jos, short dupa 2 in treimea de sus.
    # Grila: 2.304 variante pe 24 de piete; 31 de treceri reale fata de mediana 4 in 12 rulari placebo; merge doar pe FX (GBPUSD, EURUSD, USDCHF, EURJPY).
    ('GBPUSD', '1d', 'X', dict(k='ibs2', th=30, tl=0, both=1, mb=10, sk=5)),     # demo: trece la 5 din 6 ore de inceput si la costuri x3
    ('EURUSD', '1d', 'X', dict(k='ibs2', th=30, tl=0, both=1, mb=5, sk=5)),      # doar laborator (~50% aceleasi zile ca GBPUSD)
    # 27.12.2026: IBS zilnic cu iesire la inchidere peste maximul zilei anterioare (ibsh) si IBS pe 3 zile la rand (ibs3)
    ('UK100', '1d', 'X', dict(k='ibsh', th=20, tl=0, both=0, mb=5, sk=5)),       # demo: placebo 0/12 pe UK100, 5 din 6 ore de inceput, costuri x3, toate semestrele pe plus
    ('US500', '1d', 'X', dict(k='ibs3', th=50, tl=0, both=1, mb=5, sk=5)),       # doar laborator (4 din 6 ore; castigul mai ales din 2025 H1)
    ('US100', '1d', 'X', dict(k='ibs3', th=50, tl=0, both=1, mb=5, sk=3)),       # doar laborator (3 din 6 ore; cadere 12% in ultimele 30%)
    # 29.12.2026: golul de la deschiderea New York-ului (k='gap', 15m). Long cand indicele deschide sesiunea (09:30 NY) mult sub inchiderea
    # de ieri: la 09:45 NY, (pret / inchiderea de la 16:00 de ieri - 1) < -0,75 x volatilitatea zilnica; iesire dupa ~2,5 ore (9 lumanari) sau stop 5 ATR.
    # Grila: 3.960 de variante pe 5 indici; US30: 36 de treceri reale fata de max. 19 in 12 rulari placebo; trece la costuri x3.
    ('US30', '15m', 'X', dict(k='gap', w=1, th=0.75, tl=0, both=0, mb=9, sk=5)),     # demo: 12 din 12 vecini trec
    ('US500', '15m', 'X', dict(k='gap', w=1, th=0.75, tl=0, both=0, mb=9, sk=5)),    # doar laborator (acelasi pariu ca US30)
    ('US100', '15m', 'X', dict(k='gap', w=1, th=0.75, tl=0, both=0, mb=9, sk=5)),    # doar laborator (la prag 1,0 pica in primele 70%)
    # Scoase la 07.12.2026 (pierd clar si pe istoric, si pe perioada de control): RSI2 15m US100/US500/BTC/ETH, RSI2 5m GOLD,
    # BOLL 5m BTC, EMA 15m BTC (si varianta cu filtru de regim), VOTE 15m BTC
]
def sid(m, tf, fam, p): return f"{m}_{tf}_{fam}_" + '-'.join(str(v) for v in p.values())
S = [dict(id=sid(*r), m=r[0], tf=r[1], fam=r[2], p=r[3]) for r in R]
# Strategiile de ALERTA (notificare la fiecare semnal) si cea executata AUTOMAT pe DEMO
ALERT_IDS = ['US100_1h_RSI2_5-80-100-24-0', 'US100_4h_RSI2_10-70-200-24-1', 'US500_4h_RSI2_10-70-200-24-1',
             'US100_4h_SWEEP_24-2-100', 'US500_4h_SWEEP_24-2-100', 'US100_15m_EMA_9-21']
DEMO_IDS = ['US100_1h_RSI2_5-80-100-24-0-5', 'US100_1h_MR_pb-0.1-200-24-0-5',          # executate AUTOMAT pe DEMO (din 07.12: toate
            'US500_4h_RSI2_5-70-100-24-1-3',   # strategiile validate pe ~3 ani (21.12.2026: cele 2 US500 MR scoase de pe demo, raman in laborator)
            'EURUSD_4h_RSI2_5-70-200-24-1-3', 'EURUSD_1h_MR_r3-10-200-24-0-5', 'EURUSD_1h_MR_cum-10-200-24-0-5',  # long si short)
            # 11.12.2026: cele 19 strategii X validate pe ~3 ani (indici, FX, BTC; long si short)
            'USDJPY_4h_X_wr-14-15-100-0-12-5',
            'UK100_1h_X_wr-28-10-400-0-24-5-25',
            'US100_1h_X_wr-28-10-100-0-24-5-25',
            'US100_1h_X_wr-28-5-100-1-24-5-25',
            'EURUSD_1h_X_kel-20-2.5-400-1-24-3',
            'EURUSD_1h_X_kel-10-1.5-200-0-24-3',
            'EURUSD_1h_X_z-40-2.5-400-1-24-5',
            'GBPUSD_4h_X_wr-14-5-200-1-12-5-25',
            'US30_4h_X_wr-14-5-400-0-12-5-25',
            'UK100_4h_X_wr-14-10-400-0-12-3-25',
            'GBPUSD_4h_X_kel-10-2.5-0-1-12-3',
            'US500_4h_X_wr-5-5-100-0-12-5',
            'US100_1h_X_z-40-2.5-200-0-24-3',
            'DAX_4h_X_wr-28-20-0-0-12-5-25',
            'UK100_1h_X_z-40-2-200-1-24-3',
            # 21.12.2026: cele 3 inversate inlocuite cu variantele cu stop de protectie la 4 ATR (decizia lui Bogdan)
            'USDJPY_1h_X_kel-10-2.5-0-1-24-5-1-4',
            'USDJPY_4h_X_z-10-2-0-1-12-5-1-4',
            'BTCC_1h_X_z-10-2.5-0-1-24-5-1-4',
            'GBPUSD_4h_X_don-55-200-1-500-3-1',
            # 12.12.2026: FX pe 15m
            'EURUSD_15m_X_kel-50-2.75-600-0-48-5',
            'USDJPY_15m_X_z-25-3.25-0-0-48-5-20',
            # 13.12.2026: perechi (raport fata de alta piata)
            'GBPUSD_1h_X_rel-EURUSD-75-1.5-0-0-24-5-25',
            'DAX_4h_X_rel-UK100-75-1.5-0-0-12-5-25',
            # 15.12.2026: momentum MACD + ADX pe USDJPY 4h (long si short)
            'USDJPY_4h_X_macd-0-1-48-3-2-25',
            # 18.12.2026: FX pe 15m cu filtru de ora
            'EURUSD_15m_X_kel-35-2.4-0-0-48-5-19-23',
            'USDJPY_15m_X_z-60-2-0-0-48-5-25-7-13',
            # 18.12.2026 (3): UK100 pe 1h cu filtru de ora
            'UK100_1h_X_z-20-2-200-1-24-5-25-9-15',
            # 19.12.2026: USDJPY pe 2h
            'USDJPY_2h_X_wr-20-7-300-0-24-5-25',
            # 20.12.2026: US100 4h, cumpara scaderea adanca
            'US100_4h_X_kel-50-2.5-0-0-12-5',
            # 21.12.2026: EURJPY 15m seara (piata noua)
            'EURJPY_15m_X_z-25-2.25-0-0-48-5-19-23',
            # 23.12.2026: GBPJPY 2h, pereche fata de USDJPY (piata noua)
            'GBPJPY_2h_X_rel-USDJPY-50-2.5-0-0-24-5',
            # 24.12.2026: interval zilnic, IBS (US500 doar long; EURJPY long si short cu trendul)
            'US500_1d_X_ibs-20-0-0-10-3',
            'EURJPY_1d_X_ibs-30-200-1-5-3',
            # 26.12.2026: IBS zilnic pe 2 zile la rand, GBPUSD long si short
            'GBPUSD_1d_X_ibs2-30-0-1-10-5',
            # 27.12.2026: UK100 zilnic, IBS cu iesire peste maximul zilei anterioare (doar long)
            'UK100_1d_X_ibsh-20-0-0-5-5',
            # 29.12.2026: US30 15m, cumpara golul de la deschiderea New York-ului (doar long, iesire dupa ~2,5 ore)
            'US30_15m_X_gap-1-0.75-0-0-9-5',
            ]
DEMO_ID = DEMO_IDS[0]
# Pe 5m si 15m, indicii si aurul folosesc pretul direct de la Capital.com (fara intarzierea Yahoo, acelasi pret ca la executie)
CAP_RES = {'5m': 'MINUTE_5', '15m': 'MINUTE_15', '1h': 'HOUR', '2h': 'HOUR', '4h': 'HOUR', '1d': 'HOUR'}   # 2h / 4h / 1d = lumanari de 1h grupate
GRP = {'2h': 7200, '4h': 14400, '1d': 86400}   # intervalele construite din lumanari de 1h (2h: din 19.12.2026; 1d: din 24.12.2026; doar cu preturi Capital.com)
GOFF = {'1d': 7200}                    # 1d: ziua de tranzactionare incepe la 22:00 UTC (dupa inchiderea New York-ului)
GMIN = {'1d': 4}                       # 1d: zilele cu mai putin de 4 ore de pret (sarbatori) sunt ignorate
TFSEC = {'5m': 300, '15m': 900, '1h': 3600, '2h': 7200, '4h': 14400, '1d': 86400}


def group_bars(B, tf):
    """Grupeaza lumanari de 1h in lumanari de 2h / 4h / 1d."""
    n, off, mn = GRP[tf], GOFF.get(tf, 0), GMIN.get(tf, 1)
    g = {}
    for b in B: g.setdefault((b['t'] + off) // n * n - off, []).append(b)
    return [dict(t=k, o=a[0]['o'], h=max(x['h'] for x in a), l=min(x['l'] for x in a), c=a[-1]['c'], v=sum(x['v'] for x in a))
            for k, a in sorted(g.items()) if len(a) >= mn]


def hist_1h_file(epic):
    """Istoricul de 1h descarcat (data/<EPIC>_1h.csv.gz), pentru intervalul 1d (are nevoie de >260 de zile)."""
    import gzip, csv
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', f'{epic}_1h.csv.gz')
    if not os.path.exists(f): return []
    with gzip.open(f, 'rt') as fh:
        return [dict(t=int(x['t']), o=float(x['o']), h=float(x['h']), l=float(x['l']), c=float(x['c']), v=float(x['v'] or 1)) for x in csv.DictReader(fh)]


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
    mid = lambda p: (float(p['bid']) + float(p['ask'])) / 2 if p.get('ask') is not None else float(p['bid'])
    if tf in GRP:
        F = '%Y-%m-%dT%H:%M:%S'; to = dt.datetime.utcnow().replace(minute=0, second=0, microsecond=0); P = []
        for _ in range(3):      # ~3 x 900 ore = ~110 zile de lumanari de 1h
            fr = to - dt.timedelta(hours=900)
            P += cap._req('GET', f"/api/v1/prices/{epic}?resolution=HOUR&max=1000&from={fr.strftime(F)}&to={to.strftime(F)}")[0].get('prices', [])
            to = fr
        j = dict(prices=P)
    else:
        j = cap.prices(epic, CAP_RES[tf], 1000)
    B = []
    for p in j.get('prices', []):
        t = int(dt.datetime.strptime(p['snapshotTimeUTC'][:19], '%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp())
        B.append(dict(t=t, o=mid(p['openPrice']), h=mid(p['highPrice']), l=mid(p['lowPrice']), c=mid(p['closePrice']),
                      v=float(p.get('lastTradedVolume') or 1)))
    B = sorted({b['t']: b for b in B}.values(), key=lambda b: b['t'])
    if tf == '1d' and B:                 # cele ~110 zile descarcate live sunt prea putine: adaugam in fata istoricul din data/
        B = [b for b in hist_1h_file(epic) if b['t'] < B[0]['t']] + B
    if tf in GRP: B = group_bars(B, tf)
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
def rsi_n(c, n):
    """RSI Wilder pe n perioade (pentru familia MR)."""
    o = [math.nan] * len(c); up = dn = 0.0; a = 1 / n
    for i in range(1, len(c)):
        d = c[i] - c[i - 1]; u, w = max(d, 0), max(-d, 0)
        if i == 1: up, dn = u, w
        else: up, dn = a * u + (1 - a) * up, a * w + (1 - a) * dn
        o[i] = 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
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
    def rsin(s, n): return s.get('r%d' % n, lambda: rsi_n(s.C, n))


def nan(x): return x is None or (isinstance(x, float) and math.isnan(x))


def regime_ok(st, I, i, d):
    """Filtru de regim: long doar cand pretul e peste media lunga, short doar sub ea."""
    rg = st['p'].get('rg')
    if not rg: return True
    s = I.sma(rg)[i]
    if nan(s): return False
    return I.C[i] > s if d == 1 else I.C[i] < s


def vol_ok(st, I, i):
    """Filtru de volatilitate (din 10.12.2026): intra doar daca ATR(24) / media ATR pe 120 de lumanari >= vf."""
    vf = st['p'].get('vf')
    if not vf: return True
    m = I.get('atrm120', lambda: sma_arr([0.0 if nan(x) else x for x in I.atr], 120))[i]
    return not nan(m) and m > 0 and not nan(I.atr[i]) and I.atr[i] / m >= vf


def vote_members(st):
    return [x for x in S if x['m'] == st['m'] and x['tf'] == st['tf'] and x['fam'] != 'VOTE']


def vote_sum(st, I):
    """Suma directiilor pozitiilor strategiilor-membre la fiecare lumanare (+1 long, -1 short, 0 fara pozitie)."""
    def calc():
        tot = [0] * len(I.T)
        for mst in vote_members(st):
            tr, S_ = [], dict(id=mst['id'], lastTs=-1, pos=None, pend=None, r=dict(n=0, w=0, net=0, gross=0, eq=0, peak=0, dd=0, day={}))
            step(S_, mst, I, MK[mst['m']], [], [], tr)
            tot = [a + b for a, b in zip(tot, tr)]
        return tot
    return I.get('vote', calc)


def mr_val(ind, I, i):
    """Familia MR (revenire la medie, din 07.12.2026): valoarea indicatorului si oglinda lui pentru short."""
    if ind == 'r3': return I.rsin(3)[i], 100
    if ind == 'cum': return (I.rsi[i] + I.rsi[i - 1]) if i else math.nan, 200
    if ind == 'pb':
        m, sd = I.sma(20)[i], I.sd(20)[i]
        return ((I.C[i] - (m - 2 * sd)) / (4 * sd)) if not (nan(m) or nan(sd) or not sd) else math.nan, 1
    return math.nan, 0


def mr_exit(ind, I, k, d):
    if ind == 'r3': x = I.rsin(3)[k]; return x > 60 if d == 1 else x < 40
    if ind == 'cum': x = I.rsi[k]; return x > 65 if d == 1 else x < 35
    if ind == 'pb': v, _ = mr_val('pb', I, k); return (not nan(v)) and (v > 0.5 if d == 1 else v < 0.5)
    return False


# ---------------------------------------------------------------------------------------------------------------
# Familia X (din 11.12.2026): generator de strategii. p['k'] = tipul regulii de intrare; filtre si iesiri comune:
#   tl = media lunga ca filtru de trend (0 = fara), both = si short, mb = durata maxima (lumanari), sk = stop la sk x ATR,
#   tk = tinta la tk x ATR, tr = trailing la tr x ATR, amax/amin = filtru ADX (doar sub / peste), d = directie fixa (ore/zile),
#   h1/h2 = intra doar la semnale intre orele h1 si h2 (UTC, ora la care se inchide lumanarea)
def adx_arr(H, L, C, n=14):
    o = [math.nan] * len(C); a = 1 / n; tr = pdm = ndm = None; ax = None
    for i in range(1, len(C)):
        up, dn = H[i] - H[i - 1], L[i - 1] - L[i]
        p_ = up if up > dn and up > 0 else 0.0; m_ = dn if dn > up and dn > 0 else 0.0
        t_ = max(H[i] - L[i], abs(H[i] - C[i - 1]), abs(L[i] - C[i - 1]))
        if tr is None: tr, pdm, ndm = t_, p_, m_
        else: tr, pdm, ndm = tr + a * (t_ - tr), pdm + a * (p_ - pdm), ndm + a * (m_ - ndm)
        if tr <= 0: continue
        pdi, ndi = 100 * pdm / tr, 100 * ndm / tr
        dx = 100 * abs(pdi - ndi) / (pdi + ndi) if pdi + ndi else 0.0
        ax = dx if ax is None else ax + a * (dx - ax)
        if i >= 2 * n: o[i] = ax
    return o


def x_ind(I, name, n=0):
    C, H, L = I.C, I.H, I.L
    if name == 'wr':
        def f():
            hh, ll = I.hh(n), I.ll(n)
            return [math.nan if nan(hh[i]) or hh[i] == ll[i] else -100 * (hh[i] - C[i]) / (hh[i] - ll[i]) for i in range(len(C))]
        return I.get('wr%d' % n, f)
    if name == 'ibs': return I.get('ibs', lambda: [0.5 if H[i] == L[i] else (C[i] - L[i]) / (H[i] - L[i]) for i in range(len(C))])
    if name == 'z':
        def f():
            m, sd = I.sma(n), I.sd(n)
            return [math.nan if nan(m[i]) or nan(sd[i]) or not sd[i] else (C[i] - m[i]) / sd[i] for i in range(len(C))]
        return I.get('z%d' % n, f)
    if name == 'adx': return I.get('adx', lambda: adx_arr(H, L, C))
    if name == 'macd':
        def f():
            a, b = ema_arr(C, 12), ema_arr(C, 26); m = [x - y for x, y in zip(a, b)]; sg = ema_arr(m, 9)
            return [x - y for x, y in zip(m, sg)]
        return I.get('macdh', f)
    if name == 'bbw':
        def f():
            m, sd = I.sma(20), I.sd(20); w = [math.nan if nan(m[i]) or nan(sd[i]) else 4 * sd[i] / m[i] for i in range(len(C))]
            o = [math.nan] * len(C)
            for i in range(120, len(C)):
                win = [x for x in w[i - 120:i] if not nan(x)]
                if win and not nan(w[i]): o[i] = sum(x <= w[i] for x in win) / len(win)
            return o
        return I.get('bbw', f)


def attach_ref(I, ref, T, C):
    """Perechi (din 13.12.2026): pretul pietei de referinta aliniat la lumanarile lui I (ultima inchidere cunoscuta)."""
    out, j, last = [], 0, math.nan
    for t in I.T:
        while j < len(T) and T[j] <= t: last = C[j]; j += 1
        out.append(last)
    first = next((x for x in out if not nan(x)), math.nan)
    out = [first if nan(x) else x for x in out]
    if not hasattr(I, 'refs'): I.refs = {}
    I.refs[ref] = out


def x_ref(I, ref, n):
    """z-score al log(pret / pret referinta) pe n lumanari."""
    def f():
        R = getattr(I, 'refs', {}).get(ref)
        if not R or nan(R[0]): return [math.nan] * len(I.C)
        lr = [math.log(c / r) for c, r in zip(I.C, R)]
        m, sd = sma_arr(lr, n), std_arr(lr, n)
        return [math.nan if nan(m[i]) or nan(sd[i]) or not sd[i] else (lr[i] - m[i]) / sd[i] for i in range(len(lr))]
    return I.get('rz_%s_%d' % (ref, n), f)


def x_signal(st, I, i):
    p, C, k = st['p'], I.C, st['p']['k']; a = I.atr[i]
    if nan(a) or i < 2: return None
    if p.get('h2') and not p['h1'] <= (I.T[i] + TFSEC[st['tf']]) // 3600 % 24 < p['h2']: return None    # filtru de ora (UTC), din 18.12.2026
    tl = p.get('tl', 0)
    s = I.sma(tl)[i] if tl else None
    if tl and nan(s): return None
    up_ok = (not tl) or C[i] > s; dn_ok = p.get('both') and ((not tl) or C[i] < s)
    if p.get('amax') or p.get('amin'):
        ax = x_ind(I, 'adx')[i]
        if nan(ax) or (p.get('amax') and ax > p['amax']) or (p.get('amin') and ax < p['amin']): return None
    d = 0
    if k == 'wr':
        w = x_ind(I, 'wr', p['n'])[i]
        if nan(w): return None
        d = 1 if up_ok and w < -100 + p['th'] else -1 if dn_ok and w > -p['th'] else 0
    elif k == 'ibs':
        b = x_ind(I, 'ibs')[i]; th = p['th'] / 100
        d = 1 if up_ok and b < th else -1 if dn_ok and b > 1 - th else 0
    elif k == 'ibs2':                       # 26.12.2026: doua lumanari la rand cu IBS mic (sau mare, pentru short)
        b = x_ind(I, 'ibs'); th = p['th'] / 100
        d = 1 if up_ok and b[i] < th and b[i - 1] < th else -1 if dn_ok and b[i] > 1 - th and b[i - 1] > 1 - th else 0
    elif k == 'ibsh':                       # 27.12.2026: intrare ca IBS; iesire cand inchide peste maximul lumanarii anterioare (x_exit)
        b = x_ind(I, 'ibs')[i]; th = p['th'] / 100
        d = 1 if up_ok and b < th else -1 if dn_ok and b > 1 - th else 0
    elif k == 'ibs3':                       # 27.12.2026: trei lumanari la rand cu IBS mic (sau mare, pentru short)
        b = x_ind(I, 'ibs'); th = p['th'] / 100
        d = 1 if up_ok and max(b[i], b[i - 1], b[i - 2]) < th else -1 if dn_ok and min(b[i], b[i - 1], b[i - 2]) > 1 - th else 0
    elif k == 'dn':
        n = p['n']; dn_run = all(C[i - j] < C[i - j - 1] for j in range(n)); up_run = all(C[i - j] > C[i - j - 1] for j in range(n))
        d = 1 if up_ok and dn_run else -1 if dn_ok and up_run else 0
    elif k == 'z':
        z = x_ind(I, 'z', p['n'])[i]
        if nan(z): return None
        d = 1 if up_ok and z < -p['th'] else -1 if dn_ok and z > p['th'] else 0
    elif k == 'rel':
        z = x_ref(I, p['ref'], p['n'])[i]
        if nan(z): return None
        d = 1 if up_ok and z < -p['th'] else -1 if dn_ok and z > p['th'] else 0
    elif k == 'kel':
        e = I.ema(p['n'])[i]
        d = 1 if up_ok and C[i] < e - p['th'] * a else -1 if dn_ok and C[i] > e + p['th'] * a else 0
    elif k == 'don':
        hh, ll = I.hh(p['n'])[i - 1], I.ll(p['n'])[i - 1]
        if nan(hh): return None
        d = 1 if up_ok and C[i] > hh else -1 if dn_ok and C[i] < ll else 0
    elif k == 'mom':
        n = p['n']
        if i < n: return None
        r = C[i] / C[i - n] - 1
        d = 1 if up_ok and r > 0 else -1 if dn_ok and r < 0 else 0
    elif k == 'macd':
        h = x_ind(I, 'macd')
        d = 1 if up_ok and h[i] > 0 >= h[i - 1] else -1 if dn_ok and h[i] < 0 <= h[i - 1] else 0
    elif k == 'sqz':
        q = x_ind(I, 'bbw')[i - 1]; m, sd = I.sma(20)[i], I.sd(20)[i]
        if nan(q) or nan(sd) or q > p['q'] / 100: return None
        d = 1 if up_ok and C[i] > m + 2 * sd else -1 if dn_ok and C[i] < m - 2 * sd else 0
    elif k == 'gap':                        # 29.12.2026: golul de la deschiderea New York-ului (indicii SUA, 15m)
        z = gap_z(I, i, p['w'])
        if z is None: return None
        d = 1 if up_ok and z < -p['th'] else -1 if dn_ok and z > p['th'] else 0
    elif k in ('hr', 'dow'):
        nt = I.T[i] + TFSEC[st['tf']]; g = time.gmtime(nt)
        if g.tm_hour != p['h'] or (k == 'dow' and g.tm_wday != p['wd']): return None
        d = p['d'] if (p['d'] == 1 and ((not tl) or C[i] > s)) or (p['d'] == -1 and ((not tl) or C[i] < s)) else 0
    if not d: return None
    sg = dict(dir=d, mb=p.get('mb', 24))
    if p.get('sk'): sg['stop'] = C[i] - d * p['sk'] * a
    if p.get('tk'): sg['tgt'] = C[i] + d * p['tk'] * a
    if p.get('tr'):
        sg['trail'] = p['tr'] * a
        sg.setdefault('stop', C[i] - d * p['tr'] * a)
    if p.get('inv'):          # strategia INVERSATA: pozitia opusa, cu aceleasi momente de intrare/iesire (stopul devine tinta si invers)
        sg = dict(dir=-d, odir=d, mb=sg['mb'], **({'tgt': sg['stop']} if sg.get('stop') is not None else {}), **({'stop': sg['tgt']} if sg.get('tgt') is not None else {}))
    return sg


def ny_offset(t):
    """Diferenta ora New York fata de UTC (ora de vara SUA: a doua duminica din martie - prima duminica din noiembrie, la 02:00)."""
    y = time.gmtime(t).tm_year
    def sunday(m, nth):
        d1 = dt.date(y, m, 1); first = 1 + (6 - d1.weekday()) % 7
        return dt.datetime(y, m, first + 7 * (nth - 1), tzinfo=dt.timezone.utc).timestamp()
    start, end = sunday(3, 2) + 7 * 3600, sunday(11, 1) + 6 * 3600     # 02:00 ora locala, in UTC
    return -4 * 3600 if start <= t < end else -5 * 3600


def gap_z(I, i, w):
    """29.12.2026: golul de la deschiderea sesiunii New York (09:30), masurat la inchiderea lumanarii de 15m care se termina la
    09:30 + 15*w min: (pret acum / inchiderea sesiunii precedente, lumanarea 15:45-16:00) - 1, impartit la volatilitatea zilnica
    estimata din ultimele 480 de lumanari de 15m (deviatia standard x radical din 96). None daca nu e momentul potrivit."""
    if i < 481: return None
    te = I.T[i] + 900; lt = te + ny_offset(te); g = time.gmtime(lt)
    if g.tm_wday > 4 or g.tm_hour * 60 + g.tm_min != 570 + 15 * w: return None
    day = lt // 86400; pc = None
    for j in range(i - 1, max(i - 400, 0), -1):
        tj = I.T[j]; lj = tj + ny_offset(tj); gj = time.gmtime(lj)
        if lj // 86400 < day and gj.tm_hour == 15 and gj.tm_min == 45: pc = I.C[j]; break
    if pc is None: return None
    def f():
        C = I.C; r = [0.0] + [math.log(C[k] / C[k - 1]) for k in range(1, len(C))]; o = [math.nan] * len(C); s1 = s2 = 0.0
        for k in range(len(C)):
            s1 += r[k]; s2 += r[k] * r[k]
            if k >= 480: s1 -= r[k - 480]; s2 -= r[k - 480] ** 2
            if k >= 479: o[k] = math.sqrt(max(s2 / 480 - (s1 / 480) ** 2, 0) * 480 / 479) * math.sqrt(96)
        return o
    v = I.get('v15d', f)[i - 1]
    if nan(v) or not v: return None
    return (I.C[i] / pc - 1) / v


def x_exit(st, I, k, pos):
    p, C, d = st['p'], I.C, pos.get('odir', pos['dir']); kind = p['k']
    if kind == 'wr': w = x_ind(I, 'wr', p['n'])[k]; return (not nan(w)) and (w > -50 if d == 1 else w < -50)
    if kind == 'ibsh': return C[k] > I.H[k - 1] if d == 1 else C[k] < I.L[k - 1]
    if kind in ('ibs', 'ibs2', 'ibs3'): b = x_ind(I, 'ibs')[k]; return b > 0.7 if d == 1 else b < 0.3
    if kind == 'dn': return C[k] > C[k - 1] if d == 1 else C[k] < C[k - 1]
    if kind == 'z': z = x_ind(I, 'z', p['n'])[k]; return (not nan(z)) and (z > 0 if d == 1 else z < 0)
    if kind == 'kel': e = I.ema(p['n'])[k]; return C[k] > e if d == 1 else C[k] < e
    if kind == 'rel': z = x_ref(I, p['ref'], p['n'])[k]; return (not nan(z)) and (z > 0 if d == 1 else z < 0)
    if kind == 'don':
        m = max(2, p['n'] // 2); ll, hh = I.ll(m)[k - 1], I.hh(m)[k - 1]
        return (not nan(ll)) and (C[k] < ll if d == 1 else C[k] > hh)
    if kind == 'macd': h = x_ind(I, 'macd'); return h[k] < 0 if d == 1 else h[k] > 0
    return False                                  # mom / sqz / hr / dow / gap: iesire pe timp (mb), stop sau tinta


def signal(st, I, i):
    sg = raw_signal(st, I, i)
    if sg and not regime_ok(st, I, i, sg['dir']): return None
    if sg and not vol_ok(st, I, i): return None
    return sg


def raw_signal(st, I, i):
    if st['fam'] == 'X': return x_signal(st, I, i)
    p, C, a = st['p'], I.C, I.atr[i]
    if nan(a): return None
    f = st['fam']
    if f == 'VOTE':
        if i < 1: return None
        v = vote_sum(st, I); k = p['k']
        if v[i] >= k and v[i - 1] < k: return dict(dir=1, stop=C[i] - 3 * a, mb=500)
        if v[i] <= -k and v[i - 1] > -k: return dict(dir=-1, stop=C[i] + 3 * a, mb=500)
        return None
    if f == 'MR':
        s, (v, mir) = I.sma(p['tl'])[i], mr_val(p['ind'], I, i)
        if nan(s) or nan(v): return None
        sk = p.get('sk')
        if C[i] > s and v < p['th']: return dict(dir=1, mb=p['mb'], **({'stop': C[i] - sk * a} if sk else {}))
        if p['both'] and C[i] < s and v > mir - p['th']: return dict(dir=-1, mb=p['mb'], **({'stop': C[i] + sk * a} if sk else {}))
        return None
    if f == 'RSI2':
        s, r = I.sma(p['tl'])[i], I.rsi[i]
        if nan(s): return None
        sk = p.get('sk')                                         # stop de siguranta la sk x ATR (din 07.12.2026)
        if C[i] > s and r < p['lo']: return dict(dir=1, mb=p['mb'], **({'stop': C[i] - sk * a} if sk else {}))
        if p['both'] and C[i] < s and r > 100 - p['lo']: return dict(dir=-1, mb=p['mb'], **({'stop': C[i] + sk * a} if sk else {}))
    elif f == 'BOLL':
        m, sd, s = I.sma(p['n'])[i], I.sd(p['n'])[i], I.sma(p['tl'])[i]
        if nan(sd) or nan(s): return None
        if C[i] < m - p['k'] * sd and C[i] > s: return dict(dir=1, mb=48)
        if C[i] > m + p['k'] * sd and C[i] < s: return dict(dir=-1, mb=48)
    elif f == 'EMA':
        if i < p['b']: return None
        ea, eb = I.ema(p['a']), I.ema(p['b'])
        tr = {'trail': p['tr'] * a} if p.get('tr') else {}      # varianta cu trailing-stop (tr x ATR)
        if ea[i] > eb[i] and ea[i - 1] <= eb[i - 1]: return dict(dir=1, stop=C[i] - 3 * a, mb=500, **tr)
        if ea[i] < eb[i] and ea[i - 1] >= eb[i - 1]: return dict(dir=-1, stop=C[i] + 3 * a, mb=500, **tr)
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
    if f == 'X': return x_exit(st, I, k, pos)
    if f == 'RSI2': return I.rsi[k] > p['hi'] if pos['dir'] == 1 else I.rsi[k] < 100 - p['hi']
    if f == 'MR': return mr_exit(p['ind'], I, k, pos['dir'])
    if f == 'BOLL': m = I.sma(p['n'])[k]; return C[k] >= m if pos['dir'] == 1 else C[k] <= m
    if f == 'EMA': ea, eb = I.ema(p['a']), I.ema(p['b']); return ea[k] < eb[k] if pos['dir'] == 1 else ea[k] > eb[k]
    if f == 'VWAPDEV': return C[k] >= I.vwap[k] if pos['dir'] == 1 else C[k] <= I.vwap[k]
    if f == 'VOTE': v = vote_sum(st, I); return v[k] < p['k'] if pos['dir'] == 1 else v[k] > -p['k']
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


def step(S_, st, I, mk, out, ev, track=None):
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
        if track is not None: track.append(S_['pos']['dir'] if S_.get('pos') else 0)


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
    if cap is None and 'cap' in L.get('src', {}).values():      # din 20.12.2026: nu amestecam preturile Yahoo cu cele Capital.com
        errs.append('fara Capital.com: pietele cu pret Capital asteapta rularea urmatoare')
    for st in S:
        key = st['m'] + '_' + st['tf']
        if cap is None and L.get('src', {}).get(key) == 'cap': continue      # login picat: lumanarile ratate se proceseaza la rularea urmatoare
        try:
            if key not in feeds:
                B = fetch(st['m'], st['tf'], cap)
                if len(B) < 260: raise RuntimeError('date putine %d' % len(B))
                if src_of(st['m'], st['tf'], cap) == 'cap' and L.get('src', {}).get(key) != 'cap': migrate(L, st['m'], st['tf'], B)
                feeds[key] = Ind(B)
            I = feeds[key]
            if I is None: continue
            ref = st['p'].get('ref')                     # perechi: pretul pietei de referinta
            if ref and ref not in getattr(I, 'refs', {}):
                try:
                    RI = feeds.get(ref + '_' + st['tf'])
                    if RI is not None: attach_ref(I, ref, RI.T, RI.C)
                    else: RB = fetch(ref, st['tf'], cap); attach_ref(I, ref, [b['t'] for b in RB], [b['c'] for b in RB])
                except Exception as e:
                    errs.append(f'{key} ref {ref}: {e}'); continue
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
