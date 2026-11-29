# Figures finales

*Générées par `python rapports/synthese.py` dans `rapports/synthese/figures/`. Chaque figure existe en version annexe (`<nom>.png` à 300 dpi, `<nom>.svg`) et affiche (`<nom>_affiche.*`, polices agrandies, titre court, lisible à 1,5 m) ; ses données sont dans `<nom>.csv`. Les PNG et SVG ne sont pas suivis par git ; les CSV et cette page le sont. Style commun `caes/graphiques.py`. Pas de légende rédigée : ce que la figure montre, comment la lire, le chiffre clé, les données, la commande, les limites.*

| # | Fichier | Titre (annexe) | Question |
|---|---|---|---|
| 1 | `validation_mesures` | Les cinq mesures de Dormoy et ce que donne le simulateur | 1 |
| 2 | `ecarts_tableau_de_bord` | Les 51 grandeurs du tableau de bord : écart et verdict | 1 |
| 3 | `cascade_1000_D` | Où va l'énergie utile dans D (1000 unités à la charge) | 2 |
| 4 | `rendements_A_E` | Rendement aller-retour des architectures A à E, deux définitions | 3 |
| 5 | `chaleur_restante_transport` | Chaleur restante dans les cuves selon la durée et l'isolant | 4 |
| 6 | `effet_temperature` | Effet de la température extérieure sur D (air aspiré dehors) | 5 |
| 7 | `tornade` | Un paramètre à la fois : ce qui fait bouger le rendement de D | 6 |
| 8 | `sobol` | Indices de Sobol du rendement de D (dix paramètres ensemble) | 6 |
| 9 | `pareto` | Électricité livrée contre masse : le front de Pareto de D | 7 |
| 10 | `incertitude_modele_parametres` | Incertitude due au modèle et incertitude due aux données | 6 |
| 11 | `comparaison_technologies` | Tenir un centre d'urgence 72 h : masse de trois solutions | 8 |

## Figures écartées, et pourquoi

- Les cinq cascades « 1000 unités » de A à E (`rapports/phase5/cascade_*.png`) : redondantes avec la figure 3 et le tableau des architectures ; D suffit.
- Le givre selon le climat (`rapports/phase9/fig_givre.png`) : l'information tient en une ligne du constat 5.
- Le dimensionnement des cuves (`rapports/phase5/fig_dimensionnement.png`) : repris en chiffres dans le constat 3.
- Les courbes de puissance d'un module et de la flotte (`rapports/scenarios/centre_urgence_*.png`) : utiles en annexe du rapport de scénario, pas pour l'affiche.
- L'histogramme des incertitudes (`rapports/phase10/incertitudes.png`) : remplacé par la figure 10, qui met l'incertitude des données en face de celle des modèles.

## 1. `validation_mesures`

**Ce que la figure montre.** Les cinq grandeurs mesurées sur le banc de Dormoy (charge 1 → 190 bar, décharge 190 → 50 bar) et la valeur simulée.

**Comment la lire.** Chaque paire de barres : la mesure (100 %) et le simulateur en pourcentage de la mesure ; les nombres sont les valeurs réelles et l'écart.

**Chiffre clé.** écart maximal 2.5 % (énergie de charge : -2.5 %).

**Données.** rapports/validation/tableau_de_bord.csv (lignes « mesure ») ; données tracées : `figures/validation_mesures.csv`.

**Commande.** `python validation/tableau_de_bord.py puis python rapports/synthese.py`.

**Limites.** Cinq mesures seulement, un seul banc, sans turbine ; la température de l'air aspiré (52 °C) est une hypothèse déduite du débit mesuré (phase 1).

**Fichiers.** `validation_mesures.csv`, `validation_mesures.png`, `validation_mesures.svg`, `validation_mesures_affiche.png`, `validation_mesures_affiche.svg`.

## 2. `ecarts_tableau_de_bord`

**Ce que la figure montre.** L'écart entre la valeur publiée et la valeur simulée pour chaque grandeur comparée (Dormoy, Tola, Shi).

