# Trading Lab (Bogdan + Claude)

Laborator de strategii de trading (paper trading) + alerte + executie automata pe contul DEMO Capital.com.
Ruleaza pe GitHub Actions la fiecare 15 minute.

- `engine.py` - strategiile si motorul de simulare (aceeasi logica ca versiunea de pe Mac)
- `capital_demo.py` - executie automata DOAR pe serverul demo Capital.com (US100 trend 15m)
- `run.py` - punctul de intrare: laborator, alerte, demo, raport zilnic
- `state/` - starea laboratorului si istoricul tranzactiilor (actualizate automat)
- Notificarile apar ca comentarii pe issue-ul "Semnale trading".

Cheile Capital.com sunt doar in GitHub Secrets (criptate). Nu se tranzactioneaza niciodata pe contul real.

## Cercetare și pipeline (din 07.12.2026)
- `research.py` - backtest pe istoric lung, test pe date nevăzute (ultimele 30%), evaluarea forward din laborator și Monte Carlo
- `gates.json` - pragurile fixate dinainte, pe care orice strategie trebuie să le treacă
- `dashboard.py` - generează dashboard-ul (`site/`), publicat pe GitHub Pages; în Safari: File > Add to Dock = aplicație pe Mac
- Stadii: IDEE → BACKTEST → OUT_OF_SAMPLE → FORWARD (paper) → CANDIDAT → LIVE. LIVE se pornește doar manual
  (în `state/pipeline.json`, la strategia aleasă: `"live": true`).
- Strategii noi în laborator: filtru de regim (`rg` = medie lungă) și vot între strategii (`VOTE`, k = câte trebuie să fie de acord).
- Mai târziu, când are sens: Kronos (prognoză din lumânări) și TradingAgents (analiză multi-agent).
