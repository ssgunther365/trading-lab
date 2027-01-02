# Registru de cercetare

Ce s-a testat, ce a ieșit și ce urmează. Cea mai nouă sesiune e sus.

## Următorul subiect
h) Bilanț forward repetat săptămânal (următorul ~07.01), cu aceeași metodă (rezultatul real comparat cu ce așteptam din backtest, pe grupe). **De urmărit pe demo:** US30 „golul de deschidere” (prima intrare 31.12: preț cu 0,10% mai prost decât laboratorul — de văzut la următoarele), cele 4 strategii zilnice (intrare la 22:00 UTC, spread mare), indicii MR 1h/4h (sub așteptări la 31.12). Apoi g) sentimentul clienților (state/sentiment.csv, pe la mijlocul lui ianuarie). **Închise:** IBS pe 1h/2h/4h (25.12); IBS zilnic pe crucile FX noi (26.12); ibsh doar UK100 (27.12); ieșiri alternative IBS zilnic (28.12); momentum intraday, golul pe DAX/UK100 (29.12); golul de weekend, sesiunea asiatică / Londra pe FX (30.12); **filtrul de context zilnic pentru 1h/4h (31.12): îmbunătățește puțin calitatea, dar taie jumătate din tranzacții — nu se folosește; Connors RSI pe 1h/4h/1d (01.01): nivel de noroc; mai multe poziții pe indici deodată nu strică rezultatul (01.01); legătura între piețe „A urmează mișcarea lui B” pe 1h (02.01): nivel de noroc; sentimentul, primă privire (02.01): nimic încă, se reia pe la 16.01.**

## 2027-01-02 · Legătura între piețe („piața A urmează mișcarea lui B”, 1h) + prima privire la sentimentul clienților

**Rezumat**
- Cont demo: **−3,33% de la start** (~967 €; ieri −3,51%). E sâmbătă, piețele sunt închise (doar BTC). Închisă de ieri: **BTC z-score inversat 1h +1,16% din preț** (short, azi 11:00 UTC; a venit notificarea de câștig). Deschise: GBPUSD Donchian inversat (long, din 14.12), US500 RSI2 4h și US500 Williams %R 4h (long), EURUSD Keltner 15m seara (long), USDJPY z inversat 4h (long), GBPJPY pereche (long).
- Cercetare: **9.828 de variante noi** (+58.968 de rulări placebo) — **nimic nu trece peste nivelul de noroc**. Sentimentul clienților: încă prea puține date, fără semnal vizibil.
- Nimic pus pe demo, nimic scos, cod neschimbat. Pe demo rămân 42 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:16 UTC), fără erori în log (ultima eroare de date: 19.12; pe 01.01 la 22:02 un „piață închisă, reîncerc” la BTC, rezolvat singur după 5 minute).

**1. „A urmează mișcarea lui B”** (idee nouă): o mișcare mare a pieței B în ultima oră / 4 ore / 24 de ore (măsurată în abateri standard, prag 1,5 / 2 / 2,5) → tranzacție pe piața A în aceeași direcție („urmează”) sau invers („întoarce”), ținută 4 / 12 / 24 de ore; long și short. Piețe: 5 indici, aur, argint, petrol, EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, BTC = 182 de perechi A–B. Total **9.828 de variante**. Placebo: aceeași grilă cu mișcarea lui B luată cu 1 săptămână – 7 luni în urmă (6 rulări; fără legătură reală cu prezentul).

| | Trec pragurile (70% + 30%) |
|---|---|
| real | **45** |
| placebo (6 rulări) | 46 / 62 / 71 / 72 / 99 / 192 |

- Realul e **sub toate rulările placebo** → legăturile între piețe nu aduc nimic pe 1h (prețurile se ajustează între ele în mai puțin de o oră).
- Singurul grup cu vecini care trec: „US100 long după o scădere mare a US500 pe 24 de ore” — e de fapt revenirea la medie pe indici, pe care o avem deja; doar 49–59% pe plus. **Nu se adaugă.**

**2. Sentimentul clienților** (state/sentiment.csv, 07.12 – 02.01, ~26 de zile, 12 piețe, din oră în oră): am comparat procentul de clienți long (nivel, abatere față de media ultimelor 5 zile, schimbare pe 24 de ore, și schimbarea „curățată” de mișcarea prețului) cu mișcarea prețului în următoarele 4 și 24 de ore.
- Pe medie, legăturile sunt practic zero (−0,09 … +0,01 pe o scară de la −1 la 1), iar eroarea de măsură e ±0,08 (4 ore) și ±0,21 (24 de ore). Nicio piață nu iese clar din zona întâmplării. Nivelul brut pare ușor pozitiv (+0,1), dar în 26 de zile el se schimbă foarte lent, deci e practic o singură observație pe piață.
- **Concluzie: încă nu se poate spune nimic.** Se reia pe la 16.01 (~6 săptămâni de date), cu 24 de ore ca orizont principal.

**Adăugat în laborator:** nimic. Pe demo: nimic. Scos: nimic. Cod neschimbat (scripturile au rulat separat).

**Risc de noroc:** 9.828 de variante noi azi (plus 58.968 de rulări placebo și ~70 de comparații de sentiment); în total ~219.400 de la 11.12.

**Propun (decide Bogdan):** nimic nou. Rămân deschise propunerile din 31.12 (plafonul de expunere 6x → 8x pe demo; mărime mai mare după o zi slabă). Următorul pas important e bilanțul forward din ~07.01.

## 2027-01-01 · Familie nouă: Connors RSI (1h / 4h / zilnic, 23 de piețe) + „prea multe poziții pe indici deodată?”

**Rezumat**
- Cont demo: **−3,51% de la start** (~965 €; ieri −2,58%). Săptămâna asta −2,0% (limita e −6%). Închise de ieri după-amiază: **US500 Williams %R 4h −1,57% din preț (stop), US500 RSI2 4h −0,91% (stop), US30 golul de deschidere −0,51% (stop, prima lui tranzacție)** — toate trei în aceeași scădere a indicilor din 31.12; **BTC z-score inversat 1h +0,36%** (azi noapte). Deschise: GBPUSD Donchian inversat (long, din 14.12), US500 RSI2 4h și US500 Williams %R 4h (long, reintrate la 31.12 seara), EURUSD Keltner 15m seara (long), USDJPY z inversat 4h (long), GBPJPY pereche (long).
- Cercetare: **5.520 de variante noi** (+33.120 de rulări placebo). Connors RSI **nu trece peste nivelul de noroc**. Analiza „multe poziții pe indici deodată” arată că nu e nevoie de o limită nouă.
- Nimic pus pe demo, nimic scos, cod neschimbat. Pe demo rămân 42 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:16 UTC), fără erori în log (ultima eroare de date: 19.12). Notificările: doar câștigurile (BTC +0,36% azi noapte).

**1. Connors RSI** (idee nouă, netestată până acum): media a trei lucruri — RSI pe 3 lumânări, RSI pe 2 al „șirului” de lumânări în sus/jos la rând și locul ultimei mișcări între ultimele 100. Intrare long când e sub prag (5 / 10 / 15 / 20 / 25), short când e peste 100 − prag; ieșire când trece de 50 sau de 70; cu/fără filtru de trend (media 200), doar long sau și short, cu/fără ADX < 25; stop 5 ATR, durată max. 24 (1h) / 12 (4h) / 10 zile. Piețe: 5 indici, aur, argint, petrol, 15 perechi FX. 80 × 23 × 3 intervale = **5.520 de variante**. Placebo: 6 rulări cu indicatorul decalat la întâmplare față de preț (aceeași frecvență de semnale, fără legătură cu prețul).

| | Trec pragurile (70% + 30%) | Placebo (6 rulări) |
|---|---|---|
| toate | 39 | 20–28 |
| cel mai bun „careu” piață × interval | 5 (AUDUSD 4h) | 3–6 |
| platou (≥3 praguri vecine la rând) | niciunul | – |

- Puțin peste placebo pe ansamblu, dar nicio piață nu iese din zona întâmplării, iar USDJPY zilnic „trece” de 3 ori în fiecare rulare placebo (efectul trendului, nu al indicatorului). Cele mai bune (AUDUSD 4h, EURCHF 4h: 69–73% pe plus, PF 1,4–1,5) seamănă cu ce avem deja din Williams %R / z-score. **Nu se adaugă.**

**2. Mai multe poziții pe indici în aceeași direcție** (pe 31.12 trei long-uri pe indici au luat stop în aceeași zi): cele 1.872 de tranzacții pe indici ale strategiilor de pe demo, în 3 ani, împărțite după câte alte poziții în aceeași direcție erau deja deschise la intrare.

| Deja deschise | Tranzacții | Pe plus | Medie/tranzacție | PF |
|---|---|---|---|---|
| 0 | 326 | 67% | +0,13% | 1,53 |
| 1 | 376 | 72% | +0,13% | 1,53 |
| 2 | 342 | 72% | +0,25% | 2,10 |
| 3 | 339 | 68% | +0,15% | 1,61 |
| 4 sau mai multe | 489 | 74% | +0,25% | 2,41 |

- Intrările făcute când alte strategii sunt deja în poziție (scăderi mai adânci) sunt **la fel de bune sau mai bune**. O limită „max. 2 poziții pe indici” ar tăia exact unele dintre cele mai bune tranzacții. Prețul: zilele proaste vin grupat (ca 31.12), dar plafonul de expunere 6x deja limitează. **Nu propun nicio schimbare.**

**Adăugat în laborator:** nimic. Pe demo: nimic. Scos: nimic. Cod neschimbat (scripturile au rulat separat).

**Risc de noroc:** 5.520 de variante noi azi (plus 33.120 de rulări placebo); în total ~209.500 de la 11.12.

**Propun (decide Bogdan):** nimic nou. Rămân deschise propunerile din 31.12 (plafonul de expunere 6x → 8x pe demo; mărime mai mare după o zi slabă). Contul e la −3,5%, pe seama indicilor în creșterea/volatilitatea de final de an; bilanțul forward din ~07.01 spune dacă indicii MR rămân sub așteptări.

## 2026-12-31 · h) Bilanț forward pe grupe + filtru „ziua de ieri a fost slabă” pentru revenirea la medie pe 1h/4h

**Rezumat**
- Cont demo: **−2,58% de la start** cu pozițiile deschise (~974 €; ieri −0,86%). Închise din 30.12 seara: USDJPY Keltner inversat 1h −0,02%, USDJPY z inversat 4h −0,05%, USDJPY MACD 4h −0,19% (stop), **US100 Bollinger %b 1h −1,02% (stop, US100 a scăzut ~1% azi)** — toate 4 pe minus. Deschise: GBPUSD Donchian inversat (long, din 14.12), US500 RSI2 4h și US500 Williams %R 4h (long), GBPJPY pereche (long), **US30 golul de deschidere (long, prima intrare, azi 09:46 NY)**.
- Bilanț forward: **nicio strategie nu are încă destule tranzacții (max. 6 din 30 cerute)**; pe grupe, totul e în limitele întâmplării, cu excepția indicilor (sub așteptări, vezi mai jos). Nimic scos.
- Cercetare: **~6.700 de variante noi** (+80.600 de rulări placebo). Filtrul „ziua de ieri închisă slab” face strategiile ceva mai bune, dar taie jumătate din tranzacții și scade profitul total → **nu se adaugă**. Nimic pus pe demo, cod neschimbat. Pe demo rămân 42 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:26 UTC), fără erori în log (ultima eroare de date: 19.12).
- **Plafonul de expunere 6x a blocat 4 semnale pe 30.12 seara** (UK100 Williams %R 1h, UK100 z-score 1h, GBPUSD ibs2 1d, UK100 ibsh 1d) și 2 pe 24.12 — ~12% din semnale în total. Cele două UK100 1h au câștigat în laborator (+0,17%, +0,28%). E o limită de risc: nu am schimbat-o (vezi propunerea).
- US30 golul de deschidere, prima intrare: demo 49.679,2 la 14:46:48 UTC, laborator 49.627,7 (deschiderea lumânării de 14:45) → **cu 0,10% mai prost**, adică cam cât câștigă în medie o tranzacție (0,14%). E o singură tranzacție (prețul a urcat în cele ~2 minute); de urmărit la următoarele. Dacă diferența rămâne ~0,1%, strategia nu merită pe demo.

**1. Bilanț forward (strategiile de pe demo, tranzacțiile din laborator de la 07.12 până azi):** pentru fiecare strategie am luat câștigul mediu și împrăștierea pe tranzacție din backtestul complet (~3 ani) și am comparat cu ce a ieșit în forward, la același număr de tranzacții. „z” = cât de departe e rezultatul de așteptare (între −2 și +2 = normal).

| Grupă | Strategii | Tranzacții forward | Pe plus (backtest) | Net forward | Așteptat | z |
|---|---|---|---|---|---|---|
| Indici, revenire la medie 1h/4h | 15 | 22 | 55% (72%) | **−4,0%** | +2,6% | **−2,4** |
| FX, revenire la medie 1h/2h/4h | 12 | 8 | 100% (72%) | +1,7% | +0,7% | +1,0 |
| FX 15m (seara / dimineața) | 5 | 10 | 70% (71%) | +0,2% | +0,4% | −0,3 |
| Inversate și trend (USDJPY, BTC, GBPUSD Donchian) | 5 | 11 | 64% (44%) | +8,8% | +1,7% | +1,8 |
| Zilnice + golul de deschidere | 5 | 1 | 100% (70%) | +0,1% | +0,2% | 0,0 |

- Indicii: aproape toată pierderea vine din **3 tranzacții short oprite la stop în creșterea din decembrie** (US500 RSI2 4h −2,2%, UK100 z-score 1h −0,8% și −0,7%) și din stopul de azi pe US100 Bollinger (−1,3%). În backtest, aceleași short-uri au fost bune (US500 RSI2 4h short: 31 de tranzacții, PF 2,8; UK100 z short: 46, PF 2,0). Tranzacțiile se suprapun în aceleași zile, deci z −2,4 exagerează: e un semnal de atenție, nu un motiv de scoatere.
- 15 din 42 de strategii nu au avut nicio tranzacție (mai ales EURUSD 1h/15m și GBPUSD 4h, doar long cu filtru de trend, în timp ce EURUSD scade). Normal pentru ele: și în backtest au pauze de 1–2 luni.
- BTC inversat (+8,2% din 4 tranzacții) ține tot rezultatul pozitiv; fără el, restul fac −1,3% în forward față de ~+4% așteptat.

**2. Filtru „ziua de ieri a fost slabă” pentru revenirea la medie pe 1h/4h** (idee nouă: o scădere pe 1h într-o zi care s-a închis deja slab ar reveni mai sigur). Strategii de bază: 14 piețe (indici, aur, argint, petrol, 6 perechi FX) × 1h/4h × 10 rețete (Williams %R, z-score, Keltner) × cu/fără trend × long sau long+short = 1.120. Pe fiecare, 6 filtre după ziua anterioară completă (ziua 22:00–22:00 UTC): IBS < 0,5; IBS < 0,3; RSI2 zilnic < 30; RSI2 < 10; intrare sub minimul de ieri; închidere sub media de 5 zile (oglindit pentru short) = **6.720 de variante**. Placebo: 12 rulări cu tranzacții alese la întâmplare, în același număr.

| Filtru | Trec pragurile (real) | Placebo (min / mediană / max) | Mai bun ca baza în AMBELE perioade (real) | Placebo |
|---|---|---|---|---|
| IBS de ieri < 0,5 | 30 | 23 / 33 / 39 | **245** | 147 / 167 / 177 |
| IBS de ieri < 0,3 | 24 | 18 / 25 / 31 | **187** | 100 / 116 / 137 |
| intrare sub minimul de ieri | 44 | 33 / 37 / 47 | **245** | 153 / 171 / 181 |
| RSI2 zilnic < 30 / < 10 | 15 / 7 | 11–25 / 6–13 | 75 / 41 | 98–121 / 41–58 (mai prost ca întâmplarea) |
| sub media de 5 zile | 16 | 18–26 | 108 | 122–153 (mai prost) |

- „Ziua de ieri închisă jos” și „intrare sub minimul de ieri” chiar îmbunătățesc calitatea, peste nivelul de noroc. Dar **nu fac să treacă strategii noi** (numărul de treceri e la nivel de placebo), pentru că taie ~jumătate din tranzacții.
- Pe strategiile de pe demo (1h/2h/4h, fără cele inversate), toate împreună:

| | Primele 70% | Ultimele 30% |
|---|---|---|
| fără filtru | 1.953 tr., 70% pe plus, PF 1,75, +232% | 781 tr., 71% pe plus, PF 1,97, +128% |
| IBS de ieri < 0,5 | 885 tr., 72%, PF 1,94, +132% | 352 tr., 73%, PF 2,18, +76% |
| intrare sub minimul de ieri | 934 tr., 70%, PF 1,82, +131% | 384 tr., 74%, PF 2,12, +83% |

(sume de procente pe tranzacție, levier 1:1). Pe indici ajută mai mult, pe FX aproape deloc. **Procentul de tranzacții pe plus crește doar cu 1–3 puncte, iar profitul total scade cu 35–45%** → pentru „multă activitate” nu merită. **Nu se adaugă nimic.**