**Comment la lire.** Barre vers la droite : le simulateur donne plus que la publication ; pointillés à ± 5 % ; la couleur est le verdict.

**Chiffre clé.** 30 reproduites (< 5 %), 20 écarts expliqués, 1 non expliqué (cas de base de Dormoy, −15 %).

**Données.** rapports/validation/tableau_de_bord.csv ; données tracées : `figures/ecarts_tableau_de_bord.csv`.

**Commande.** `python validation/tableau_de_bord.py puis python rapports/synthese.py`.

**Limites.** Cinq lignes seulement sont des mesures ; les autres sont des croisements avec des simulations publiées ou des fiches de fabricant.

**Fichiers.** `ecarts_tableau_de_bord.csv`, `ecarts_tableau_de_bord.png`, `ecarts_tableau_de_bord.svg`, `ecarts_tableau_de_bord_affiche.png`, `ecarts_tableau_de_bord_affiche.svg`.

## 3. `cascade_1000_D`

**Ce que la figure montre.** Répartition de l'exergie (énergie utile) perdue à chaque étape d'un cycle de l'architecture D, de 1000 unités d'électricité tirées du réseau à 171 rendues.

**Comment la lire.** Les barres orange sont des pertes par poste (regroupées depuis les 37 étapes du tableau), la grise un stock qui reste pour le cycle suivant, la verte l'électricité rendue.

**Chiffre clé.** moteur et mécanique 326, refroidisseurs 93, détendeur 71, turbines 126, rendu 171.

**Données.** rapports/phase5/tableau_1000_D.md (37 étapes, F21 à F24) ; données tracées : `figures/cascade_1000_D.csv`.

**Commande.** `python rapports/phase5_architectures.py puis python rapports/synthese.py`.

**Limites.** Exergie, pas énergie : la chaleur des refroidisseurs vaut 689 unités d'énergie mais 156 d'exergie ; le coussin initial de l'air (133) s'ajoute aux 1000 unités, d'où une somme des postes différente de 1000.

**Fichiers.** `cascade_1000_D.csv`, `cascade_1000_D.png`, `cascade_1000_D.svg`, `cascade_1000_D_affiche.png`, `cascade_1000_D_affiche.svg`.

## 4. `rendements_A_E`

**Ce que la figure montre.** Le rendement aller-retour des cinq architectures du banc de Dormoy au régime stable, avec et sans la chaleur externe au dénominateur, plus D par −20 °C.

**Comment la lire.** Deux barres par cas : si elles sont égales, aucune chaleur n'est achetée ; B en achète (chaudière), D et E la récupèrent dans le gravier.

**Chiffre clé.** A 4,3 % ; B 16,8 % sans, 13,9 % avec ; D 17,1 % ; D hiver 19,5 %.

**Données.** rapports/scenarios/dormoy_gravier.md (tableau des résultats) ; données tracées : `figures/rendements_A_E.csv`.

**Commande.** `python rapports/scenarios_dormoy_gravier.py puis python rapports/synthese.py`.

