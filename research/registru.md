# Registru de cercetare

Ce s-a testat, ce a ieșit și ce urmează. Cea mai nouă sesiune e sus.

## Următorul subiect
c) filtre de volatilitate pentru revenirea la medie (percentila ATR, regim calm/agitat), pe cele 8 strategii de pe demo.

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