**Adăugat în laborator:** nimic. Pe demo: nimic. Scos: nimic. Cod neschimbat (scripturile grilei au rulat separat).

**Risc de noroc:** ~6.700 de variante noi azi (plus ~80.600 de rulări placebo); în total ~204.000 de la 11.12.

**Propun (decide Bogdan):**
1. Plafonul de expunere 6x a tăiat ~12% din semnale (4 doar pe 30.12). Opțiuni: îl lași așa (mai sigur) sau îl ridici la 8x pe demo, ca forward-ul să fie complet. Nu l-am schimbat.
2. (idee, nu acum) Mărime puțin mai mare (de ex. risc 0,75% în loc de 0,5%) doar când ziua de ieri s-a închis slab — schimbă riscul, deci doar cu acordul tău și după bilanțul din ianuarie.

## 2026-12-30 · Golul de weekend (toate piețele) + mișcarea din sesiunea asiatică / deschiderea Londrei pe FX

**Rezumat**
- Cont demo: **−0,86% de la start** cu pozițiile deschise (~991 €; ieri −0,2%). Închise din 29.12 seara: US100 RSI2 1h +0,03%, US100 MR pb 1h +0,11%, USDJPY MACD 4h +0,25% (țintă), US500 4h RSI2 +0,15%, US500 4h wr +0,17% — pe plus; USDJPY 15m z −0,27% (stop), EURUSD 15m seara −0,07% — pe minus (5 din 7 pe plus). Deschise: GBPUSD Donchian inversat (long, din 14.12), GBPJPY pereche (long), USDJPY MACD 4h, USDJPY z inversat 4h și USDJPY kel inversat 1h (toate trei short pe USDJPY, de azi dimineață).
- Cercetare: **~10.600 de variante noi** (+~63.000 de rulări placebo). **Nimic nu trece peste nivelul de noroc.** Nimic pus pe demo, nimic scos, cod neschimbat. Pe demo rămân 42 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:26 UTC), fără erori noi în log (ultima eroare de date: 19.12). US30 „golul de deschidere” (pus ieri) e armat pe demo; încă niciun semnal (cere un gol mare în jos).

**1. Golul de weekend** (1h, 23 de piețe: indici, aur, argint, petrol, 15 perechi FX; ~156 de deschideri de săptămână): golul = prețul la 1 / 2 / 3 ore după deschiderea de duminică seara față de închiderea de vineri, împărțit la volatilitatea zilnică (prag 0,25–1); întors (fade) sau continuat; doar long sau long+short; ieșire după 4 / 8 / 24 / 48 de ore sau la „umplerea golului”; stop 0 / 0,5 / 1 × volatilitatea zilnică. Golurile de weekend sunt mici, așa că doar pragul 0,25 dă destule tranzacții: **1.956 de variante testate efectiv**.

| | Trec real | Placebo (6 rulări, golurile amestecate) |
|---|---|---|
| toate | 110 | 32–62 |
| US100 (în principal continuare: gol în sus → long) | 28 | 0–13 |
| EURCHF / AUDNZD (fade, 1 oră) | 22 / 14 | 0 |

- Arată ceva peste noroc pe ansamblu, dar **doar ~10 tranzacții pe an pe piață** (30–40 în primele 70%, 15–20 în ultimele 30%), deci la limita minimă. Exemplul cel mai bun (US100, gol în sus → long 8 ore) are PF 4,2 în primele 70% și doar 1,1 în ultimele 30%.
- Probă suplimentară: „cumpără luni când indicele deschide în jos, ține 24 de ore” pe US100 / US500 / US30 arată bine în ultimele 30% (PF 2–6), dar în primele 70% e slab sau pe minus (US500, US30, DAX), are 10–39 de tranzacții și seamănă mult cu „long pe indici luni”, care a câștigat din creșterea generală a pieței. **Nu se adaugă.**

**2. FX: mișcarea dintr-o fereastră, întoarsă sau continuată** (15m, 15 perechi FX, ~740 de zile): ferestre (UTC) 00–07 și 00–06 (sesiunea asiatică, intrare la deschiderea Londrei), 07–08 și 07–09 (prima oră de Londra), 12–14 (înainte de New York), 21–00 (seara); prag 0,25–1 × volatilitatea zilnică; fade/continuare; long sau long+short; ieșire după 2 / 4 / 8 ore sau la revenirea la prețul de început; stop 0 / 0,5 / 1. **8.577 de variante testate efectiv.**

| | Trec real | Placebo (6 rulări) |
|---|---|---|
| toate | **57** | **49–117** = noroc |
| cea mai bună „căsuță” (AUDUSD 12–14, fade) | 17 | max 8 pe ea; dar alte căsuțe ajung la 12–32 în placebo |

- Concluzie: pe FX, mișcarea din sesiunea asiatică sau din prima oră de Londra **nu se întoarce și nu continuă** într-un mod care să acopere costul. Revenirea la medie pe FX 15m merge doar cu indicatorii deja folosiți (z / Keltner seara pe EURUSD/EURJPY, dimineața pe USDJPY).

**Adăugat în laborator:** nimic. Pe demo: nimic. Scos: nimic. Cod neschimbat (scriptul grilei a rulat separat, nu e în repo).

**Risc de noroc:** ~10.600 de variante noi azi (plus ~63.000 de rulări placebo și ~200 de probe); în total ~197.300 de la 11.12.

**Propun (decide Bogdan):** nimic nou de decis. Mâine/poimâine: bilanțul forward pe grupe (h).

## 2026-12-29 · Interval nou de idei: golul de la deschiderea bursei (indici, 15m) + „momentum intraday”

**Rezumat**
- Cont demo: **−0,2% de la start** (~997 €; ieri −0,43%). Închise din 28.12 seara: USDJPY z inversat 4h +0,39%, USDJPY kel inversat 1h +0,06%, US100 MR pb 1h +0,02%, US500 4h wr +0,29%, US100 RSI2 1h +0,14% (azi) — pe plus; BTC z inversat 1h −0,42% — pe minus. Deschise: GBPUSD Donchian inversat (long, din 14.12), USDJPY MACD 4h (long, din 23.12).
- Forward în laborator (strategiile de pe demo, din 07.12): 39 de tranzacții închise, 27 pe plus (69%), +7,1% în total; **fără BTC inversat restul fac −1,1%** (ieri −1,9%). Maxim 4 tranzacții pe strategie: încă nimic de confirmat sau respins.
- Cercetare: **3.960 de variante noi** (+47.500 de rulări placebo). **„Cumpără golul de deschidere” pe indicii SUA trece**: dacă la 09:45 New York indicele e mult sub închiderea de ieri, revine în următoarele ~2 ore. Cel mai clar pe US30. „Momentum intraday” nu trece nicăieri; pe DAX și UK100 golul nu merge.
- Pus pe demo: 1 (**US30 15m gap**). Doar în laborator: 2 (US500, US100, aceeași regulă). Scos: nimic. Pe demo sunt acum 42 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:21 UTC), fără erori noi în log (ultima: întrerupere de date pe 28.12 dimineața, reluată singură).

**1. Grila (scriptul separat, pe istoricul de 15m din 2024):** US100, US500, US30 (sesiune 09:30–16:00 New York), DAX (09:00–17:30 Frankfurt), UK100 (08:00–16:30 Londra), cu ora de vară corectă.
- „Golul”: prețul la 15 / 30 / 45 de minute după deschidere față de închiderea sesiunii de ieri, împărțit la volatilitatea zilnică (prag 0,25–1,5); închidere a golului (fade) sau continuare; doar long sau long+short; ieșire la închiderea golului, la sfârșitul zilei sau după 1 / 2 ore; stop 0 / 0,5 / 1 × volatilitatea zilnică = 3.600 de variante.
- „Momentum intraday”: direcția de la închiderea de ieri până la 30 / 60 de minute după deschidere, intrare cu 60 / 30 / 15 minute înainte de închidere, ieșire la închidere = 360 de variante.
- Placebo: 12 rulări cu valorile golului amestecate între zile.

| | Trec real | Placebo (12 rulări) |
|---|---|---|
| toate | 47 | 10–61 (mediană ~28) = pe ansamblu, nivel de noroc |
| **US30, fade** | **36** | 0–19 |
| cea mai bună „căsuță” piață × fade/continuare | 36 (US30 fade) | max. 23 (în toate 12 rulările) |
| momentum intraday | 0 | 0 |
| DAX / UK100 | 0 | 0–19 |

**2. Probe pe motorul real** (familie nouă `gap` în engine.py; volatilitatea estimată din ultimele 480 de lumânări de 15m, ca să meargă și în bucla live, care vede doar ~10 zile):

| Strategie (doar long, intrare 09:45 NY, ieșire după 9 lumânări ≈ 2,5 ore, stop 5 ATR) | Primele 70% | Ultimele 30% | Decizie |
|---|---|---|---|
| **US30_15m_X_gap-1-0.75-0-0-9-5** | 55 tr., 58% pe plus, PF 2,04, +7,8%, cădere 1,6% | 26 tr., 58% pe plus, PF 1,99, +3,4%, cădere 2,7% | laborator și demo |
| US500 (aceeași regulă) | 54 tr., 50%, PF 1,61, +5,8% | 25 tr., 56%, PF 1,84, +3,2% | doar laborator |
| US100 (aceeași regulă) | 56 tr., 50%, PF 1,39, +5,8% | 32 tr., 63%, PF 1,81, +6,1% | doar laborator (la prag 1,0 pică) |

- US30: **toți cei 12 vecini trec** (prag 0,75 / 1,0; ieșire după 7 / 9 / 11 lumânări; stop 3 / 5 ATR). La costuri ×2 PF 1,74 / 1,69, la ×3 PF 1,50 / 1,44 — trece. Intrare la 09:45 trece, la 10:15 trece, la 10:00 e la limită. Pe semestre (%): −0,3 / +1,1 / +3,3 / +2,6 / +4,9 / −0,5 — 4 din 6 pe plus.
- Bucla live calculează exact același semnal ca backtestul (209 din 209 de zile verificate pe ferestre de 1.000 de lumânări).
- Puncte slabe: ~2–3 tranzacții pe lună; câștig mic pe tranzacție (~0,13%), deci sensibil la cost; **a doua jumătate din 2026 e ușor pe minus**; pe ansamblul grilei rezultatul e aproape de noroc — doar US30 iese clar în evidență. PF ~2 nu trebuie așteptat în viitor. Pe demo intrarea vine la ~09:46–09:50 NY (bucla rulează la 5 minute).

**Cod:** engine.py: familie nouă `gap` (funcțiile `ny_offset` și `gap_z`), 3 strategii în R, 1 în DEMO_IDS. capital_demo.py: doar numele afișat (US30 era deja permis). Limitele de risc neschimbate. Verificat: compilare + simularea pe istoricul local a tuturor strategiilor pe US30 / US500 / US100, 1d și 2h (fără erori).

**Risc de noroc:** ~3.960 de variante noi azi (plus ~47.500 de rulări placebo și ~80 de probe); în total ~186.700 de la 11.12.

**Propun (decide Bogdan):** nimic nou de decis.

## 2026-12-28 · d) Ieșiri pentru IBS zilnic (ibs / ibs2 / ibs3) + diferența de preț demo față de laborator

**Rezumat**
- Cont demo: **−0,43% de la start** (~985 € cu pozițiile deschise; ieri −1,65%). Închise din 24.12: BTC inversat 1h +0,39% (27.12), EURJPY 15m seara +0,13%, EURUSD 4h RSI2 short +0,22%, US100 RSI2 1h −0,07% (azi). Deschise: GBPUSD Donchian inversat (long, din 14.12), USDJPY MACD 4h și USDJPY z inversat 4h (long, din 23.12), USDJPY kel inversat 1h, US100 MR pb 1h, US500 4h wr (long, de azi).
- Forward în laborator (strategiile de pe demo, din 07.12): 34 de tranzacții închise, 23 pe plus (68%), +6,6% în total; **fără BTC inversat (+8,4% din 3 tranzacții) restul fac −1,9%**. Nicio strategie nu are mai mult de 4 tranzacții: încă nimic de confirmat sau de respins.
- Cercetare: **~8.060 de variante noi** (+129.000 de rulări placebo). Ieșirile alternative pentru IBS zilnic **nu sunt mai bune consecvent** decât cea actuală. **Nimic nou pus pe demo, nimic scos, cod neschimbat.**

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:41 UTC), fără erori în log.

**1. Execuția pe demo față de laborator** (32 de tranzacții închise din 09.12, fără BTC): la intrare, prețul real de pe demo e în medie cu **0,003%** mai prost decât în laborator, la ieșire cu 0,017% (mediana 0,002%). E sub costurile presupuse în backtest (0,01–0,03%), deci laboratorul nu e prea optimist la execuție. La seara pe FX avem doar 2 tranzacții: EURUSD −0,035% (18.12), **EURJPY −0,010%** (27.12) — prea puțin încă pentru regula „scoatem dacă rămâne ~0,03%”.

**2. Grila de ieșiri:** 24 de piețe, zilnic; intrări IBS (prag 10/20/30), ibs2 (20/30), ibs3 (40/50); trend 0/200 zile; long sau long+short; durată max. 5/10 zile; stop 3/5 ATR; **4 ieșiri**: actuală (IBS > 0,7), „închidere peste mijlocul zilei” (IBS > 0,5), „închidere peste maximul zilei anterioare”, „prima zi închisă pe plus”. 10.752 de variante (din care ~8.060 noi), plus 12 rulări placebo (IBS amestecat în timp).

| Ieșire | Trec real | Placebo (12 rulări, min–max) | Mai bună decât cea actuală în ambele perioade |
|---|---|---|---|
| actuală (IBS > 0,7) | 142 | 7–48 | – |
| peste mijlocul zilei (IBS > 0,5) | 125 | 0–50 | 28% din cazuri |
| peste maximul zilei anterioare | 75 | 18–69 | 16% |
| prima zi pe plus | 106 | 12–104 | 14% |

- Ieșirea „peste mijloc” e și ea peste noroc (pe US100 23 de treceri față de max. 4 la placebo, EURUSD 22/4, GBPUSD 20/4, UK100 14/2), dar pe exact aceleași piețe unde merge deja IBS. Pe aceeași intrare e mai bună în ambele perioade doar în ~28% din cazuri — **nivel de întâmplare, ca la filtrele din 25.12.** „Prima zi pe plus” e la nivel de noroc.
- Pe strategiile de pe demo: GBPUSD ibs2 cu „peste mijloc” arată mai bine (PF 2,39 / 3,07 față de 2,08 / 2,83), EURJPY cu „prima zi pe plus” la fel (1,86 / 3,59 față de 1,59 / 2,87), dar US500 IBS e mai slab cu oricare altă ieșire (OOS 1,49–0,92 față de 1,75). Să schimbăm doar unde iese mai bine ar fi alegere după rezultat → **nu schimbăm**. Concluzia e aceeași ca la 11.12 (ieșirile pe 1h/4h).

**Adăugat în laborator:** nimic. Pe demo: nimic. Scos: nimic. Cod neschimbat.

**Risc de noroc:** ~8.060 de variante noi azi (plus ~129.000 de rulări placebo); în total ~182.700 de la 11.12.

**Propun (decide Bogdan):** nimic nou de decis.

## 2026-12-27 · IBS zilnic: ieșire „peste maximul zilei anterioare” (ibsh) și „3 zile la rând” (ibs3)

**Rezumat**
- Cont demo: −1,65% de la start (~983,5 €), cu pozițiile deschise −1,51%. **Nicio tranzacție închisă din 24.12** (sărbători, weekend). Deschise: EURUSD 4h RSI2 (short, din 24.12), GBPUSD Donchian inversat (long, din 14.12), USDJPY MACD 4h și USDJPY z inversat 4h (long, din 23.12), BTC z inversat 1h (long, deschis azi la 08:01 UTC).
- Cercetare: **3.456 de variante noi** (+41.472 de rulări placebo). **„3 zile la rând cu IBS mic/mare” (ibs3) trece clar peste noroc** (27 de treceri reale față de mediana ~1 la placebo), dar câștigul vine mult din 2025 H1. **Ieșirea „închidere peste maximul zilei anterioare” (ibsh) e la nivel de noroc pe ansamblu, cu o excepție clară: UK100.**
- Pus pe demo: 1 (**UK100 1d ibsh**, doar long). Doar în laborator: 2 (US500 și US100 ibs3). Scos: nimic. Pe demo sunt acum 41 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:27 UTC), fără erori noi în log de pe 26.12.

**1. Grila:** 24 de piețe (indici, metale, petrol, BTC, 14 perechi FX) pe zilnic (ziua începe la 22:00 UTC), 144 de variante fiecare:
- ibsh: intrare ca la IBS (prag 10/20/30), ieșire când ziua se închide peste maximul zilei anterioare (la short: sub minim); trend 0/100/200 zile; long sau long+short; durată max. 5/10 zile; stop 3/5 ATR (72 de variante);
- ibs3: 3 zile la rând închise în partea de jos (IBS < 0,3 / 0,4 / 0,5; short invers), ieșire ca la IBS (72 de variante).
Placebo: 12 rulări cu valorile IBS amestecate în timp.