**Limites.** C est une hypothèse comptable (réserve d'huile parfaite) ; la turbine de A emprunte l'étage 3 de la DEPRAG ; D hiver gagne en rendement mais rejette l'air à -38 °C (cuves sous la cible).

**Fichiers.** `rendements_A_E.csv`, `rendements_A_E.png`, `rendements_A_E.svg`, `rendements_A_E_affiche.png`, `rendements_A_E_affiche.svg`.

## 5. `chaleur_restante_transport`

**Ce que la figure montre.** Part de la chaleur des cuves (au-dessus de l'ambiant) encore présente après 7 à 56 jours de transport à 20 °C, pour trois épaisseurs de laine minérale.

**Comment la lire.** Une courbe par épaisseur ; décroissance exponentielle, constante de temps τ = C/(U·A) calculée à la main dans le rapport.

**Chiffre clé.** 20 cm : 50 % à 14 jours, 25 % à 28, 7 % à 56 ; électricité 29,7 kWh à 56 jours contre 39,0 à 7.

**Données.** rapports/scenarios/transport.md (tableau 1) ; données tracées : `figures/chaleur_restante_transport.csv`.

**Commande.** `python rapports/scenarios_transport.py puis python rapports/synthese.py`.

**Limites.** Conductivité de la laine à 20 °C ; isolant plan ; pertes pendant la charge non retranchées ; fuites d'air nulles ici (balayées à part : 0,5 %/j coûtent 19 % de l'électricité à 28 jours).

**Fichiers.** `chaleur_restante_transport.csv`, `chaleur_restante_transport.png`, `chaleur_restante_transport.svg`, `chaleur_restante_transport_affiche.png`, `chaleur_restante_transport_affiche.svg`.

## 6. `effet_temperature`

**Ce que la figure montre.** Rendement aller-retour de D (deux cycles) pour six températures extérieures, l'air aspiré à la température extérieure ; température minimale de l'air rejeté par la turbine en étiquette.

**Comment la lire.** Le rendement monte quand il fait froid (air plus dense, compression moins chère) ; l'air rejeté descend sous 0 °C parce que les cuves n'atteignent plus les cibles de réchauffage.

**Chiffre clé.** 19,4 % à −20 °C contre 17,7 % à 20 °C ; air rejeté -38 °C à −20 °C.

**Données.** rapports/synthese/figures/effet_temperature.csv (simulé par synthese.py depuis scenarios/D_hiver.yaml, --modifier ambiance.T_amb) ; données tracées : `figures/effet_temperature.csv`.

**Commande.** `python rapports/synthese.py (sans --sans-simulation)`.

**Limites.** Deux cycles seulement (pas le régime stable, 4 cycles) ; air aspiré à la température extérieure (pas de conteneur) ; humidité relative 50 % partout.

**Fichiers.** `effet_temperature.csv`, `effet_temperature.png`, `effet_temperature.svg`, `effet_temperature_affiche.png`, `effet_temperature_affiche.svg`.

## 7. `tornade`

**Ce que la figure montre.** Rendement de D isolée quand chaque paramètre est mis à sa borne basse puis haute, les autres restant au nominal (17,2 %).

**Comment la lire.** Plus la barre est longue, plus le paramètre pèse ; la couleur dit quelle borne donne le rendement le plus haut.

**Chiffre clé.** rendement mécanique du compresseur ± 1,2 point, température ambiante 1,9 point d'étendue, pression maximale 1,6 point.

**Données.** rapports/phase10/analyse.md (section 3, rendement) ; données tracées : `figures/tornade.csv`.

**Commande.** `python -m caes analyser scenarios/analyse/D.yaml --sortie rapports/phase10 puis python rapports/synthese.py`.

**Limites.** Ignore les interactions (voir Sobol) ; les plages « choix de l'analyse » (pression, cuves, isolant, climat) ne viennent pas d'une publication.

**Fichiers.** `tornade.csv`, `tornade.png`, `tornade.svg`, `tornade_affiche.png`, `tornade_affiche.svg`.

## 8. `sobol`

**Ce que la figure montre.** Part de la variance du rendement due à chaque paramètre seul (S_1) et avec ses interactions (S_T), 384 simulations, intervalle de confiance à 95 % par bootstrap.

**Comment la lire.** Un S_T grand avec un S_1 petit : le paramètre n'agit qu'en combinaison avec d'autres (le volume des cuves avec la pression et l'attente).

**Chiffre clé.** S_T : rendement mécanique 0,39, volume des cuves 0,28, pression maximale 0,26.

**Données.** rapports/phase10/analyse.md (section 4, rendement) ; données tracées : `figures/sobol.csv`.

**Commande.** `python -m caes analyser scenarios/analyse/D.yaml --sortie rapports/phase10 puis python rapports/synthese.py`.

