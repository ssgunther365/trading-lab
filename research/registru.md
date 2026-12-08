# Registru de cercetare

Ce s-a testat, ce a ieșit și ce urmează. Cea mai nouă sesiune e sus.

## Următorul subiect
b) calendar și ore: ora din zi, ziua săptămânii, început/sfârșit de lună, deplasarea peste noapte a indicilor.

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