| | Trec real | Placebo (12 rulări) |
|---|---|---|
| ibs3, toate piețele | **27** | 0–12 (mediană ~1) |
| ibs3 pe piețe | GBPUSD 8, US100 7, US500 4, AUDUSD 4, EURUSD 3, US30 1 | max 0–2 pe piață |
| ibsh, toate piețele | 55 | 25–64 (mediană ~35) = noroc |
| ibsh pe UK100 | **15** | max 7, mediană 0 |
| ibsh pe EURJPY / GBPJPY / DAX | 14 / 8 / 3 | max 25 / 19 / 18 = noroc |

**2. Probe pe finaliste** (ora de început a zilei 20 / 21 / 22 / 23 / 00 / 02 UTC; costuri ×3; profit pe semestre):

| Strategie | Primele 70% | Ultimele 30% | Ore la care trece | Costuri ×3 | Decizie |
|---|---|---|---|---|---|
| **UK100_1d_X_ibsh-20-0-0-5-5** (doar long) | 62 tr., 71% pe plus, PF 1,95, +18,5%, cădere 4,7% | 29 tr., 66% pe plus, PF 2,35, +14,5%, cădere 3,1% | 5 din 6 | trece (1,71 / 2,12) | laborator și demo |
| US500_1d_X_ibs3-50-0-1-5-5 (long și short) | 63 tr., 62%, PF 1,88, +20,5% | 30 tr., 67%, PF 1,50, +6,7% | 4 din 6 | trece | doar laborator |
| US100_1d_X_ibs3-50-0-1-5-3 (long și short) | 71 tr., 62%, PF 2,11, +34,0% | 30 tr., 57%, PF 1,70, +13,1%, **cădere 12,1%** | 3 din 6 | trece | doar laborator |
| GBPUSD ibs3-50-0-1-10-5 | PF 1,75 | PF 1,48 | 3 din 6 | trece | nu (seamănă cu GBPUSD ibs2 de pe demo) |
| EURUSD / AUDUSD ibs3-50 | PF 1,43–1,64 | PF 1,30–1,40 | 3 din 6 | trece | nu |

- UK100 ibsh pe semestre (%): +1,8 / +0,9 / +1,4 / +8,9 / +5,6 / **+12,6** / +1,9 — pe plus în toate 7. Vecinii trec (prag 20 și 30; durată 5/10; stop 3/5; cu sau fără trend de 200 de zile). Pica doar la ora de început 20 UTC.
- Puncte slabe: ~2,5 tranzacții pe lună; o mare parte din câștig vine din 2025–2026 H1; **PF ~2 nu trebuie așteptat în viitor**. Are ~83% din zile comune cu UK100 IBS din laborator (aceeași idee, altă ieșire) și ~34% cu US500 IBS de pe demo (deci uneori 2 poziții long pe indici în aceeași zi).
- US500 ibs3 are doar 7 zile comune cu US500 IBS de pe demo — e un semnal diferit; îl urmărim în laborator.

**Cod:** engine.py: familii noi `ibsh` și `ibs3` în x_signal / x_exit; 3 strategii în R, 1 în DEMO_IDS. capital_demo.py neschimbat (UK100 și 1d erau deja permise). Limitele de risc neschimbate. Verificat: compilare + o rulare a laboratorului pe istoricul local (fără erori).

**Risc de noroc:** ~3.460 de variante noi azi (plus ~41.500 de rulări placebo și ~50 de probe); în total ~174.600 de la 11.12.

**Propun (decide Bogdan):** nimic nou de decis.

## 2026-12-26 · IBS zilnic pe crucile FX noi + „2 zile la rând cu IBS mic” (ibs2)

**Rezumat**
- Cont demo: −1,65% de la start (~983 €), neschimbat de ieri. **Nicio tranzacție închisă** (sărbători). Deschise: EURUSD 4h RSI2 (short), GBPUSD Donchian inversat (long, din 14.12), USDJPY MACD 4h (long), USDJPY z inversat 4h (long).
- Cercetare: **3.168 de variante noi** (+38.000 de rulări placebo). IBS zilnic pe 9 cruci FX noi: la nivel de noroc. **„Două zile la rând cu IBS mic/mare” (ibs2): trece clar peste noroc, dar doar pe FX** (GBPUSD, EURUSD, USDCHF, EURJPY).
- Pus pe demo: 1 (**GBPUSD 1d ibs2**, long și short). Doar în laborator: 1 (EURUSD 1d ibs2). Scos: nimic. Pe demo sunt acum 40 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute), fără erori noi; doar două întreruperi scurte la descărcarea prețurilor (25.12 și 26.12, „IncompleteRead”), reluate singure. Observație: semnalul EURJPY IBS din 24.12, 22:01 UTC, nu s-a putut executa (piața închisă de Ajun, reîncercat de 2 ori până la expirare) — normal pentru sărbătoare.

**1. IBS zilnic pe crucile FX care nu erau testate** (EURCHF, AUDNZD, GBPCHF, EURGBP, USDCAD, USDCHF, NZDUSD, AUDJPY, CADJPY; aceeași grilă de 96 ca pe 24.12) = **864 de variante**, plus 12 rulări placebo (IBS amestecat în timp).
- Real 16 treceri; placebo 0–20 (mediană ~8). Pe ansamblu: **noroc**. Doar GBPCHF iese în evidență (14 față de 0 în toate 12 placebo), dar **pică la costuri triple** și la 4 din 6 ore de început a zilei; CADJPY la fel. Nu se adaugă.

**2. „Două zile la rând” (k='ibs2'):** long după 2 zile la rând închise în partea de jos a zilei (IBS < 0,3 sau < 0,2), short după 2 zile închise sus; ieșire după o zi închisă sus (IBS > 0,7), respectiv jos. 24 de piețe × 96 = **2.304 variante**, plus 12 rulări placebo.

| | Trec real | Placebo (12 rulări) |
|---|---|---|
| Toate 24 de piețele | **31** | 0–11 (mediană 4) |
| GBPUSD | 12 | max 8, mediană 0 |
| EURUSD | 10 | max 4 |
| USDCHF | 5 | max 2 |
| EURJPY | 4 | max 2 |
| Indici, aur, argint, petrol, BTC, restul FX | 0 | – |

- Ciudat dar consecvent: pe indici, ibs2 nu trece nicăieri (acolo merge IBS de o zi), iar pe GBPUSD merge ibs2, deși IBS de o zi nu trecea.

**3. Probe pe finaliste** (ora de început a zilei 20 / 21 / 22 / 23 / 00 / 02 UTC; costuri ×3; pe semestre):

| Strategie | Primele 70% | Ultimele 30% | Ore de început la care trece | Costuri ×3 | Decizie |
|---|---|---|---|---|---|
| **GBPUSD_1d_X_ibs2-30-0-1-10-5** (long și short) | 77 tr., 69% pe plus, PF 2,08, +14,0%, cădere 2,4% | 33 tr., 67% pe plus, PF 2,83, +6,3%, cădere 1,8% | 5 din 6 | trece (PF 1,85 / 2,40) | laborator și demo |
| EURUSD_1d_X_ibs2-30-0-1-5-5 (long și short) | 68 tr., 68%, PF 1,75, +9,8% | 32 tr., 69%, PF 2,18, +4,1% | 5 din 6 | trece (1,62 / 1,94) | doar laborator (~50% aceleași zile cu GBPUSD) |
| EURJPY ibs2-30-0-1-5-3 | PF 1,43 | PF 3,26 | 4 din 6 | trece | nu (seamănă cu EURJPY IBS de pe demo; prea dependent de ultimele 30%) |
| USDCHF ibs2-30-0-1-10-3 | PF 1,65 | PF 1,22 | 5 din 6 | pică | nu (USDCHF nu e nici în laborator) |
| GBPCHF IBS (2 variante), CADJPY IBS | PF 1,35–1,63 | PF 1,23–1,88 | 3–5 din 6 | pică | nu |

- GBPUSD pe semestre: +1,8 / +2,9 / −0,5 / **+8,8** (2025 H1, scăderea dolarului) / +1,0 / +4,6 / +1,7 (%). Pe plus în 6 din 7. Vecinii trec (prag 20 și 30; doar long sau long+short; durată 5/10; stop 3/5). Partea de short aduce mai puțin decât cea de long, dar e pe plus.
- Puncte slabe: **ora de început 02 UTC pică la toate FX** (ziua tăiată în mijlocul sesiunii asiatice); ~2–3 tranzacții pe lună; o mare parte din câștig vine din 2025 H1. **PF 2–2,8 nu trebuie așteptat în viitor.** Intrările GBPUSD cad în aceeași zi cu US500 IBS în ~15% din cazuri și cu EURJPY IBS în ~12%.
- Motorul pe calea live (istoricul din data/ + prețuri Capital.com, grupate pe zile de la 22:00 UTC) dă exact tranzacțiile din backtest (110 din 110).

**Cod:** engine.py: familie nouă `ibs2` în x_signal / x_exit; 2 strategii în R, 1 în DEMO_IDS. capital_demo.py neschimbat (GBPUSD era deja permis, 1d era deja suportat). Limitele de risc neschimbate.

**Risc de noroc:** ~3.170 de variante noi azi (plus ~38.000 de rulări placebo și ~70 de probe); în total ~171.100 de la 11.12.

**Propun (decide Bogdan):** nimic nou de decis. Dacă strategiile zilnice confirmă la forward, ibs2 pe USDCHF (piață nouă) merită reluat cu mai multe date.

## 2026-12-25 · IBS pe 1h/2h/4h + filtre ADX/volatilitate pentru IBS zilnic

**Rezumat**
- Cont demo: −1,66% de la start (~983 €; ieri ~−1,6%). Crăciun: indicii și FX-ul sunt practic închise, **nicio tranzacție închisă de ieri**. Deschise: EURUSD 4h RSI2 (short, din 24.12), GBPUSD Donchian inversat (long, din 14.12), USDJPY MACD 4h (long, din 23.12), USDJPY z inversat 4h (long, din 23.12).
- **Bilanț forward la 25.12** (data planificată): în laborator, strategiile de pe demo au 28 de tranzacții închise din 07.12, 18 pe plus (64%), +5,75% în total (sumă de procente, levier 1:1). Dar **+8,2% vin din 2 tranzacții BTC inversat**; fără ele, restul de 26 fac −2,5% (cele mai mari minusuri: US500 4h RSI2 −2,2% dintr-o singură tranzacție, UK100 z-40 −1,5%). Nicio strategie nu are mai mult de 4 tranzacții, deci nu se poate respinge sau confirma nimic. Pe demo nu s-a schimbat nimic.
- Cercetare: **IBS pe lumânări de 1h / 2h / 4h nu merge deloc** (o singură trecere din 9.720, sub nivelul de noroc). **Filtrele ADX / volatilitate nu îmbunătățesc consecvent IBS-ul zilnic.** Nimic nou pus pe demo.

**Sănătate:** bucla rulează (stare la 5 minute, ultimul commit „stare” la 15:16 UTC), fără erori în log.

**1. IBS pe 1h, 2h, 4h** (aceeași regulă ca pe zilnic: cumperi după o lumânare închisă aproape de minim, ieși după una închisă sus). 15 piețe × 3 intervale × 216 variante (prag 10/20/30; trend 0/100/200; long sau long+short; durată max. 6/12/24 lumânări; stop 3/5 ATR; cu/fără ADX ≤ 25) = **9.720 de variante**. Placebo: aceleași variante, dar cu valorile IBS amestecate în timp (3 rulări pe 4h și 2h, 1 pe 1h; 22.680 de rulări).

| Interval | Trec real | Trec placebo |
|---|---|---|
| 4h | 1 din 3.240 (BTC, PF 1,34 / 1,24) | 45 din 9.720 |
| 2h | 0 din 3.240 | 2 din 9.720 |
| 1h | 0 din 3.240 | 0 din 3.240 |

- Concluzie: pe intervale scurte, IBS nu are nicio informație (la fel ca restul strategiilor sub 1h pe indici). Efectul există doar pe zilnic. Nu mai reluăm.

**2. Filtre pentru IBS zilnic** – 15 piețe × 32 de variante de bază × 6 filtre (fără; ADX ≤ 25; ADX ≤ 30; ADX ≥ 20; volatilitate ≥ 0,75 sau ≥ 0,9 din media, ca la 10.12) = **2.880 de variante**. Fiecare variantă filtrată comparată cu aceeași variantă fără filtru:

| Filtru | Trec (din 480) | Mai bun și în primele 70%, și în ultimele 30% |
|---|---|---|
| fără filtru | 71 | – |
| ADX ≤ 25 | 36 | 19% |
| ADX ≤ 30 | 65 | 23% |
| ADX ≥ 20 | 34 | 19% |
| volatilitate ≥ 0,75 | 55 | 26% |
| volatilitate ≥ 0,9 | 32 | 21% |

- Niciun filtru nu e mai bun consecvent; toate taie tranzacții. Pe cele 2 de pe demo, filtrul de volatilitate 0,75 ajută puțin (US500: PF 2,10 / 1,75 → 2,65 / 2,01, dar 72 de tranzacții în loc de 95; EURJPY: PF 1,59 / 2,87 → 1,67 / 3,28), însă pe ansamblu e la nivel de întâmplare. **Strategiile rămân neschimbate.**
- Confirmare: IBS zilnic trece doar pe US500, US100, UK100, EURJPY, GBPJPY, EURUSD, DAX, US30; pe aur, argint, petrol, GBPUSD, USDJPY, AUDUSD și BTC, zero.

**Adăugat în laborator:** nimic. Pe demo: nimic. Scos: nimic. Cod neschimbat.

**Risc de noroc:** ~12.600 de variante noi azi (plus ~22.700 de rulări placebo); în total ~167.900 de la 11.12.

**Propun (decide Bogdan):** nimic nou. Rămâne propunerea de ieri: dacă IBS zilnic confirmă la forward, extindere pe UK100 și GBPJPY.

## 2026-12-24 · Interval nou: ZILNIC (1d) + primul bilanț forward + o privire la sentiment

**Rezumat**
- Cont demo: ~−1,6% de la start (~984 €; ieri −2,93%). Închise de ieri: GBPJPY 2h +0,35%, BTC inversat 1h +4,1% (ținta atinsă pe Capital.com; procentul din registru e aproximat cu prețul de la verificare, ținta reală era la ~+3,7%), USDJPY 15m +0,04% — toate pe plus. Deschise: GBPUSD Donchian inversat (long, din 14.12), USDJPY MACD 4h (long), USDJPY z inversat 4h (long).
- **Cel mai important:** am testat pentru prima dată lumânări de o zi. Familia **IBS** („cumpără după o zi închisă aproape de minim, ieși după o zi închisă sus”) trece clar peste noroc: 116 treceri reale față de 6–68 (mediană ~20) în 12 rulări placebo. Merge pe US500, EURJPY, EURUSD, UK100, GBPJPY. Restul familiilor zilnice (Williams %R, z-score, Keltner, scăderi la rând) nu se deosebesc de noroc.
- Pus pe demo: 2 (US500 1d IBS, EURJPY 1d IBS). Doar în laborator: 4. Scos: nimic. Pe demo sunt acum 39 de strategii.

**Sănătate:** bucla rulează (stare la 5 minute), fără erori noi. Erori găsite și reparate în capital_demo.py: când un ordin de deschidere era refuzat pentru că piața era în pauză (indicii SUA sunt închiși 22:00–22:05 UTC), semnalul se pierdea definitiv. Acum se reîncearcă la rularea următoare, cât semnalul are sub 10 minute. Limitele de risc sunt neschimbate.

**1. Bilanț forward (preliminar, cu o zi înainte de 25.12):** strategiile de pe demo au în laborator 26 de tranzacții închise în ~17 zile, 16 pe plus (62%), +2,2% în total (sumă de procente, levier 1:1). După frecvența din backtest ne-am fi așteptat la ~40 de tranzacții și ~+5%; diferența e în limitele întâmplării (luna decembrie e liniștită). Cele mai multe strategii au 0–3 tranzacții, **niciuna nu se apropie de cele 30 cerute**: nu se poate respinge sau confirma nimic încă. Cele mai bune: BTC inversat (+4,7%), US100 MR pb (+0,9%), EURUSD 4h RSI2 (+0,4%); cele mai slabe: US500 4h RSI2 (−2,2%, o singură tranzacție, stop), UK100 z-40 (−1,5%, 2 tranzacții).

**2. Grila zilnică** (ziua de tranzacționare = 22:00–22:00 UTC, construită din istoricul de 1h, ~795 de zile din nov. 2023): 15 piețe × 960 de variante = **14.400** (Williams %R, z-score, Keltner, IBS, scăderi la rând; cu/fără trend 50/100/200 de zile; long sau long+short; durată max. 5/10 zile; stop 3/5 ATR). Plus 12 rulări placebo pe zile amestecate (172.800 de rulări).

| Familie | Trec real | Trec placebo (12 rulări) |
|---|---|---|
| IBS | **116** | 6–68 (mediană ~20) |
| Williams %R | 108 | 23–205 (adică noroc) |
| scăderi la rând | 28 | 4–51 |
| z-score / Keltner | 2 / 2 | 0–21 |