**Limites.** n = 32 échantillons de base : indices bruités (intervalles larges, un indice ressort au-dessus de 1 sur l'électricité livrée) ; l'humidité a un indice nul par construction (bilan sur l'air sec).

**Fichiers.** `sobol.csv`, `sobol.png`, `sobol.svg`, `sobol_affiche.png`, `sobol_affiche.svg`.

## 9. `pareto`

**Ce que la figure montre.** Chaque point est une configuration de D (pression maximale, volume des cuves, isolant) évaluée par NSGA-II ; les points orange sont les compromis que rien ne domine.

**Comment la lire.** Un point sous le front est dominé : une autre configuration livre autant avec moins de masse. Le D de départ (vert) est dominé.

**Chiffre clé.** front de 24.4 kWh / 2111 kg à 55.3 kWh / 3947 kg ; D de départ 40.5 kWh / 3699 kg.

**Données.** rapports/phase10/evaluations.csv (étape pareto) ; front recalculé par tri non dominé ; données tracées : `figures/pareto.csv`.

**Commande.** `python -m caes analyser scenarios/analyse/D.yaml --sortie rapports/phase10 puis python rapports/synthese.py`.

**Limites.** Masse = bouteilles (paroi mince calibrée) + gravier ; la pression bute sur sa borne (250 bar) ; à cuves réduites l'air rejeté descend à −38 °C (givre) : un troisième objectif manque.

**Fichiers.** `pareto.csv`, `pareto.png`, `pareto.svg`, `pareto_affiche.png`, `pareto_affiche.svg`.

## 10. `incertitude_modele_parametres`

**Ce que la figure montre.** Étendue de l'électricité de charge et de l'électricité livrée quand on change le modèle d'un composant (compresseur, refroidisseur, turbine, détente ; phase 7) et quand on tire les données du registre dans leurs plages (phase 10).

**Comment la lire.** Les barres orange viennent des rendements génériques de Tola et de Shi appliqués au banc de Dormoy ; les bleues des fourchettes publiées.

**Chiffre clé.** charge : modèles 21 % contre données 8 % ; livrée : modèles 16 % contre données 2 %.

**Données.** rapports/phase7/variantes.md (tableaux 1 et 2) ; rapports/phase10/analyse.md (section 5) ; données tracées : `figures/incertitude_modele_parametres.csv`.

**Commande.** `python rapports/phase7_variantes.py, python -m caes analyser ..., puis python rapports/synthese.py`.

**Limites.** Les bornes (isotherme, sans sécheur, adiabatique, Flügel) sont exclues : elles changent l'installation, pas seulement le modèle ; les deux incertitudes ne portent pas sur la même configuration (charge 1 → 190 bar contre D isolée).

**Fichiers.** `incertitude_modele_parametres.csv`, `incertitude_modele_parametres.png`, `incertitude_modele_parametres.svg`, `incertitude_modele_parametres_affiche.png`, `incertitude_modele_parametres_affiche.svg`.

## 11. `comparaison_technologies`

**Ce que la figure montre.** Masse nécessaire pour fournir 7,2 MWh sur 72 h (120 kW le jour, 60 kW la nuit) avec des modules d'air comprimé D, des batteries en conteneur ou des génératrices diesel avec leur carburant.

**Comment la lire.** Une barre par solution ; la masse de l'air comprimé compte les bouteilles et le gravier seulement (compresseurs et turbines exclus : le vrai chiffre est plus lourd).

**Chiffre clé.** 710 t d'air comprimé contre 76 t de batteries et 4.2 t de diesel ; électricité par tonne × 11 à gagner.

**Données.** rapports/scenarios/centre_urgence.md (tableaux 3 et 4) ; données tracées : `figures/comparaison_technologies.csv`.

**Commande.** `python rapports/scenarios_centre_urgence.py puis python rapports/synthese.py`.

**Limites.** Fiche Megapack de 2020 et fiche D100 GC de 2020 ; coûts en fourchettes (NREL 2023 pour 2030, Bazdar via Dormoy) ; profil de demande hypothétique.

**Fichiers.** `comparaison_technologies.csv`, `comparaison_technologies.png`, `comparaison_technologies.svg`, `comparaison_technologies_affiche.png`, `comparaison_technologies_affiche.svg`.
