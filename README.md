# Trading Lab (Bogdan + Claude)

Laborator de strategii de trading (paper trading) + alerte + executie automata pe contul DEMO Capital.com.
Ruleaza pe GitHub Actions la fiecare 15 minute.

- `engine.py` - strategiile si motorul de simulare (aceeasi logica ca versiunea de pe Mac)
- `capital_demo.py` - executie automata DOAR pe serverul demo Capital.com (US100 trend 15m)
- `run.py` - punctul de intrare: laborator, alerte, demo, raport zilnic
- `state/` - starea laboratorului si istoricul tranzactiilor (actualizate automat)
- Notificarile apar ca comentarii pe issue-ul "Semnale trading".

Cheile Capital.com sunt doar in GitHub Secrets (criptate). Nu se tranzactioneaza niciodata pe contul real.