| IBS pe piață | Trec real (din 96) | Placebo, cea mai mare rulare | Rulări placebo ≥ real |
|---|---|---|---|
| EURUSD | 21 | 4 | 0 din 12 |
| US500 | 20 | 4 | 0 din 12 |
| EURJPY | 17 | 5 | 0 din 12 |
| UK100 | 15 | 21 | 1 din 12 |
| GBPJPY | 13 | 8 | 0 din 12 |
| US100 | 11 | 6 | 0 din 12 |
| US30 | 6 | 13 | 2 din 12 |

**3. Probe pentru IBS:** începutul zilei mutat la 20, 21, 22, 23, 00 și 02 UTC (ca proba cu lumânări decalate); costuri ×2 și ×3; profit pe semestre; motorul pe ferestre cât vede bucla live (aceleași tranzacții ca în backtest: 21 din 21 la US500, 23 din 23 la EURJPY).

| Strategie | Primele 70% | Ultimele 30% | Ore de început la care trece | Decizie |
|---|---|---|---|---|
| **US500_1d_X_ibs-20-0-0-10-3** (doar long: IBS < 0,2) | 63 tr., 76% pe plus, PF 2,10, +26,3%, cădere 8,4% | 32 tr., 69% pe plus, PF 1,75, +8,6%, cădere 5,3% | 5 din 6 (la toate pe plus) | laborator și demo |
| **EURJPY_1d_X_ibs-30-200-1-5-3** (long și short, cu trendul de 200 de zile) | 53 tr., 62% pe plus, PF 1,59, +6,5%, cădere 2,8% | 35 tr., 80% pe plus, PF 2,76, +6,6%, cădere 1,2% | 5 din 6 (la toate pe plus) | laborator și demo |
| US500_1d_X_ibs-30-0-0-10-3 | 89 tr., 76%, PF 2,49 | 39 tr., 72%, PF 1,72 | 4 din 6 | doar laborator (85% aceleași intrări ca cea de pe demo) |
| UK100_1d_X_ibs-30-0-0-10-5 | 93 tr., 68%, PF 1,54 | 39 tr., 74%, PF 1,82 | 6 din 6 | doar laborator (placebo ~8%) |
| US30_1d_X_ibs-20-0-0-10-3 | 68 tr., 75%, PF 1,67 | 31 tr., 71%, PF 2,03 | 4 din 6 | doar laborator (placebo ~17%) |
| EURUSD_1d_X_ibs-20-0-1-10-3 | 102 tr., 66%, PF 1,63 | 47 tr., 60%, PF 1,23 | 3 din 6 | doar laborator |

- Ambele de pe demo trec și la costuri triple (US500: PF 1,90 / 1,55; EURJPY: PF 1,42 / 2,40). Platou: la US500 trec 6 vecini (prag 20/30, durată 5/10, stop 3/5); la EURJPY 8 vecini (prag 20/30, durată 5/10, stop 3/5).
- **Puncte slabe:** US500 a câștigat mai ales în 2025 (H1 +13,5%, cu căderea din aprilie), în 2024 doar +2,7% și în a doua jumătate din 2026 −1,3%. EURJPY e tot un pariu legat de yen (ca USDJPY, GBPJPY, EURJPY 15m). Puține tranzacții: ~2 pe lună fiecare. **PF 2–2,8 nu trebuie așteptat în viitor.** Intrările US500 zilnice cad în aceleași zile cu IBS-ul de pe US100 în ~70% din cazuri și cu cel de pe UK100 în ~40%, deci am pus pe demo un singur indice.
- Pe demo: semnalul apare la 22:00 UTC (închiderea zilei), ordinul pleacă la 22:01–22:06. Vinerea seara piața se închide pentru weekend, deci semnalele de vineri se pierd pe demo (în laborator intră duminică seara).

**4. Sentimentul clienților (preliminar):** 17 zile de date, câte o valoare pe oră pentru 12 piețe. Legătura dintre „mai mulți clienți long decât de obicei” și mișcarea din următoarele 4 / 24 de ore e mică și de semn diferit pe piețe (indici: ușor invers, −0,1…−0,2; aur, argint, BTC: ușor în același sens, +0,2…+0,3). Cu 17 zile, asta înseamnă practic ~17 observații independente: nimic de concluzionat. Reluăm la mijlocul lui ianuarie.

**Cod:** engine.py: intervalul 1d (lumânări de 1h grupate pe zile care încep la 22:00 UTC; zilele cu sub 4 ore de preț sunt ignorate; bucla adaugă în fața celor ~110 zile descărcate live istoricul din data/, ca să aibă media de 200 de zile), 6 strategii în R, 2 în DEMO_IDS. research.py: aceeași grupare. capital_demo.py: 1d în TFSEC + reîncercarea la piață închisă. Gruparea pe 2h / 4h a rămas identică (verificat pe backtest).

**Risc de noroc:** ~14.400 de variante noi azi (plus ~172.800 de rulări placebo și ~5.800 de rulări cu ora de început mutată); în total ~155.300 de la 11.12.

**Propun (decide Bogdan):** dacă IBS zilnic confirmă la forward, să extindem pe UK100 și GBPJPY (acum doar în laborator / netestate pe demo) și să încercăm IBS pe 4h.

## 2026-12-23 · f) Perechi pe crucile FX noi (GBPJPY, AUDJPY, EURCHF, AUD/NZD…)

**Rezumat**
- Cont demo: −2,93% de la start (967 €; ieri −4,0%). Închise de ieri: BTC inversat 1h +4,85% din preț (cea mai bună de până acum), US100 MR pb 1h +0,67% și −0,39%, US500 4h wr +0,20%, USDJPY 15m dimineața +0,08% (pe plus); US100 RSI2 1h −0,92%, US100 wr-28 1h −0,54% și −0,35% (pe minus). Deschise acum: GBPUSD Donchian inversat (long, din 14.12) și USDJPY MACD 4h (long, de azi).
- Forward în laborator pentru cele 36 de strategii de pe demo: 25 de tranzacții închise, 15 pe plus (60%), +1,9% în total. Încă prea puțin pentru o concluzie (bilanțul pe 25.12).
- **Cel mai important:** perechea GBPJPY / USDJPY pe 2h (adică, practic, lira față de dolar, tranzacționată prin GBPJPY) trece toate probele: placebo, z-score simplu de control, lumânări decalate, costuri triple. **Pusă pe demo.**
- Pus pe demo: 1. Doar în laborator: 1. Scos: nimic.

**Sănătate:** bucla rulează (stare la 5 minute), fără erori noi în log.

**1. Grila de perechi (k='rel')** pe 12 combinații cu crucile descărcate pe 21–22.12 (AUDUSD/NZDUSD, EURJPY/GBPJPY, EURJPY/USDJPY, AUDJPY/CADJPY, EURCHF/GBPCHF, AUDUSD/EURUSD, GBPJPY/USDJPY, în ambele sensuri unde are sens), pe 1h, 2h și 4h: 4.320 de variante (n 20–150, prag 1,5–2,5, cu/fără trend, long sau long+short, cu/fără ADX ≤ 25). Au trecut 76 (1,8%, aproape de nivelul de noroc), dar concentrate în două grupuri: **GBPJPY față de USDJPY** (2h: 11 din 120 la n 20–100; 4h: 9) și **AUDJPY față de CADJPY** (1h: 11, 2h: 12, 4h: 4). AUD/NZD, EURCHF/GBPCHF, EURJPY/USDJPY: aproape nimic.

**2. Placebo nou pentru perechi:** aceeași grilă, dar cu prețul de referință mutat în timp (6 decalaje), ca să dispară legătura dintre cele două piețe; ~7.200 de rulări.

| Grup | Trec real | Placebo (cele 6 rulări) |
|---|---|---|
| GBPJPY / USDJPY 2h | 11 | 1, 0, 0, 1, 0, 0 |
| GBPJPY / USDJPY 4h | 9 | 3, 4, 0, 2, 1, 1 |
| AUDJPY / CADJPY 4h | 4 | 0, 0, 1, 1, 0, 0 |
| AUDJPY / CADJPY 2h | 12 | 0, 5, 3, 0, 0, 4 |
| AUDJPY / CADJPY 1h | 11 | 6, 1, 0, 1, 5, 6 |

- Control: z-score simplu pe aceeași piață (fără pereche), aceeași grilă: GBPJPY 2h 1 din 240, GBPJPY 4h 1, GBPUSD 2h 2, GBPUSD 4h 4, AUDJPY 0. Deci perechea aduce informație reală.

**3. Finaliste, pe 4 decalaje de lumânare și la costuri ×1 / ×3** (istoricul de 15m, din 2024):

| Strategie | Trece la decalaje (costuri ×1) | Trece la decalaje (costuri ×3) | Decizie |
|---|---|---|---|
| **GBPJPY_2h_X_rel-USDJPY-50-2.5-0-0-24-5** (doar long) | 4 din 4 | 3 din 4 (a 4-a tot pe plus) | laborator și demo |
| GBPJPY_2h_X_rel-USDJPY-100-2.5-0-1-24-5 (long și short) | 4 din 4 | 2 din 4 (toate pe plus) | doar laborator |
| GBPJPY 2h n=20; GBPJPY 4h n=20 | 1 din 4 | 0–2 din 4 | respinse |
| AUDJPY / CADJPY (1h, 2h, 4h) | 1–3 din 4 | 0–1 din 4 | respinse |

**Strategia pusă pe demo:** long GBPJPY când raportul GBPJPY / USDJPY (practic GBPUSD) e la z-score < −2,5 pe 50 de lumânări de 2h (~4 zile); ieșire când revine la medie, stop 5 ATR, maxim 24 de lumânări.

| | Primele 70% | Ultimele 30% |
|---|---|---|
| costuri normale (0,02%) | 49 tr., 78% pe plus, PF 2,66, +11,9%, cădere 2,6% | 23 tr., 61% pe plus, PF 2,42, +3,0%, cădere 1,2% |
| costuri ×3 | 71% pe plus, PF 2,30 | 57% pe plus, PF 1,83 |

- Pe plus în fiecare din cele 6 semestre din 2024 încoace, dar al doilea semestru din 2026 e slab (+0,4% din 12 tranzacții). Vecinii trec (n 20/50/75/100 la pragul 2,5). Motorul, pe ferestre cât vede bucla live, dă exact tranzacțiile din backtest (23 din 23).
- Puncte slabe: doar ~24 de tranzacții pe an; e tot un pariu pe yen slab (ca USDJPY și EURJPY de pe demo); PF 2,4–2,7 nu trebuie așteptat în viitor. Dacă ținem cont că am încercat 36 de combinații piață/interval, rămâne totuși mult peste placebo (11 față de maxim 1).

**Cod:** engine.py: piața GBPJPY în MK (cost 0,02%), cele 2 strategii în R, una în DEMO_IDS. capital_demo.py: GBPJPY permis, mărimea calculată prin USDJPY (ca la EURJPY). Limitele de risc sunt neschimbate. Pe demo sunt acum 37 de strategii.

**Risc de noroc:** ~5.800 de variante noi azi (plus ~7.200 de rulări placebo); în total ~140.900 de la 11.12.

**Propun (decide Bogdan):** dacă GBPJPY 2h confirmă la forward, aceeași idee (raport între două cruci cu yen) ar merita reluată pe AUDJPY / CADJPY după ce avem mai multe date; acum e la limita norocului.

## 2026-12-22 · b) Seara pe FX: 6 perechi noi + la ce oră vine de fapt câștigul

**Rezumat**
- Cont demo: −4,0% de la start (964 €; ieri −3,38%). Închise de ieri: US100 RSI2 1h +0,50%, US100 MR pb 1h +0,61%, USDJPY 15m dimineața +0,08% (pe plus); UK100 z-40 short −0,64% (stop), USDJPY MACD 4h −0,11%. Deschise acum: 4 long pe US100 (1h) și GBPUSD Donchian inversat (long, din 14.12). Scăderea contului vine mai ales din pozițiile US100 încă deschise.
- **Cel mai important:** revenirea la medie de seară se repetă pe încă 4 perechi noi (GBPJPY, EURCHF, GBPCHF, AUDNZD), deci efectul e real în date. **Dar aproape tot câștigul vine din intrările de la 21:00–23:00 UTC**, adică exact ora la care se închide New York-ul și spread-ul real la Capital.com se lărgește. Istoricul are doar prețul de mijloc. Singura tranzacție de seară de pe demo (EURUSD, 18.12, 21:01 UTC) a intrat cu ~0,035% mai prost decât prețul din laborator, cât tot avantajul mediu.
- Pus pe demo: nimic. Adăugat în laborator: nimic. Scos: nimic.

**Sănătate:** bucla rulează (stare la 5 minute), fără erori noi din 19.12. Am pornit o dată workflow-ul „Istoric preturi” pentru GBPJPY, AUDJPY, CADJPY, EURCHF, GBPCHF, AUDNZD (a mers, ~20 de minute; 15m de la 01.01.2024, 1h de la 23.11.2023, ca la celelalte).

**1. Grila de seară pe cele 6 perechi noi** (kel / z, 5 ferestre între 18 și 23 UTC, long sau long+short, plus fereastra de dimineață 7–13 UTC ca martor): 2.016 variante. Costuri estimate: 0,02% (GBPJPY, AUDJPY, EURCHF), 0,025% (CADJPY), 0,03% (GBPCHF, AUDNZD).

| Pereche | Trec seara (din 280) | Trec dimineața (din 56) | Trec la costuri ×2 | Trec la costuri ×3 | Placebo (medie, 8 rulări) |
|---|---|---|---|---|---|
| EURCHF | 95 | 0 | 23 | 1 | 0,1 (față de 45 real, doar long) |
| AUDNZD | 89 | 0 | 4 | 0 | 0,3 (față de 37) |
| GBPJPY | 61 | 0 | 12 | 0 | 0,4 (față de 24) |
| GBPCHF | 56 | 0 | 12 | 0 | 0 (față de 18) |
| AUDJPY / CADJPY | 0 / 0 | 0 / 0 | – | – | – |

- Efectul nu e noroc (placebo aproape 0, dimineața 0 din 168). Dar câștigul pe tranzacție e prea mic: **nicio pereche nouă nu trece la costuri triple** (pragul folosit și pe 21.12, când EURGBP a fost lăsată afară). Deci nu le pun nici pe demo.

**2. Pe ore (15 perechi FX, 2 reguli: Keltner 35 / 2,4 și z-score 25 / 2,25, doar long, câte o oră pe rând; ~360 de rulări):**

| Ora de intrare (UTC) | Tranzacții | Pe plus | Câștig mediu înainte de costuri | După costuri |
|---|---|---|---|---|
| 0–2, 7, 10 (martor) | 14.300 | 57–64% | −0,005 … +0,007% | pierde |
| 16–18 | 5.400 | 59–60% | +0,003 … +0,016% | pierde |
| 19–20 | 2.480 | 62–66% | +0,002 … +0,008% | pierde |
| **21** | 1.684 | 69% | **+0,038%** | +0,019% |
| **22** | 1.582 | 68% | **+0,033%** | +0,015% |
| 23 | 1.979 | 64% | +0,020% | +0,003% |

- Concluzie onestă: „efectul de seară” = efectul de la închiderea New York-ului (21–23 UTC iarna). La ora aceea spread-ul real la Capital.com e de obicei de câteva ori mai mare decât ziua, iar prețul de mijloc poate avea „zvâcniri” care apoi revin. O parte din câștig poate fi doar asta. USDCHF și USDJPY pierd la toate orele de seară.
- Pe demo avem o singură tranzacție de seară (EURUSD, +0,15%, a ieșit pe plus); la intrare prețul a fost cu ~0,035% mai prost decât în laborator, la ieșire puțin mai bun. Pe dimineață (USDJPY) intrările de pe demo au fost chiar mai bune decât în laborator. Prea puțin pentru o concluzie, dar e semnalul de urmărit.

**Risc de noroc:** ~2.570 de variante noi azi (plus 4.480 de rulări placebo); în total ~135.100 de la 11.12.

**Propun (decide Bogdan):** cele două strategii de seară de pe demo (EURUSD 15m, EURJPY 15m) rămân, dar le judecăm la forward după prețul real de pe demo, nu după laborator. Dacă după ~15–20 de tranzacții de seară diferența de intrare rămâne în jur de 0,03%, le scoatem. Fără perechi noi de seară până atunci.

## 2026-12-21 (2) · b) Piețe noi: 6 perechi FX + proba „mai multe decalaje deodată”

**Rezumat**
- Cont demo: −3,38% de la start (966 €). Tranzacții închise de ieri: EURUSD 15m seara +0,15% și USDJPY 15m dimineața +0,10% (ambele pe plus). Deschise: GBPUSD_4h_X_don inversat (long), UK100_1h_X_z-40 (short), US100_1h_RSI2 și US100_1h_MR_pb (long, deschise azi la 15:01 UTC).
- **Cel mai important:** am descărcat 3 ani de istoric pentru 6 perechi FX noi (AUDUSD, NZDUSD, USDCAD, USDCHF, EURGBP, EURJPY) și am verificat dacă ce merge pe EURUSD / GBPUSD / USDJPY merge și acolo. **Regulile de pe demo, luate exact cum sunt, NU se transferă** (4 din 108 trec, cât e norocul). **În schimb, revenirea la medie de seară (19–23 UTC) pe 15m se repetă pe alte perechi** — e prima confirmare pe piețe pe care nu le-am folosit la alegere.
- Pus pe demo: 1 (EURJPY 15m seara). Doar în laborator: 1 (AUDUSD 1h). Scos: nimic.

