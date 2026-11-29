# Phase 14 : lire et refaire chaque figure de la synthèse

*Explication en langage simple (niveau secondaire 5). Phase 14 du simulateur, novembre 2026. La synthèse est dans `rapports/synthese/` et se régénère par `python rapports/synthese.py` (ou `python generer_tout.py --etapes synthese`). Cette page dit comment lire et refaire chaque figure ; elle n'écrit ni rapport ni affiche : ces textes appartiennent à l'auteur.*

## Ce qu'est la synthèse, et ce qu'elle n'est pas

Douze phases ont produit des dizaines de rapports. La synthèse les relit et en tire le matériel dont on a besoin pour écrire soi-même : neuf **constats** chiffrés avec leur preuve et leur confiance, des **comparaisons**, onze **figures** finales, la liste des **écarts** avec les publications, les **limites**, et quatre **annexes**. Elle ne contient aucune phrase « pour le rapport » : pas d'introduction, pas de conclusion, pas de « nous avons démontré ». Un cahier de laboratoire, pas un texte.

Tout y est recalculé à partir des rapports existants par un script. Une seule simulation nouvelle : l'effet de la température extérieure sur D (six températures). Les chiffres recopiés dans `constats.md` sont contrôlés par `docs/chiffres_cles.yaml`, comme ceux des pages d'explication.

## Chaque figure existe en deux versions

| Version | Fichiers | Pour quoi |
|---|---|---|
| annexe | `figures/<nom>.png` (300 dpi), `<nom>.svg` | une page A4, lisible de près, titre complet |
| affiche | `figures/<nom>_affiche.png`, `_affiche.svg` | polices agrandies, titre court avec une seule idée, lisible à 1,5 m |

À côté, `<nom>.csv` contient exactement les nombres tracés : on peut refaire la figure dans un autre outil (tableur, autre langage) sans relancer le simulateur. `figures.md` donne pour chacune ce qu'elle montre, comment la lire, le chiffre clé, d'où viennent les données, la commande et les limites. Les PNG et SVG ne sont pas suivis par git (trop gros, régénérables) ; les CSV le sont.

## Comment lire chaque figure

1. **`validation_mesures`** : cinq paires de barres, la mesure de Dormoy ramenée à 100 % et le simulateur à côté. Si la barre bleue est plus courte que la grise, le simulateur donne moins que la mesure. L'écart le plus grand est −2,5 % sur l'énergie de charge. Refaire : `python validation/tableau_de_bord.py` puis `python rapports/synthese.py`.
2. **`ecarts_tableau_de_bord`** : une barre par grandeur comparée à une publication, vers la gauche quand le simulateur donne moins. Les pointillés marquent ± 5 %. Vert : reproduit ; jaune : écart expliqué par un paragraphe ; orange : non expliqué (une seule barre, le cas de base de Dormoy).
3. **`cascade_1000_D`** : sur 1000 unités d'énergie utile tirées du réseau, chaque barre orange est ce qu'un poste détruit ; la grise est de l'air qui reste dans les bouteilles pour le cycle suivant ; la verte est ce qui revient au réseau. Les 37 étapes du tableau d'origine sont regroupées en neuf postes.
4. **`rendements_A_E`** : deux barres par architecture. Quand elles sont égales, aucune chaleur n'est achetée ; quand la seconde est plus basse (B), c'est que la chaleur de la chaudière est comptée au dénominateur. C'est la figure qui dit ce que vaut le gravier.
5. **`chaleur_restante_transport`** : une courbe par épaisseur d'isolant ; elle descend comme e^(−t/τ). Le rapport de transport calcule τ à la main (26 jours pour 2 m³ sous 20 cm).
6. **`effet_temperature`** : le rendement de D quand l'air est aspiré dehors, de −20 à 30 °C ; chaque point porte aussi la température de l'air rejeté par la turbine. Le rendement monte en hiver, mais l'air rejeté passe sous 0 °C. C'est la seule figure que `synthese.py` simule lui-même (`--sans-simulation` pour réutiliser le CSV).
7. **`tornade`** : chaque barre est le rendement de D quand un seul réglage va de sa borne basse à sa borne haute. Plus la barre est longue, plus le réglage compte.
8. **`sobol`** : la même question, mais tous les réglages bougent ensemble. Une barre bleue longue avec une barre verte courte veut dire que le réglage ne compte qu'en combinaison avec d'autres (le volume des cuves).
9. **`pareto`** : chaque point gris est une configuration essayée ; les points orange sont celles que rien ne bat sur les deux objectifs à la fois ; le carré vert est D de départ, qui est battu.
10. **`incertitude_modele_parametres`** : deux barres par grandeur ; l'orange est l'étendue du résultat quand on change de modèle (phase 7), la bleue quand on tire les données dans leurs fourchettes (phase 10). Changer de modèle pèse plus.
11. **`comparaison_technologies`** : la masse qu'il faut pour tenir un centre d'urgence 72 h, en air comprimé, en batteries, en diesel. Le résultat est négatif pour l'air comprimé et la figure le dit.

## Lire un constat

Chaque fiche de `constats.md` a cinq rubriques, toujours dans le même ordre : la question, les chiffres clés, la figure, la preuve (le fichier et le tableau d'où vient chaque nombre), la confiance (validé sur mesure, sur simulation publiée, modèle non validé, ou dépendant d'une hypothèse) et ce qui pourrait faire changer le chiffre. La confiance n'est pas une opinion : elle vient de l'état de chaque modèle dans `docs/suivi-modeles.md`.

Deux règles qu'on retrouve partout : les deux rendements sont toujours donnés (avec et sans la chaleur achetée), et un résultat défavorable est écrit comme tel (le centre d'urgence, le cas de base de Dormoy).

## Refaire tout

```text
python generer_tout.py                  # tout, dont l'étape synthese (≈ 3 h)
python generer_tout.py --etapes synthese,verifier
python rapports/synthese.py --sans-simulation
```

L'annexe D (`annexes/D-reproductibilite.md`) donne le commit, les versions de Python et des bibliothèques, les durées du dernier passage et le résultat de la vérification des chiffres.

## À retenir

1. La synthèse est du matériel, pas un texte : constats avec preuves, figures avec données, limites listées.
2. Chaque figure se refait à partir de son CSV, et chaque chiffre recopié est vérifié par une commande.
3. Ce que les figures ne disent pas (l'interprétation, ce qu'on en conclut, ce qu'on dira au jury) reste à écrire par l'auteur.
