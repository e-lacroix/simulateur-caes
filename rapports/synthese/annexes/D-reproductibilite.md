# Annexe D : reproductibilité

*Généré par `python rapports/synthese.py`.*

| Élément | Valeur |
|---|---|
| Dépôt | https://github.com/e-lacroix/simulateur-caes, commit `9dac4e3` (fichiers modifiés depuis : voir `git status`) |
| Version du paquet (`pyproject.toml`) | 0.12.0 |
| Python | 3.11.9 |
| Dépendances | CoolProp 8.0.0, numpy 2.4.6, scipy 1.17.1, pandas 3.1.0, matplotlib 3.11.2, PyYAML 6.0.3, pytest 9.2.0 |
| Tout régénérer | `python generer_tout.py` (14 étapes + `synthese` ; `--liste`, `--sans-longs`) |
| Tests | `python -m pytest -q` (voir `CLAUDE.md` pour le nombre attendu ; intégration continue dans `.github/workflows/tests.yml`) |
| Vérification des chiffres cités | 22/22 retrouvés (`python generer_tout.py --etapes verifier`) |
| Licence | GPL-3.0-or-later (`LICENSE`, `CITATION.cff`) |

## Durées du dernier passage complet

| Étape | Durée | État |
|---|---|---|
| registre | 0.0 min | ok |
| scenarios | 0.0 min | ok |
| validation | 54.5 min | ok |
| non_regression | 2.1 min | ok |
| tableau_de_bord | 1.5 min | ok |
| tableau_1000 | 0.2 min | ok |
| phase5 | 5.5 min | ok |
| phase7 | 3.2 min | ok |
| phase9 | 1.2 min | ok |
| analyse | 30.4 min | ok |
| exemples | 6.5 min | ok |
| api | 0.1 min | ok |

Total : 105.1 min ; journal : C:\Users\Wilson\Documents\exposcience\Expo-sciences-2026-2027\simulateur\rapports\generer_tout.log