**Sănătate:** bucla rulează, fără erori din 20.12. Am pornit o dată workflow-ul „Istoric preturi” doar pentru cele 6 perechi noi (a mers, ~17 minute). hist.py nu mai șterge din data/README.txt piețele care nu se descarcă în acea rulare.

**1. Regulile FX de pe demo, neschimbate, pe cele 6 perechi noi:** 108 variante, trec 4 (AUDUSD 1h kel-20, AUDUSD 2h wr-20, NZDUSD 4h Donchian inversat, EURGBP 15m seara). Cât te-ai aștepta din întâmplare. Confirmă ce scria pe 17.12: rețetele 1h/4h sunt legate de piața pe care au fost găsite.

**2. Grilă largă pe perechile noi:** 1h/4h (wr / z / kel, cu/fără trend, ADX): 2.016 variante, trec 27 (1,3%, nivel de noroc), cu excepția AUDUSD 1h (13 din 168). Pe 15m, cu 4 ferestre de oră: 576 de variante; din cele 24 care trec, **20 sunt în fereastra de seară**.

**3. Grilă fină „seara” pe 15m, toate cele 9 perechi FX:** 2.970 de variante (kel / z, 5 ferestre între 18 și 23 UTC), plus costuri ×2 și ×3 pentru cele care trec.

| Pereche | Trec | Trec la costuri ×2 | Trec la costuri ×3 |
|---|---|---|---|
| EURUSD (deja pe demo) | 99 din 330 | 56 | 27 |
| EURGBP | 97 | 28 | 0 |
| EURJPY | 52 | 28 | 7 |
| AUDUSD | 50 | 9 | 3 |
| GBPUSD | 40 | 7 | 1 |
| NZDUSD / USDCAD / USDCHF / USDJPY | 8 / 5 / 0 / 0 | 3 / 0 / 0 / 0 | 0 |

- Efectul e pe perechile cu euro și pe AUDUSD, nu pe cele cu dolarul pe primul loc.
- **Atenție:** ferestrele care includ ora 22–23 UTC trec mult mai des (19–23: 98 de treceri) decât cele care se opresc la 21 (19–21: 34). Exact atunci spread-ul real se lărgește, iar istoricul are doar prețul mediu. Pe EURGBP câștigul pe tranzacție e atât de mic încât dispare la costuri triple, deci nu l-am pus.

**Pus în laborator ȘI pe demo (1):**

| Strategie | Primele 70% | Ultimele 30% |
|---|---|---|
| EURJPY_15m_X_z-25-2.25-0-0-48-5-19-23 (long la z-score < −2,25, intrări 19–23 UTC) | 64 tr., 73% pe plus, PF 2,00, +3,9%, cădere 0,95% | 46 tr., 85% pe plus, PF 1,97, +1,8%, cădere 0,96% |

- Pe plus în fiecare din cele 6 semestre din 2024 încoace; trece la costuri triple (PF 1,44 / 1,19); vecinii trec (n 25–40, prag 2–2,75, Keltner 25–35, ferestre 18–22 / 19–22 / 19–23 / 20–23).
- Placebo (10 rulări pe prețuri amestecate, aceeași grilă de 330): în medie 2,3 treceri, maxim 10, față de 52 pe datele reale. Probă cu lumânări decalate nu se poate face pe 15m.
- Puncte slabe: o treime din tranzacții (36 din 110) au loc când EURUSD seara e deja deschisă, deci e în parte același pariu. Câștigul mediu e mic (+0,05% din preț pe tranzacție), deci spread-ul real de seară decide. **PF 2 nu trebuie așteptat în viitor.**
- Verificat: motorul, pe ferestre cât vede bucla live, dă exact tranzacțiile din backtest (49 din 49).

**Doar în laborator (1):** AUDUSD_1h_X_z-20-2.5-150-1-24-5 (z-score 20, cu trendul, long și short). Grila fină (512 variante) are platou clar (88 trec, 21 și la costuri triple), dar: placebo ~10% (2 din 20 de rulări au cel puțin tot atâtea treceri) și la lumânările decalate cu 45 de minute pierde în ultimele 30%. Nu e suficient pentru demo.

**Cod:** engine.py: piețele EURJPY și AUDUSD în MK. capital_demo.py: EURJPY permis; mărimea se calculează prin USDJPY (verificat: risc 0,5% și expunerea în USD corecte). Limitele de risc sunt neschimbate.

**4. Proba „aceeași strategie pe 4 decalaje deodată, câte un sfert de risc”** (28 de strategii de pe demo, 1h / 2h / 4h, pe istoricul de 15m din 2024): profitul e media celor 4 decalaje (deci ~40% sub backtestul normal, ca ieri), iar căderea scade puțin față de media decalajelor (de ex. US100 RSI2 1h 7,2% → 4,7%; US500 RSI2 4h 5,8% → 3,8%). Nu crește profitul, doar netezește. Pe demo pozițiile ar deveni de 4 ori mai mici (unele sub mărimea minimă la Capital.com), iar codul s-ar complica mult. **Nu merită acum.** Confirmă lista strategiilor care depind de minutul de start: US100_1h_RSI2, US500_4h_RSI2, GBPUSD_4h_X_kel, USDJPY_4h_X_z inversat, UK100_1h_X_z-20 (9–15 UTC).

**Risc de noroc:** ~7.500 de variante noi azi (plus ~13.500 de rulări placebo); în total ~132.500 de la 11.12.

**Propun (decide Bogdan):** dacă EURJPY seara și EURUSD seara confirmă la forward și cu spread-ul real, să descărcăm și GBPJPY, AUDJPY, CADJPY, EURCHF pentru aceeași regulă.

## 2026-12-21 · Modificări pe demo, aprobate de Bogdan

- **Scoase de pe demo:** US500_1h_MR_cum-10-100-24-0-5 și US500_4h_MR_r3-20-100-24-0-5. Rămân în laborator.
- **Înlocuite pe demo:** cele 3 strategii inversate fără stop (USDJPY_1h_X_kel, USDJPY_4h_X_z, BTCC_1h_X_z) au fost înlocuite cu variantele lor cu stop de protecție la 4 ATR (ID-urile se termină în `-1-4`). Cele vechi rămân în laborator.
- Niciuna nu avea poziție deschisă pe demo, deci nu s-a închis nimic. Pe demo sunt acum 35 de strategii. Limitele de risc sunt neschimbate.

## 2026-12-20 · e) Proba lumânărilor decalate pe demo + placebo pentru FX 15m și BTC + stop la strategiile inversate

**Rezumat**
- Cont demo: −3,54% de la start (era −3,10% ieri). O singură tranzacție nouă: BTC inversat, long, −0,91% din preț.
- Deschise: GBPUSD_4h_X_don inversat (long), UK100_1h_X_z-40 (short), EURUSD_15m_X_kel seara (long).
- Forward: 17 tranzacții închise în laborator la strategiile de pe demo, 7 pe plus, −4,0% în total. Aproape tot minusul vine din două tranzacții: US500 (−2,2%) și BTC (−2,0%). Prea puțin pentru o concluzie.
- **Cel mai important:** când lumânările încep cu 15–45 de minute (la 1h) sau 1–3 ore (la 4h) mai târziu, strategiile de pe demo rămân pe plus în ansamblu, dar pierd ~40% din profitul din backtest. Doar 8 din 32 trec toate pragurile la toate decalajele.
- Pus pe demo: 1 (US100 4h). Doar în laborator: 5. Scos: nimic.

**Sănătate:** bucla rulează. **Problemă găsită și reparată (engine.py):** când pica login-ul la Capital.com (19.12, 23:50 UTC), laboratorul trecea singur pe prețurile Yahoo, care sunt altele decât cele Capital.com; puteau apărea stopuri și tranzacții false. N-am găsit urme în rezultate (era weekend, piețele închise). Acum, la login picat, piețele cu preț Capital.com așteaptă rularea următoare și recuperează lumânările ratate. Limitele de risc sunt neschimbate.

**1. Lumânări decalate, 32 de strategii de pe demo (1h / 2h / 4h).** Cele de 15m nu se pot verifica, nu avem date mai fine.

| Trec toate pragurile la… | Strategii |
|---|---|
| toate cele 3 decalaje (8) | EURUSD_1h_X_kel-20, EURUSD_1h_X_z-40, USDJPY_2h_X_wr-20, USDJPY_4h_X_macd, US100_1h_X_wr-28-5, UK100_1h_X_z-40, DAX_4h_X_wr-28, DAX_4h_X_rel-UK100 |
| 1 sau 2 decalaje (11) | EURUSD_1h_X_kel-10, EURUSD_4h_RSI2, EURUSD_1h_MR_cum, US100_1h_MR_pb, US100_1h_X_wr-28-10, GBPUSD_1h_X_rel, GBPUSD_4h_X_don inversat, UK100_1h_X_wr-28, UK100_1h_X_z-20 (9–15 UTC), US500_4h_RSI2, US30_4h_X_wr |
| niciunul (13) | EURUSD_1h_MR_r3, USDJPY_1h_X_kel inversat, USDJPY_4h_X_wr, USDJPY_4h_X_z inversat, US100_1h_RSI2, US100_1h_X_z-40, GBPUSD_4h_X_wr, GBPUSD_4h_X_kel, UK100_4h_X_wr, US500_1h_MR_cum, US500_4h_MR_r3, US500_4h_X_wr, BTCC_1h_X_z inversat |

- Profit total (fără BTC, levier 1:1, ~3 ani): +339% pe lumânările normale, +206% în medie pe cele decalate. Pe 1h scade de la +184 la +104, pe 4h de la +147 la +97. Diferența e probabil noroc prins la alegere, deci **de la backtest trebuie scăzut cel puțin 40%.**
- Pe cel puțin un decalaj ajung la zero sau pe minus: US100_1h_RSI2, US500_4h_RSI2, cele două US500 MR, GBPUSD_4h_X_kel, BTC inversat (+67 → +9 / −22 / +33).
- Unele pică doar pentru că rămân cu prea puține tranzacții; proba arată rezistența, nu e o respingere.
- Intrarea cu 15 minute întârziere costă puțin: +325% față de +339%. Pe demo, la intrare și ieșire diferența față de laborator e de obicei sub 0,1% din preț. Excepție azi: BTC a căzut cu 1% în primul minut (în favoarea noastră: −0,91% pe demo, −2,01% în laborator).

**2. Grila mare, judecată și pe decalaje:** 51.840 de variante (wr / z / kel / rsi, 12 piețe, 1h / 2h / 4h), fiecare pe 4 decalaje. Criteriul „robust” a fost fixat înainte: trece pragurile și rămâne pe plus la toate decalajele, în ambele perioade. Comparat cu 200 de rulări pe prețuri amestecate (două feluri de amestecare).

| Interval | Robuste pe date reale | Robuste pe placebo (medie) | Șansa să fie doar noroc |
|---|---|---|---|
| 1h | 66 | 32–39 | 8–15% |
| 2h | 22 | 60–85 | 89–97% |
| 4h | 47 | 69–111 | 71–93% |

- Cu pragurile obișnuite, pe 1h șansa de noroc e 3–4%. Semnalul vine de la **EURUSD 1h (3–4%) și US100 1h (4–6%)**; UK100 1h 12–15%. Restul nu se deosebesc de noroc. Confirmă concluzia de ieri.
- Aur și argint: 0 variante robuste pe orice interval. Petrol: 3, tot la nivelul norocului.

**3. Placebo pentru FX 15m și strategii inversate** (1.296 + 2.520 de variante, 120 de rulări placebo):

| Grup | Trec real | Trec placebo (medie) | Șansa de noroc |
|---|---|---|---|
| EURUSD 15m | 34 | ~3 | 2% |
| din care seara, 19–23 UTC | 16 | 0,6 | 2% |
| GBPUSD 15m (seara și dimineața) | 16 | ~2 | 2–3% |
| USDJPY 15m | 7 | ~6 | 39% |
| BTC 1h inversat | 5 | ~1 | 8% |
| USDJPY inversat, 1h / 4h | 3 / 13 | 3–9 / 2–4 | 39–51% / 5–13% |

- **EURUSD 15m e cel mai convingător grup de până acum.** Rezerva: istoricul nu are spread-ul real de seară. GBPUSD 15m rămâne în afară, fiindcă pe 18.12 a picat la costuri triple.
- Cele două strategii USDJPY 15m de pe demo nu se deosebesc de noroc.

**4. Strategiile inversate nu au stop de protecție.** Demo-ul le dimensionează ca și cum stopul ar fi la 1%, deci riscul real poate depăși 0,5%: cea mai mare pierdere BTC din istoric (−8,1% din preț) ar fi costat ~4% din cont. Am testat 36 de variante cu stop:
- USDJPY 1h, USDJPY 4h și BTC cu stop la 4 ATR: aproape același profit, iar cea mai mare pierdere la BTC scade la −5,4%. Toate trei trec pragurile. Le-am pus în laborator, lângă cele vechi.
- GBPUSD Donchian: cu orice stop testat nu mai câștigă (PF ~1). Semn că avantajul ei e fragil.

**5. Idee nouă: „cumpără scăderea adâncă” pe indici, 4h** (prețul la peste 2,5 ATR sub media de 50, fără filtru de trend, doar long). A ieșit din testul pe grupuri: aceeași regulă pe mai multe piețe deodată. Grilă fină: 5.600 de variante pe 5 indici. Fără filtru ADX trec 282 din 560 la US500, 149 la US30, 61 la US100, 52 la UK100, 28 la DAX.

| Strategie | Primele 70% | Ultimele 30% | Unde |
|---|---|---|---|
| **US100_4h_X_kel-50-2.5-0-0-12-5** | 56 tr., 66% pe plus, PF 1,84, +29,8%, cădere 12,4% | 30 tr., 70% pe plus, PF 2,41, +24,3%, cădere 4,6% | laborator și demo |
| US500_4h_X_kel-50-2.5-0-0-12-3 | PF 1,42, pică: nu bate hold-ul | PF 2,01 | doar laborator |
| US30_4h_X_kel-50-2.5-0-0-12-3 | PF 1,42, pică: nu bate hold-ul | PF 1,47 | doar laborator |

- US100: pe plus în fiecare semestru din 2024 încoace și la costuri triple; rămâne pe plus la toate decalajele, dar pragul de cădere sau cel de hold pică la 2 din 3. Nicio intrare nu se suprapune cu strategiile US100 de pe demo. Bate clar intrările la întâmplare. Fereastra live dă aceleași tranzacții (59 din 59).
- **Puncte slabe:** testul placebo comun dă 12–31% șansă de noroc, deci nu e dovedită. Câștigă în cădere, deci în aprilie 2025 toți indicii au pierdut în aceeași săptămână. De aceea am pus pe demo un singur indice (68 din 86 de intrări US500 vin când US100 e deja deschisă). **PF 2,4 nu trebuie așteptat în viitor.**

**Risc de noroc:** ~61.300 de variante rulate azi, din care cel puțin ~33.000 noi (în total ~125.000 de la 11.12). Ultimele 30% au fost folosite de multe ori la alegere; doar forward-ul mai e un test curat.

**Scos de pe demo:** nimic; nicio strategie nu are 30 de tranzacții la forward.

**Propun (decide Bogdan):** (1) scoaterea de pe demo a celor două US500 MR: sunt respinse la backtest și pică și la decalaje; (2) înlocuirea pe demo a celor trei strategii inversate (USDJPY 1h, USDJPY 4h, BTC) cu variantele cu stop; (3) la bani reali, primele candidate să fie cele 8 care trec la toate decalajele, dacă le confirmă forward-ul.

## 2026-12-19 · b) Intervale noi (2h și 30m) + testul „placebo” (cât din rezultate e noroc)

**Rezumat**
- Cont demo: −3,10% de la start (969 €). De ieri după-amiază s-au închis două poziții USDJPY 4h, aproape pe zero (+0,04% și −0,06% din preț).
- Deschise: GBPUSD_4h_X_don inversat (long), UK100_1h_X_z-40 (short), EURUSD_15m_X_kel seara (long).
- Strategiile de pe demo au la forward 16 tranzacții în laborator, 7 pe plus, −2,0% în total. E prea puțin pentru o concluzie; aproape tot minusul vine dintr-un singur stop pe US500.
- Testat: ~24.600 de variante noi. Pus pe demo: 1 (USDJPY 2h). Scos: nimic.
- **Cel mai important:** pe prețuri amestecate la întâmplare, unde nu există nimic de câștigat, trec pragurile noastre cam la fel de multe strategii ca pe prețurile reale. Doar pe 1h pare să fie ceva în plus. „A trecut backtestul” înseamnă deci mult mai puțin decât credeam; hotărăște forward-ul pe demo.

**Sănătate:** bucla rulează. După modificările de azi, rularea de la 15:51 UTC a fost fără erori și strategia nouă e activă pe demo. O singură eroare nouă, la 10:01 UTC: prețurile US30 4h și UK100 4h n-au venit, s-a refăcut la rularea următoare.

**1. Testul placebo.** Am amestecat lumânările fiecărei piețe în interiorul unor ferestre de 120 de lumânări: rămân trendul mare și volatilitatea, dispare orice tipar. Apoi am rulat aceeași grilă (1.280 de variante × 8 piețe pe fiecare interval, pragurile din gates.json), de 40 de ori.

| Interval | Trec pe date reale | Trec pe placebo (medie) | Șansa să fie doar noroc |
|---|---|---|---|
| 30m | 62 | 52 | 32% |
| 1h | 182 | 86 | 10% |
| 2h | 68 | 124 | 83% |
| 4h | 87 | 118 | 71% |

- Cu amestecare totală (20 de rulări) ies aceleași concluzii; la 1h șansa de noroc scade la 5%.
- Pe 1h, diferența vine de la US100, UK100 și EURUSD. Pe 4h, grila nu arată nimic peste noroc.
- **Strategiile de pe demo, luate una câte una:** aproape toate bat placebo-ul, dar asta era de așteptat, pentru că au fost alese tocmai fiindcă arătau bine. Comparate cu cea mai bună din 1.280 de variante placebo, rămân peste noroc (șansă de cel mult ~10%) doar patru: US100_1h_X_wr-28-5, UK100_1h_X_z-20 (9–15 UTC), EURUSD_1h_X_kel-20 și EURUSD_1h_X_z-40. Urmează US100_1h_RSI2 (12%). Strategiile pe 4h sunt la 34–100%. Pentru cele de 15m și BTC nu am făcut comparația asta.
- Limite: grila are doar wr / z / kel, iar comparația e aproximativă pentru celelalte familii. Nu dovedește că strategiile pe 4h sunt proaste, ci că istoricul nu le poate deosebi de noroc.

**2. Grila pe 2h și 30m:** 20.480 de variante noi, plus 4.104 în jurul celor mai bune grupuri. Alte 20.480 pe 1h și 4h au fost rulate doar ca etalon (în mare parte testate deja). Probă nouă: aceleași reguli pe lumânări decalate (cu 1 oră la 2h, cu 15 minute la 30m). Un efect real nu ar trebui să depindă de ora la care începe lumânarea.

| Finalistă | Primele 70% | Ultimele 30% | Lumânări decalate | Decizie |
|---|---|---|---|---|
| EURUSD_2h_X_kel-10-1.5-300 | PF 2,28 | PF 4,49 | PF 1,26 în primele 70%: pică | respinsă |
| EURUSD_30m_X_kel-10-2-300 (ADX 30) | PF 1,89 | PF 2,23 | PF 1,06 / 0,95: pierde | respinsă |
| **USDJPY_2h_X_wr-20-7-300-0-24-5-25** | 41 tr., 78% pe plus, PF 4,05, +7,4%, cădere 0,9% | 18 tr., 89% pe plus, PF 7,75, +2,8%, cădere 0,4% | PF 2,40 / 2,81: trece | laborator și demo |

- **USDJPY 2h** (cumpără scăderea într-un trend de creștere, doar long, ADX ≤ 25): trece la costuri triple; trec vecinii cu n 14–24, media 200–400 și stopul 3–7 ATR. Am ales varianta din mijlocul platoului, nu pe cea mai bună.
- Puncte slabe: doar 59 de tranzacții în 3 ani; în 2025 aproape zero (+0,3% din 18 tranzacții); regula nu trece pe niciuna dintre celelalte 7 piețe. Dacă ținem cont de toate piețele și intervalele încercate, șansa să fie noroc e de ~12–14%. **Un PF de 4–8 nu trebuie așteptat în viitor.**
- O treime din intrări (20 din 59) vin când USDJPY_4h_X_wr e deja deschisă; 20 și 16 vin când e deschisă una dintre cele două strategii inversate.
- Verificat: motorul real, pe 7 ferestre cât vede bucla live, dă aceleași tranzacții ca backtestul (25 din 25).

**Cod:** engine.py, research.py și capital_demo.py știu acum lumânări de 2h (construite din 1h). Limitele de risc sunt neschimbate.

**Risc de noroc:** ~24.600 de variante noi azi (în total ~92.000 de la 11.12).

**Scos de pe demo:** nimic. Cele 2 US500 MR respinse la backtest rămân, în așteptarea deciziei lui Bogdan.

**Propun:** (1) de acum, orice strategie nouă să treacă și testul placebo, și proba lumânărilor decalate înainte de demo; (2) la bilanțul din ~25.12, strategiile pe 1h și cele pe 4h să fie judecate separat; (3) trecerea pe bani reali să se bazeze doar pe forward, nu pe backtest.

## 2026-12-18 (3) · e) Filtrul de oră pe 1h, FX și indici

**Rezumat**
- Cont demo: −3,27% de la start (−1% de la 11.12, când au pornit strategiile X). O singură tranzacție nouă închisă de azi-dimineață: US500_4h_RSI2 short, stop, −2,30% din preț. E prima pierdere mare a unei strategii de revenire la medie, dar e în limita de risc.
- Deschise: GBPUSD_4h_X_don inversat (long), USDJPY_4h_X_z inversat (short), USDJPY_4h_X_wr (long). Cele două pe USDJPY sunt în sens opus și se compensează în parte.
- Prea devreme pentru concluzii la forward: strategiile validate au 0–2 tranzacții fiecare. BTC inversat și EURUSD (3 din 3) sunt pe plus; strategiile de pe USDJPY (1 din 7 în laborator) și UK100 (0 din 1) sunt pe minus.
- Testat: ~13.700 de variante. Pus pe demo: 1 (UK100 1h). Pus doar în laborator: 1 (US100 1h). Scos: nimic.
- Propun: să nu schimbăm nimic pe demo până la bilanțul din ~25.12.

**Sănătate:** bucla rulează. Două avertismente la 14:01 și 14:06 UTC: Capital.com a refuzat mutarea stopului la USDJPY_4h_X_macd pentru că era prea aproape de preț. Poziția s-a închis pe plus la 14:11, deci nu am schimbat codul. Dacă se repetă des, stopul trebuie pus la cea mai apropiată valoare permisă.

**Ce s-a testat (13.665 de variante, aceleași praguri, 70% / 30%):**
1. Runda largă: 5.376 de variante (wr / z / kel, 8 piețe, 1h, fără filtru și cu 6 ferestre de oră). Au trecut 93 (1,7%). Cu filtru trec mai puține (71 din 4.608, 1,5%) decât fără (22 din 768, 2,9%), deci **filtrul de oră nu ajută în general**.
2. Strategiile X pe 1h de pe demo, cu 11 ferestre de oră: 120 de variante. Niciuna nu merită schimbată: PF-ul crește uneori, dar profitul total scade.
3. Grilă fină, ferestre între 7 și 19 UTC: 8.064 de variante pe US100, US500, UK100, EURUSD, US30, DAX.
4. Verificarea celor 2 finaliste: 105 variante (costuri, vecini, ferestre mutate oră cu oră).

| Strategie | Primele 70% | Ultimele 30% | Unde |
|---|---|---|---|
| UK100_1h_X_z-20-2-200-1-24-5-25-9-15 (z-score ±2, cu trendul, ADX ≤ 25, semnale 9–15 UTC, long și short) | 68 tr., 76% pe plus, PF 1,88, +7,1%, cădere 2,8% | 29 tr., 83% pe plus, PF 3,43, +5,2%, cădere 1,4% | laborator și demo |
| US100_1h_X_wr-28-10-200-1-24-5-9-15 (Williams %R, cu trendul, semnale 9–15 UTC, long și short) | 76 tr., 74% pe plus, PF 2,96, +29,5%, cădere 2,9% | 38 tr., 66% pe plus, PF 1,49, +6,3%, cădere 3,4% | doar laborator |

- **UK100:** aproape toți vecinii de parametri trec, iar strategia trece și fără filtrul de oră. Trece la costuri duble, pică la triple. Puncte slabe: fereastra de oră e sensibilă (6 din 15 ferestre trec), semestrul 2 din 2025 a fost ușor pe minus, iar 62 din 97 de tranzacții au loc când altă strategie UK100 e deschisă. PF 3,43 vine din doar 29 de tranzacții; nu trebuie așteptat în viitor.
- **US100, de ce nu pe demo, deși trece toate pragurile (decizia mea):** aceeași regulă pe US500, o piață aproape identică, arată excelent în primele 70% (PF ~2) și pierde în ultimele 30% (PF ~0,6; 0 din 15 ferestre trec). Pe US30 pierde și ea. În plus, 84 din 114 tranzacții se suprapun cu strategiile US100 de pe demo, iar partea short e aproape zero în ultimele 30% (PF 1,12). O urmărim în laborator.
- **EURUSD, semnal clar de potrivire pe trecut:** cu filtru de oră, sute de variante trec primele 70%, dar în ultimele 30% au PF median ~0,9 (pierd). Nepus nimic.
- US500, US30, DAX: câteva treceri izolate. GBPUSD: 10 treceri cu filtru, doar în runda largă, fără grilă fină. USDJPY: 0.
- Verificat: pe ferestre de 1.000 de lumânări (cât vede bucla live), motorul dă aceleași tranzacții ca backtestul (16 din 16 la US100, 8 din 8 la UK100).

**Risc de noroc:** ~13.700 de variante azi în runda asta (în total ~67.000 de la 11.12). Ultimele 30% au fost deja folosite de multe ori la alegere, deci doar forward-ul mai e un test curat.

**Scos de pe demo:** nimic. Cele 2 US500 MR respinse la backtest rămân pe demo, în așteptarea deciziei lui Bogdan.

## 2026-12-18 (2) · Notificări și rulare fără Mac

- La cererea lui Bogdan: notificări pe telefon (comentariu pe issue #1 cu @mențiune) DOAR pentru tranzacțiile demo închise pe plus. Raportul zilnic, deschiderile/închiderile, avertismentele și anunțurile de candidați merg doar în state/log.txt.
- Închiderile făcute de Capital.com (stop/țintă) primesc acum un preț de ieșire aproximativ (mijlocul bid/ask la următoarea rulare), ca să poată fi recunoscute câștigurile.
- Sesiunea zilnică de cercetare trece pe o sarcină care rulează doar în cloud și salvează direct cu git (fără Mac, fără browser).

## 2026-12-18 · a) FX pe 15m + e) ora din zi, plus o reparație la stopul pe USDJPY

**Sănătate:** bucla rulează, fără erori noi de date (un singur timeout pe 17.12, refăcut singur).

**Greșeală găsită și reparată (capital_demo.py):** la USDJPY stopul trimis la Capital.com era rotunjit la o zecimală, iar stopul mobil se muta doar dacă avea de câștigat peste 0,5 yeni. La USDJPY_4h_X_macd stopul de pe demo rămăsese la 162,0, deși laboratorul îl avea la 161,57. Acum stopul are 3 zecimale (USDJPY, petrol) și se mută la fiecare 0,005. În plus: dacă prețul a trecut deja de stopul din laborator, poziția se închide imediat. Prima rulare după reparație a închis acel short la 161,678 (+0,30%). Limitele de risc au rămas neschimbate.

**Demo:** cont −3,14% de la start. Închise din 17.12: USDJPY_4h_X_z inversat −0,09%, USDJPY_15m_X_z stop (−0,17% în laborator), UK100_1h_X_z short stop (−0,77% în laborator), USDJPY_1h_X_kel inversat −0,17%, USDJPY_4h_X_macd short +0,30%. Deschise: GBPUSD_4h_X_don inversat (long), USDJPY_4h_X_z inversat (short), USDJPY_4h_X_wr (long), US500_4h_RSI2 (short). Toate au sub 30 de tranzacții la forward.

**Ce s-a testat (3.888 de variante noi, aceleași praguri, ~3 ani, 70% / 30%):** revenire la medie (wr / z / kel) pe EURUSD, GBPUSD, USDJPY la 15m, cu intrări doar în anumite ore (UTC).
1. Runda largă: 2.016 variante, 7 ferestre de oră. Au trecut 51 (2,5%). Noaptea asiatică (0–6 UTC) pierde aproape peste tot.
2. Grilă fină în jurul grupurilor bune: 1.872 de variante. Au trecut 344 (18%). Cele care au trecut au fost retestate cu costuri ×1,5 / ×2 / ×3.

| Grup | Trec | Trec și cu costuri duble |
|---|---|---|
| EURUSD seara (19–24 UTC), long, kel și z | 85 din 252 | 48 |
| GBPUSD seara, long, kel și z | 46 din 252 | 13 |
| USDJPY dimineața și prânzul (6–15 UTC), long, z cu ADX | 91 din 540 | 28 |
| EURUSD după-amiaza (12–21 UTC), kel cu trend | 119 din 576 | 75 |

**Pus în laborator ȘI pe demo (2):**

| Strategie | Primele 70% | Ultimele 30% |
|---|---|---|
| EURUSD_15m_X_kel-35-2.4-0-0-48-5-19-23 (long sub banda Keltner, intrări 19–23 UTC) | 89 tr., 71% pe plus, PF 1,94, +3,9%, cădere 1,5% | 52 tr., 67% pe plus, PF 1,67, +1,5%, cădere 0,7% |
| USDJPY_15m_X_z-60-2-0-0-48-5-25-7-13 (long la z-score < −2, ADX ≤ 25, intrări 7–13 UTC) | 100 tr., 69% pe plus, PF 1,58, +5,4%, cădere 1,4% | 39 tr., 72% pe plus, PF 1,61, +1,6%, cădere 1,2% |

- Ambele trec pragurile și cu costuri duble și triple. Cu fereastra mutată oră cu oră, EURUSD trece pentru toate pornirile între 17 și 21 UTC și pică în rest; USDJPY trece la 5, 7 și 8 UTC, deci platoul lui e mai slab.
- Puncte slabe: EURUSD a pierdut în prima jumătate din 2024 (−1,0%). 58 din 141 de tranzacții EURUSD și 89 din 139 USDJPY au loc când altă strategie de pe demo e deschisă pe aceeași piață.
- **Atenție la costuri:** istoricul are doar prețul mediu, nu și spread-ul. În jurul orei 22 UTC spread-ul poate crește mult; forward-ul pe demo va arăta costul real.
- Verificat: pe 3 ferestre de 1.000 de lumânări (cât vede bucla live) motorul dă aceleași tranzacții ca backtestul (6 din 6 la EURUSD, 3 din 3 la USDJPY).

**Nepuse:** EURUSD după-amiaza (e în mare parte strategia EURUSD_15m_X_kel-50-2.75-600 deja pe demo, doar filtrată pe ore; majoritatea au sub 30 de tranzacții în ultimele 30%); GBPUSD seara (nu rezistă la costuri triple: 1 din 46).

**Cod:** engine.py are acum parametrii h1 / h2 (fereastra de ore UTC pentru intrare) la familia X.

**Risc de noroc:** azi ~3.900 de variante (în total ~53.000 de la 11.12). Orele au fost alese după ce am văzut rezultatele, deci ultimele 30% nu mai sunt un test complet curat.

**Scos de pe demo:** nimic. Cele 2 US500 MR respinse la backtest rămân pe demo, în așteptarea deciziei lui Bogdan.

## 2026-12-17 · d) Ieșiri pentru strategiile X + b) aceleași rețete pe alte piețe și pe 1h/4h

**Sănătate:** bucla rulează (ultima „stare” la 08:46 UTC), fără erori noi din 14.12. Sesiunea a pornit cu întârziere (programată 16.12, rulată 17.12 dimineața).

**Demo:** cont −2,0% de la start (979,99 € la începutul zilei; era 968,70 € pe 15.12). Tranzacții închise noi: EURUSD_1h_X_kel short +0,29%, EURUSD_4h_RSI2 short +0,27%, USDJPY_15m_X_z +0,06%, USDJPY_4h_X_z inversat −0,10%, USDJPY_4h_X_macd short −0,22%. Deschise: GBPUSD_4h_X_don inversat (long), USDJPY_4h_X_z inversat (long), USDJPY_4h_X_macd (short). Laboratorul și demo-ul dau aceleași tranzacții (8 din 8 la forward). Strategiile pe indici (toate long, revenire la medie) n-au avut încă nicio intrare din 07.12. Toate au sub 30 de tranzacții la forward.

**1. Ieșiri pentru cele 20 de strategii X de pe demo (fără cele inversate):** 332 de variante — durată maximă ×0,5 / ×2 / ×4, țintă fixă 1 / 1,5 / 2 / 3 × ATR, trailing 2 / 3 / 4 ATR, stop 2 / 3 / 4 / 7 ATR, combinații țintă + durată.

| Ieșire (aceeași pentru toate 20) | Profit total primele 70% | Profit total ultimele 30% | Pe plus | Mai bună în ambele perioade |
|---|---|---|---|---|
| actuală (pe indicator) | +153,8% | +74,3% | 68% | – |
| țintă 1 ATR | −72 | −48 | **82%** | 0 din 20 |
| țintă 2 ATR | −23 | −28 | 72% | 0 din 20 |
| durată ×2 | −7 | +4 | 69% | 4 din 20 |
| trailing 3 ATR | −28 | −16 | 62% | 2 din 20 |
| stop 2 ATR | −35 | −25 | 57% | 0 din 20 |

- **Concluzie:** ieșirea actuală rămâne cea mai bună (la fel ca la 11.12 pentru cele 8 vechi). O țintă fixă mică urcă procentul de tranzacții pe plus (până la 82%), dar taie câștigurile mari și profitul scade cu ~45–65%. Nu se schimbă nimic.

**2. Aceleași 16 rețete X (1h/4h) aplicate pe 12 piețe și pe ambele intervale:** 384 de variante. Trec 20: cele 16 originale + doar 4 noi (~1%). Pentru cele 4: verificarea vecinilor (304 variante).
- US100_1h_X_wr-28-10-400 (PF 1,81 / 3,08): trece cu vecini, dar e aproape aceeași strategie ca US100_1h_X_wr-28-10-100 de pe demo. Nepusă.
- UK100_1h_X_wr-14-5-400 (PF 1,37 / 1,82, 68–77% pe plus): platou parțial (pragul și ADX-ul vecine pică); 62% din tranzacții se suprapun cu UK100_1h_X_wr-28-10-400 de pe demo. Varianta long+short: doar 8 din 144 de vecini trec. Nepusă.
- USDJPY_4h_X_wr-14-10-400 (PF 1,43 / 1,60): doar 38 + 16 tranzacții, 59% suprapunere cu USDJPY_4h_X_wr-14-15-100. Nepusă.
- GBPUSD_4h_X_wr-28-20 fără filtru de trend: vecinii pică (2 din 20). Nepusă.
- **Concluzie importantă:** rețetele câștigătoare NU se transferă pe alte piețe (99% pică). Fiecare merge pe piața pe care a fost găsită — e un semn de prudență (parte din rezultate pot fi potrivire pe trecut); forward-ul va decide.

**Risc de noroc:** azi 1.020 de variante (în total ~49.000 de la 11.12).

**Adăugat / scos de pe demo:** nimic. Cele 2 US500 MR respinse la backtest rămân pe demo, în așteptarea deciziei lui Bogdan.

## 2026-12-15 · e) Filtrul de volatilitate pe strategiile X + c) momentum / short pe BTC, petrol, aur, argint, USDJPY

**Sănătate:** bucla rulează (ultima „stare” la 15:31 UTC). O singură eroare azi: la 13:52 UTC prețul US100 1h n-a venit la timp (timeout), s-a refăcut la rularea următoare.

**Demo:** cont −2,3% de la start (968,70 € la începutul zilei). Tranzacții închise noi din 14.12: USDJPY_1h_X_kel inversat −0,12%, BTCC_1h_X_z inversat +0,81% (short). Deschise: GBPUSD_4h_X_don inversat (long) și USDJPY_4h_X_z inversat (long). Toate strategiile au sub 30 de tranzacții la forward.

**1. Filtrul de volatilitate `vf` (0,6 / 0,7 / 0,75 / 0,8 / 0,9 / 1,0) pe cele 23 de strategii X de pe demo:** 138 de variante.
- Nu ajută în general: scade numărul de tranzacții și, de cele mai multe ori, și profitul total. La 7 strategii pragul 0,75 le face să pice (UK100 1h wr, US100 1h wr-10, EURUSD 1h kel-10, US30 4h, UK100 4h, DAX 4h wr, USDJPY 4h wr).
- Singurul câștig vizibil: EURUSD_15m_X_kel cu 0,7–0,75 (PF 1,55 → 1,71 în primele 70%, 1,49 → 1,70 în ultimele 30%), dar profitul total e același, cu ~25% mai puține tranzacții. Nu merită.
- **Decizie:** nu se schimbă nimic la strategiile X.

**2. Momentum / urmărire de trend, long ȘI short (Donchian, momentum, MACD, squeeze), cu trailing 0/2/3/5 ATR, filtru ADX ≥ 0/20/25, cu/fără medie lungă:** BTC (Capital), petrol, aur, argint, USDJPY, pe 1h și 4h: 4.320 de variante. Au trecut 10 (0,2%), toate pe USDJPY 4h MACD. BTC, petrol, aur, argint: 0 (mediana PF 0,7–1,15 în primele 70%).
- Grilă fină pe USDJPY 4h MACD (ADX 20–30, stop 2–5 ATR, trailing 0–5, medie 0/100/200): 420 de variante, au trecut 35. Platou clar: ADX ≥ 25–28, fără medie lungă, stop 2–3 ATR (cu trailing 0–3 trec aproape toate). Cu cât pragul ADX e mai mare, cu atât mai bine (la 30 pică doar pentru prea puține tranzacții) — logic, nu întâmplător.
- Control pe alte 11 piețe (aceeași regulă, 264 de variante): 0 trec. E un efect doar al USDJPY (la fel ca la 11.12: pe USDJPY extremele continuă).

**Pus în laborator ȘI pe demo (1):**

| Strategie | Primele 70% | Ultimele 30% |
|---|---|---|
| USDJPY_4h_X_macd-0-1-48-3-2-25 (MACD trece de zero, doar când ADX ≥ 25; long și short; stop 3 ATR + trailing 2 ATR) | 86 tr., 43% pe plus, PF 1,62, +14,2%, cădere 7,8% | 26 tr., 38% pe plus, PF 2,32, +5,7%, cădere 1,9% |

- Long: 60 tr., +11,9%; short: 52 tr., +8,0% (ambele părți câștigă). ~37 de tranzacții pe an, durată medie ~2 zile. Puține tranzacții pe plus (~40%), dar câștigurile sunt de 2–3 ori mai mari decât pierderile.
- Atenție: se suprapune cu USDJPY_4h_X_z inversat (67 din 112 tranzacții în același timp) — aceeași idee (momentum pe USDJPY), deci diversificare mică; pe demo pot fi 3–4 poziții USDJPY deodată.
- Verificat: pe ultimele ~700 de lumânări (cât vede bucla live), motorul dă aceleași tranzacții ca backtestul (14 din 16; primele 2 diferă doar din cauza încălzirii indicatorilor).

**Risc de noroc:** azi 5.142 de variante (în total ~48.000 de la 11.12). Rata de trecere în runda largă (0,2%) e cât te-ai aștepta din întâmplare; am ales doar grupul cu platou și cu explicație logică.

**Scos de pe demo:** nimic (nicio strategie nu are încă 30 de tranzacții la forward). Cele 2 US500 MR respinse la backtest rămân pe demo, în așteptarea deciziei lui Bogdan.

## 2026-12-14 · h) Portofoliul celor 31 de strategii de pe demo + b) indici pe 15m + IBS / scăderi la rând

**Sănătate:** bucla rulează (ultima „stare” la 15:31 UTC). Dimineață (07:01 UTC) Capital.com a dat erori 502 la prețuri și poziții, o singură rulare; s-a refăcut singură. Fără alte erori.

**Forward (laborator):** din 07.12, cele 31 de strategii au doar 1 tranzacție închisă (EURUSD_4h_RSI2, +0,15%); strategiile X sunt pornite abia de vineri 11.12. Nu e neobișnuit: în istoric, cele 8 strategii vechi au avut 8 săptămâni din 161 cu ≤1 tranzacție (inclusiv 2 din ultimele 3 săptămâni din istoric). Pe demo: 3 poziții deschise azi (GBPUSD și 2×USDJPY, toate din strategiile inversate).

**1. Portofoliul celor 31 (backtest ~3 ani, 1.000 €, risc 0,5%/tranzacție, expunere max. 6x, limitele -3%/zi și -6%/săpt., cu capitalizare):**

| Test | Pe an | Cădere max. | Pe plus | Tranzacții |
|---|---|---|---|---|
| toate 31 | +73% | 7,5% | 65% | ~3.670 (~23/săpt.) |
| doar ultimele 30% (din 19.12.2025) | +68% | 5,8% | 63% | 1.105 |
| costuri duble | +44% | 10,8% | 63% | |
| fără cele 4 inversate | +47% | 6,4% | 70% | |
| fără BTC inversat | +59% | 6,3% | 67% | |
| doar cele 8 vechi | +10% | 4,9% | 72,5% | |

- Limita de expunere 6x aproape nu încurcă: 97% din semnale se execută (expunerea la intrare: mediană 2,4x, 90% din timp sub 5x). Maxim 15 poziții deodată.
- Corelații mici (medie 0,03 pe P&L zilnic). Cele mai legate: cele 2 US100_1h_X_wr (0,57), US500_4h_MR_r3 cu US500_4h_X_wr (0,55), EURUSD_1h_MR_r3 cu EURUSD_1h_X_kel-10 (0,51).
- Aglomerare pe aceeași piață: pe EURUSD până la 7 poziții deodată (57% din intrări când altă strategie e deja deschisă acolo), US100 până la 5. 192 din ~3.800 de intrări (5%) ar veni când altă strategie are poziție OPUSĂ pe aceeași piață (demo-ul le sare dacă contul nu e în modul hedging).
- Strategiile inversate (USDJPY ×2, BTC, GBPUSD Donchian) NU au stop de protecție (stopul devine țintă); pe demo sunt dimensionate ca și cum stopul ar fi la 1%. GBPUSD Donchian inversată poate ține o poziție până la 500 de lumânări de 4h (~3 luni).
- **Atenție, cifrele sunt mult prea optimiste:** cele 31 au fost alese din ~40.000 de teste, uitându-ne la toată perioada. Pe 08.12, pentru cele 8 vechi, estimarea prudentă era 5–15% pe an la risc 1%. Pentru toate 31: probabil 15–30% pe an la risc 0,5%, cu căderi de 10–15%; forward-ul o va arăta.

**2. Indici pe 15m, revenire la medie (Keltner / z-score / Williams %R), US100, US500, US30, DAX, UK100:** 960 de variante. Au trecut 2 (0,2%), izolate. Mediana PF: 0,66–0,92 (pierd după costuri). Grilă fină pe z-score cu fereastră lungă (n 80–200) pe US100/US500: 360 de variante, au trecut 8, dar în primele 70% PF-ul e la limită (1,0–1,35) și se strică la vecini (n 80 trece, n 100/125 nu). Ultimele 30% (2025–2026, agitate) arată bine pentru orice revenire la medie. **Nu s-a pus nimic.**

**3. IBS și „scăderi la rând” pe 8 piețe (indici + FX), 1h și 4h:** 1.536 de variante. Au trecut 5 (0,3%), toate EURUSD 4h „scăderi la rând”, împrăștiate, fără platou. **Nu s-a pus nimic.**

**Risc de noroc:** azi 2.856 de variante (în total ~43.000 de la 11.12). Rata de trecere de 0,2–0,3% e cât te-ai aștepta din întâmplare.

**Adăugat / scos de pe demo:** nimic. Nicio strategie nu are încă 30 de tranzacții la forward. Cele 2 US500 MR (respinse la backtest: „nu bate hold-ul”) sunt tot pe demo, în așteptarea deciziei lui Bogdan.

## 2026-12-13 · f) Perechi / spread

**Ce s-a testat (~16.000 de variante, aceleași praguri din gates.json, ~3 ani, 70% / 30%):** familie nouă `k='rel'`: z-score al raportului de preț față de altă piață (log(A / B) pe n lumânări). Când A a rămas mult în urma lui B → long pe A (sau short pe A când a luat-o mult înainte); ieșire când raportul revine la medie. Se tranzacționează un singur „picior” (demo-ul deschide poziții pe o singură piață).
1. 14 perechi (US100/US500, US100/US30, US500/US30, EURUSD/GBPUSD, aur/argint, DAX/UK100, US500/DAX, în ambele sensuri), pe 1h și 4h, n = 10–200, prag 1–3, cu/fără filtru de trend, cu/fără ADX ≤ 25: 11.760 de variante. Au trecut 51 (0,4%).
2. Aceleași perechi pe 15m: 2.240 de variante. Au trecut 8.
3. Grile fine în jurul grupurilor promițătoare (GBPUSD vs EURUSD 1h și 15m, DAX vs UK100 4h, US30 vs US500 1h, EURUSD vs GBPUSD 15m): 2.250 de variante.

**Ce a trecut cu platou și s-a pus în laborator ȘI pe demo (2):**

| Strategie | Primele 70% | Ultimele 30% | Vecini care trec |
|---|---|---|---|
| GBPUSD_1h_X_rel-EURUSD-75-1.5-0-0-24-5-25 (long GBPUSD când lira a rămas în urma euro, ADX ≤ 25) | 110 tr., 58% pe plus, PF 1,67, cădere 2,0% | 44 tr., 59% pe plus, PF 1,28, cădere 1,7% | 18 din 26 (116 din 648 în grila fină) |
| DAX_4h_X_rel-UK100-75-1.5-0-0-12-5-25 (long DAX când a rămas în urma UK100, ADX ≤ 25) | 48 tr., 71% pe plus, PF 1,95, cădere 4,3% | 28 tr., 64% pe plus, PF 1,86, cădere 5,8% | 9 din 26 |

- Control: același prag pe prețul simplu (z-score fără pereche) PICĂ pe ambele piețe (GBPUSD: PF 0,40 în ultimele 30%; DAX: PF 1,07 în primele 70%) — deci perechea aduce informație reală.
- GBPUSD e la limită în ultimele 30% (+1,5% net, fără cea mai bună tranzacție doar +0,46%): de urmărit la forward. DAX se suprapune mult cu DAX_4h_X_wr de pe demo (46 din 76 de tranzacții în același timp), deci diversificare mică.
- Verificat: motorul real (engine.step) pe fereastra live de 1.000 de lumânări dă exact tranzacțiile din backtest.

**Ce NU merge:** perechile de indici americani (US100/US500/US30) — câteva treceri izolate, fără platou (US30 vs US500: maxim 2 vecini); aur/argint: nimic. Pe 15m, EURUSD/GBPUSD au grupuri care trec (~6–10% din grila fină), dar doar ~50–55% tranzacții pe plus în primele 70% și puține tranzacții — nu le-am pus; de reluat dacă vrem mai multă activitate pe FX.

**Cod:** engine.py are acum `k='rel'` cu parametrul `ref` (piața de referință), funcțiile `attach_ref` și `x_ref`; run_lab ia prețul de referință din feed-ul deja descărcat (sau îl descarcă). research.py atașează istoricul pieței de referință la backtest. capital_demo.py: nume „pereche”.

**Risc de noroc:** azi ~16.000 de teste (în total ~40.000 de la 11.12). Rata de trecere la perechi (0,4%) e mică; am păstrat doar cele 2 grupuri cu platou clar.

**Scos de pe demo:** nimic (nicio strategie nu are încă 30 de tranzacții la forward).

## 2026-12-12 · a) FX pe 15m + c) short/momentum pe aur, argint, petrol, BTC

**Ce s-a testat (5.936 de variante, aceleași praguri din gates.json, ~3 ani, 70% / 30%):**
1. FX pe 15m (EURUSD, GBPUSD, USDJPY), revenire la medie wr / z / kel, cu/fără filtru de trend și ADX, stop 3 sau 5 ATR: 2.160 de variante. Au trecut 30 (1,4%) — aproape toate pe EURUSD Keltner.
2. Aur, argint, petrol, BTC (Capital.com) pe 1h și 4h, long ȘI short (wr / z), plus momentum (kel / z inversate): 2.048 de variante. Au trecut 4, fără platou (petrol 1h z-40: doar 2 vecini; BTC 1h inversat: e deja pe demo).
3. Grilă fină în jurul celor care au trecut (EURUSD și GBPUSD Keltner, USDJPY z-score) pe 15m: 1.728 de variante. EURUSD: 325 din 720 trec (platou larg); GBPUSD: 0 din 720 (trecerea din runda 1 a fost noroc); USDJPY: 57 din 288 (platou doar cu ADX ≤ 25 și stop 5 ATR).

**Ce a trecut și s-a pus în laborator ȘI pe demo (2):**

| Strategie | Primele 70% | Ultimele 30% | Vecini care trec |
|---|---|---|---|
| EURUSD_15m_X_kel-50-2.75-600-0-48-5 (long sub banda Keltner, în trend urcător) | 173 tr., 70% pe plus, PF 1,55, cădere 1,0% | 55 tr., 66% pe plus, PF 1,49, cădere 1,0% | 14 din 14 |
| USDJPY_15m_X_z-25-3.25-0-0-48-5-20 (long la z-score < -3,25, doar când ADX ≤ 20) | 71 tr., 72% pe plus, PF 1,82, cădere 1,0% | 35 tr., 69% pe plus, PF 1,42, cădere 0,8% | 10 din 12 |

- ~75 + ~35 de tranzacții pe an. Durata medie ~7 ore. Câștigurile pe tranzacție sunt mici (la levier 1:1 ~+0,03%), dar demo-ul dimensionează după stop (0,5% risc), deci contează PF-ul și procentul pe plus.
- EURUSD 15m se suprapune parțial cu strategiile EURUSD 1h/4h de pe demo: 35% din tranzacții au loc când o altă strategie EURUSD e deja deschisă.

**Ce NU merge:** GBPUSD pe 15m; aur, argint și petrol (nici long, nici short, nici momentum) pe 1h/4h — PF sub 1,3 în primele 70% sau pierdere după costuri. Concluzia de la 11.12 rămâne: revenirea la medie merge pe indici și FX, nu pe mărfuri.

**Risc de noroc:** azi ~5.900 de teste (în total ~24.000 de la 11.12). Am ales doar din grupuri cu platou; GBPUSD a arătat exact capcana (a trecut o variantă izolată, grila fină a picat-o complet).

**Scos de pe demo:** nimic (verificarea automată nu a respins încă nicio strategie la forward: toate au sub 30 de tranzacții).

## 2026-12-11 (2) · Generator de strategii: ~18.000 de variante, 19 strategii noi pe demo

**Cerut de Bogdan:** minimum 100 de strategii noi testate și mai multă activitate pe demo, inclusiv short.

**Ce s-a construit:** familia X în engine.py (generator): 11 tipuri de intrare (Williams %R, IBS, scăderi la rând, z-score, Keltner, Donchian, momentum, MACD, squeeze Bollinger, ora din zi, ziua din săptămână), filtre comune (medie lungă, ADX, long/short), ieșiri comune (stop, țintă, trailing, durată maximă) și varianta INVERSATĂ (poziția opusă, aceleași momente). Piețe noi în MK: US30, UK100, SILVER, OIL, GBPUSD, USDJPY, BTCC (BTC de la Capital.com). capital_demo.py: toate piețele, USDJPY calculat corect, risc 0,5%/tranzacție (sunt 27 de strategii pe demo).

**Ce s-a testat (cu motorul real + research.simulate + pragurile din gates.json, ~3 ani, 70% / 30%):**
1. Runda 1: 3.624 de variante — toate cele 11 tipuri pe 12 piețe, pe 1h și 4h. Au trecut 11.
2. Runda 2: 13.824 de variante — revenire la medie (wr / z / kel) cu grile fine, filtru ADX, stop 3 sau 5 ATR, pe 9 piețe. Au trecut ~160.
3. Runda 3: 1.663 de strategii care pierdeau clar, INVERSATE (ideea lui Bogdan). Au trecut 16 (momentum pe USDJPY 1h/4h, plus BTC 1h, GBPUSD 4h, petrol 4h, US500 4h).

**Concluzii:**
- Tot ce e trend/breakout/momentum pe indici și aur pică (mai ales „nu bate hold-ul”: aurul a crescut +107% în primele 70%).
- Funcționează constant revenirea la medie cu filtru de trend și ADX < 25 pe indici (US100, US500, US30, UK100, DAX) și FX (EURUSD, GBPUSD, USDJPY): 56–80% tranzacții pe plus, PF 1,3–2,7, în ambele perioade.
- Inversarea: 1% din strategiile care pierd devin bune inversate; restul pierd și inversate (costurile). Excepție clară: USDJPY (10 variante vecine trec) — acolo extremele continuă, nu revin.
- Risc de noroc: ~18.000 de teste ⇒ unele treceri sunt întâmplătoare. De aceea s-au ales doar reprezentanți din grupuri cu platou (≥3 variante vecine care trec), plus 2–3 grupuri de 2.

**Pus în laborator și pe demo (19):** USDJPY_4h_X_wr-14-15-100-0-12-5, UK100_1h_X_wr-28-10-400-0-24-5-25, US100_1h_X_wr-28-10-100-0-24-5-25, US100_1h_X_wr-28-5-100-1-24-5-25, EURUSD_1h_X_kel-20-2.5-400-1-24-3, EURUSD_1h_X_kel-10-1.5-200-0-24-3, EURUSD_1h_X_z-40-2.5-400-1-24-5, GBPUSD_4h_X_wr-14-5-200-1-12-5-25, US30_4h_X_wr-14-5-400-0-12-5-25, UK100_4h_X_wr-14-10-400-0-12-3-25, GBPUSD_4h_X_kel-10-2.5-0-1-12-3, US500_4h_X_wr-5-5-100-0-12-5, US100_1h_X_z-40-2.5-200-0-24-3, DAX_4h_X_wr-28-20-0-0-12-5-25, UK100_1h_X_z-40-2-200-1-24-3, USDJPY_1h_X_kel-10-2.5-0-1-24-5-1 (inversat), USDJPY_4h_X_z-10-2-0-1-12-5-1 (inversat), BTCC_1h_X_z-10-2.5-0-1-24-5-1 (inversat), GBPUSD_4h_X_don-55-200-1-500-3-1 (inversat).

**Sesiunea zilnică:** rulează acum și în weekend și are voie să pună pe demo strategiile validate (autorizat de Bogdan pe 11.12.2026).

## 2026-12-11 · d) Ieșiri mai bune

**Ce s-a testat (70 de variante în total):** aceleași intrări ca acum, la cele 8 strategii de pe demo (și la variantele lor cu filtrul de volatilitate `-0.75`), doar ieșirea schimbată; aceeași regulă pentru toate 8. Simulatorul propriu a fost verificat întâi: fără modificări dă exact tranzacțiile motorului real (research.simulate), la 0,001% diferență (rotunjire).
1. Durată maximă: 6 / 12 / 24 (acum) / 48 / 96 lumânări.
2. Pragul indicatorului de ieșire mutat mai devreme/mai târziu (-20, -10, +10, +20).
3. Țintă fixă 0,5 / 1 / 1,5 / 2 / 3 × ATR, în locul ieșirii pe indicator sau împreună cu ea.
4. „Prima închidere pe plus” (în loc de indicator sau împreună cu el).
5. Stop mutat la prețul de intrare după +0,5 / 1 / 1,5 ATR; fără stop.
6. Ieșiri parțiale (jumătate la țintă/indicator, jumătate mai târziu) – 4 variante.
7. Lățimea stopului: 2 / 3 / 4 / 5 / 7 / 10 × ATR, măsurat în „R” (la risc 1%/tranzacție).

**Rezultat: nicio ieșire nouă nu e mai bună decât cea actuală (ieșirea pe indicator).**

| Toate 8 (procente, cu costuri) | Primele 70% | Ultimele 30% |
|---|---|---|
| acum (indicator, max 24 lumânări) | 863 tr., 73% pe plus, PF 1,49, +37,9 R | 314 tr., 72% pe plus, PF 1,87, +19,4 R |
| țintă 0,5 ATR, fără indicator | 91,6% pe plus, PF 1,15, +2,7 R | 91% pe plus, PF 1,23, +0,2 R |
| țintă 1 ATR, fără indicator | 83% pe plus, PF 1,26 | 80% pe plus, PF 1,06 |
| durată max. 12 | PF 1,47, +35,7 R | PF 2,00, +21,1 R |
| prag ieșire -10 (mai devreme) | PF 1,46, +32,8 R | PF 1,61, +13,0 R |
| prag ieșire +10 (mai târziu) | PF 1,32, +32,3 R | PF 1,39, +13,0 R |
| stop la intrare după +0,5 ATR | 60% pe plus, PF 1,45 | 61% pe plus, PF 1,93 |
| jumătate țintă 1 ATR + jumătate indicator | 74% pe plus, PF 1,50, +31,5 R | PF 1,87, +16,9 R |

**Concluzii:**
- **Capcana „procent mare de câștig”:** o țintă mică (0,5 ATR) ridică tranzacțiile pe plus la ~91%, dar câștigurile devin mici și pierderile rămân mari: profitul total aproape dispare (PF 1,15–1,23). Ieșirea actuală are 72–77% pe plus și de ~15 ori mai mult profit.
- Durata maximă: aproape toate tranzacțiile se închid singure înainte de 24 de lumânări; 12 e mai bun doar în ultimele 30% (mai prost în primele 70%), deci nu schimbăm. 6 strică.
- Mutarea stopului la intrare (breakeven) și ieșirile parțiale nu ajută: taie exact tranzacțiile care ar fi revenit.
- Fără stop arată puțin mai bine pe hârtie, dar stopul de 3–5 ATR e asigurarea contra unei căderi bruște; rămâne.
- Lățimea stopului e în fond alegerea levierului: 4 ATR dă mai mult „R” în primele 70%, dar raportul câștig/cădere în ultimele 30% e la fel sau mai prost decât la 5 ATR. Nu schimbăm.
- Singura variantă marginal mai bună: „țintă 3 ATR sau indicator” (+1,6 R în 3 ani, cădere 9,9 → 8,4 R în primele 70%, identic în ultimele 30%) – prea mică și inconsecventă pe strategii; nu merită.
- Cu filtrul de volatilitate concluziile sunt aceleași.

**Adăugat în laborator:** nimic. Pe demo nu s-a schimbat nimic.

## 2026-12-10 (2) · c) Filtre de volatilitate pentru revenirea la medie

**Ce s-a testat (~75 de variante în total):** pe cele 8 strategii de pe demo (1.177 de tranzacții în 3 ani), fiecare tranzacție împărțită după cât de agitată era piața la intrare:
1. ATR ca % din preț, comparat cu ultimele 500/1.500/6.000 de lumânări (percentilă) – 28 de variante.
2. Raportul „volatilitate scurtă / volatilitate lungă” = ATR pe 24 de lumânări împărțit la media ATR pe 120/240/480 de lumânări, ca percentilă și ca prag fix (0,7–1,0) – ~47 de variante.
Aceeași regulă pentru toate 8 strategiile (nu reglată separat), aleasă pe primele 70% și verificată pe ultimele 30%. Și în procente, și în „R” (câștig raportat la stop, adică cum arată la risc 1%/tranzacție).

**Rezultat:** un filtru trece: **nu intra când piața e mult mai calmă decât de obicei** (ATR 24 < 0,75 × media ATR pe 120 de lumânări). Cele mai calme 20% din momente pierd în ambele perioade (PF 0,79 / 0,86 în R).

| Toate 8 împreună (procente, cu costuri) | Primele 70% | Ultimele 30% |
|---|---|---|
| fără filtru | 861 tr., 73% pe plus, PF 1,48 | 314 tr., 72% pe plus, PF 1,87 |
| cu filtru 0,75 | 700 tr., 74% pe plus, PF 1,72 | 253 tr., 77% pe plus, PF 2,36 |

- La risc 1%/tranzacție (în R, pe 3 ani): fără filtru +56,5 R, cădere 9,9 R; cu filtru +64,1 R, cădere 8,1 R, cu 19% mai puține tranzacții. Platou: pragurile 0,7 / 0,75 / 0,8 și ferestrele 120 / 240 dau toate îmbunătățiri similare.
- Pe motorul real (research.simulate) toate cele 8 variante filtrate trec pragurile automate. Exemple: US100 1h RSI2: 74% pe plus, PF 1,67 / 4,89 (era 1,47 / 2,95), cădere 4,1%; US100 1h MR pb: PF 1,57 / 1,66 (era 1,45 / 1,39), cădere 4,3% (era 6,2%); EURUSD 4h RSI2: PF 2,03 / 2,71, 90% pe plus în ultimele 30%.
- Cele două US500 respinse automat („nu bate hold-ul”) trec cu filtru: US500 1h MR cum PF 2,05 / 2,44; US500 4h MR r3 PF 1,59 / 2,00.
- Unde nu ajută: EURUSD 1h MR cum (PF 1,93 / 1,69 → 1,76 / 1,53, puțin mai prost). Percentila simplă a ATR (fără raport) NU e stabilă: cele mai calme momente erau bune în primele 70% și proaste în ultimele 30%.
- Atenție: ultimele 30% (2025–2026) au fost o perioadă agitată, bună pentru revenirea la medie; PF-urile foarte mari de acolo (4–5) nu trebuie așteptate în viitor. Pe ultimele 30% fiecare strategie are doar 21–57 de tranzacții. Explicație logică: în piață calmă scăderea e mică și câștigul nu acoperă costul fix.

**Adăugat în laborator:** 8 variante noi, cu parametrul `vf=0.75` (ID-urile se termină în `-0.75`), plus funcția `vol_ok` în engine.py. Strategiile vechi rămân neschimbate. Pe demo nu s-a schimbat nimic.

**Propus lui Bogdan (nedecis):** după ~2–4 săptămâni de forward în laborator, înlocuirea pe demo a celor 8 strategii cu variantele lor filtrate (sau măcar a celor două US500 respinse).

## 2026-12-10 · b) Calendar și ore

**Ce s-a testat (42 de variante în total):**
1. Cele 8 strategii de pe demo, despărțite pe ora de intrare (ora New York), ziua săptămânii și zi din lună. Apoi 3 filtre alese pe primele 70% din date și verificate pe ultimele 30%: fără intrări după ziua 26 a lunii, fără intrări între 18:00 și 03:00 (ora NY), fără intrări duminica/luni.
2. Strategii de calendar separate pe US100, US500, US30, DE40 (1h): „peste noapte” (cumperi la închidere, vinzi la deschidere), „doar sesiunea de zi”, „sfârșit/început de lună” (intri cu 1–2 zile înainte de final, ieși în a 2-a/3-a/4-a zi a lunii noi). Cu costuri și finanțare.

**Rezultat:** nimic nu trece.

| Test | Primele 70% | Ultimele 30% |
|---|---|---|
| Strategiile US, fără filtru | PF 1,44, 73% pe plus | PF 1,87, 71% pe plus, +26,8% |
| la fel, fără intrări după ziua 26 | PF 1,97 (arăta excelent) | PF 1,85, +22,3% (mai prost) |
| la fel, fără intrări 18–03 NY | PF 1,56 | PF 1,81, +18,7% (mai prost) |
| EURUSD, oricare din cele 3 filtre | PF ~1,8, nicio îmbunătățire | PF 1,60–1,66 față de 1,81 (mai prost) |
| US100 peste noapte | PF 1,12 | PF 0,93 (pierde) |
| Sesiunea de zi, toți indicii | PF 0,95–1,00 | PF 0,71–0,96 (pierde) |
| Sfârșit/început de lună, toți indicii | PF 0,5–1,2 (pierde) | PF 1,1–14, dar doar 11 tranzacții |

**Concluzii:**
- Filtrele de calendar NU ajută strategiile existente: ce arăta bine în primele 70% (mai ales „fără sfârșit de lună”, PF 1,44 → 1,97) s-a inversat în ultimele 30%. Exemplu clar de potrivire pe trecut. Strategiile rămân cum sunt.
- „Peste noapte” și „doar ziua” pe indici nu acoperă costul + finanțarea.
- Efectul de sfârșit/început de lună: doar ~37 de tranzacții în 3 ani pe piață (sub minimul de 60) și pierde în primele 70%; câștigul din ultimele 30% e pe prea puține tranzacții ca să conteze.
- Zilele cu știri mari (Fed, inflație, locuri de muncă) nu s-au putut testa: nu avem un calendar economic în date. Rămâne pentru subiectul f).

**Adăugat în laborator:** nimic.

## 2026-12-08 · a) Portofoliul celor 8 strategii de pe demo

**Ce s-a testat:** toate cele 8 strategii împreună pe un cont de 1.000 € cu capitalizare (21.11.2023 – 07.12.2026), cu limitele de pe demo (1% risc, -3%/zi, -6%/săptămână, expunere max. 6x) și finanțare și în weekend. Plus 5 alte niveluri de risc, 2 limite de poziții pe piață și 153 de variante cu câte un parametru schimbat, plus 128 de variante cu mai mulți parametri schimbați deodată. Intrările și ieșirile vin din motorul real (engine.step).

| Test | Pe an | Cădere max. | Pe plus |
|---|---|---|---|
| 8 strategii, risc 1% | +19,7% | 9,4% | 73% |
| la fel, doar ultimele 30% din date | +22,0% | 5,5% | 71% |
| risc 0,5% | +9,1% | 5,3% | 73% |
| risc 2% | +36,3% | 15,6% | 73% |
| costuri duble, risc 1% | +8,8% | 13,7% | 73% |
| fără cele 2 strategii respinse, risc 1% | +18,5% | 8,5% | 73% |
| fără cele 2 respinse, costuri duble | +10,1% | 12,9% | 73% |
| câte un parametru mutat puțin (mediană din 200 de combinații) | +16,1% | 9,6% | – |
| toți parametrii mutați (mediană din 60 de combinații) | +5,5% | 13,7% | – |

**Concluzii:**
- Circa 7 tranzacții pe săptămână, 27 din 38 de luni pe plus. EURUSD nu e corelat cu indicii (aproape 0); US100 și US500 sunt slab spre moderat corelate.
- Cei +19,7% sunt optimiști: strategiile au fost alese uitându-ne și la ultimele 30% din date, iar costul real contează mult. Așteptare prudentă: 5–15% pe an la risc 1%, cu căderi de 10–15%.
- Slabe: US500_1h_MR_cum-10-100-24-0-5 (pragul 8 sau 12 în loc de 10 nu mai trece) și US500_4h_MR_r3-20-100-24-0-5 (merge doar la praguri de 20–25). Amândouă sunt deja respinse de verificarea automată („nu bate hold-ul la același risc”), dar rulează pe demo.
- Cele mai stabile: cele două EURUSD 1h MR și EURUSD 4h RSI2. Pe US100 RSI2 1h, pragul de 5 e sensibil (la 7 și 10 pică în primele 70%).

**Adăugat în laborator:** nimic (nu a apărut nicio strategie nouă).

**Propus lui Bogdan (nedecis):** scoaterea celor două strategii US500 MR de pe demo, păstrate în laborator.
