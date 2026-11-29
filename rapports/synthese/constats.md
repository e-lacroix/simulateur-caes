# Constats chiffrés

*Généré par `python rapports/synthese.py`. Une fiche par question : chiffres clés, figure, preuve (fichier d'où vient le chiffre), niveau de confiance (validé sur mesure / validé sur simulation publiée / modèle non validé / dépend d'une hypothèse), ce qui pourrait le faire changer. Chaque chiffre recopié ici est contrôlé par `docs/chiffres_cles.yaml` (`python generer_tout.py --etapes verifier`). Toujours les deux rendements : sans chaleur externe (électricité seule) et avec (chaleur achetée au dénominateur). Les interprétations appartiennent à l'auteur.*

## 1. Le simulateur reproduit-il le banc de Dormoy ?

**Chiffres clés.**
- Charge 1 → 190 bar : 396 kWh mesurés, 386,2 simulés (-2,5 %) ; durée 10 h mesurées, 9,89 (-1,1 %) ; puissance 39 kW, 39,1 (0,2 %).
- Décharge 190 → 50 bar (8 bouteilles, sans turbine) : 38 min mesurées, 37,3 (-1,9 %), même chiffre avec le détendeur de Cheayb.
- Tableau de bord : 51 grandeurs, 30 reproduites (< 5 %), 20 écarts expliqués, 1 non expliqué.
- Cas de base de Dormoy (1 étage, sans réchauffage) : 16.93 kWh publiés, 14,3 simulés (-15,3 %), **non expliqué**.

**Figure.** `figures/validation_mesures` et `figures/ecarts_tableau_de_bord`

**Preuve.**
- `rapports/validation/tableau_de_bord.csv` (colonnes reference, simule, ecart_pct, verdict) et `tableau_de_bord.md` (section « explications »)
- `rapports/phase1/validation_charge.md`, `rapports/phase2/validation_decharge.md`

**Confiance.** validé sur mesure pour la chaîne de charge et le couple réservoir + détendeur ; validé sur simulation publiée ou fiche de fabricant pour la turbine (aucune turbine sur le banc) ; le cas de base reste non expliqué.

**Ce qui pourrait le faire changer.**
- La température de l'air aspiré (52 °C) est déduite du débit mesuré : une mesure directe la confirmerait ou non.
- Les courbes de la figure 8 de Dormoy (rapports de pression) ne sont pas numérisées (`data/validation/dormoy/A_NUMERISER.md`).
- Le détail du calcul de turbine du cas de base n'est pas publié (courriel aux auteurs possible).

## 2. Où va l'énergie dans l'installation de Dormoy ?

**Chiffres clés.**
- Architecture D, 1000 unités d'exergie tirées du réseau : moteur et mécanique 326 ; refroidisseurs 93 ; air non refoulé 89 ; sécheur 82 ; stocké dans l'air 348.
- Décharge : détendeur 71 ; turbines et génératrices (trois étages) 112 ; cuves (restitution) 27 ; **électricité rendue 171**.
- Cas de base (A, 1 étage, détendeur 190 → 3 bar) : le détendeur détruit 234 unités sur 329 stockées (68 %), la turbine n'en reçoit presque plus (`rapports/phase3/exergie.md`).
- La chaleur des refroidisseurs vaut 689 unités d'énergie mais 156 d'exergie (chaleur tiède) : c'est pourquoi la récupérer rapporte moins que son énergie ne le laisse croire.

**Figure.** `figures/cascade_1000_D`

**Preuve.**
- `rapports/phase5/tableau_1000_D.md` (37 étapes) et `rapports/phase5/architectures.md` (section 2)
- `rapports/phase3/exergie.md` (cas de base et 3 étages)

**Confiance.** bilan d'exergie fermé à 0,2 % (résidus) sur des chaînes validées sur mesure (charge) ; la part du détendeur dépend de la consigne de 40 bar (fabricant).

**Ce qui pourrait le faire changer.**
- La pression glissante (phase 7) supprime le poste détendeur ; avec Flügel, la turbine DEPRAG sort de son point nominal.
- Un rendement mécanique du compresseur différent (plage 69–74 %) déplace le premier poste.

## 3. Que gagne-t-on à garder la chaleur de compression dans du gravier ?

**Chiffres clés.**
- A (sans réchauffage) : 4,3 % ; B (chaudière) : 16,8 % sans compter la chaleur, 13,9 % avec (51,2 kWh achetés) ; C (réserve idéale) : 16,8 % ; D (gravier direct) : 17,1 % ; E (gravier + boucle d'air) : 17,1 %, sans chaleur achetée.
- Électricité livrée par cycle : A 14,05 kWh, D 41,05 kWh ; chaleur rendue à l'air par les cuves de D : 51,4 kWh ; chaleur restante dans les cuves après la décharge : 48 kWh (coussin non utilisé).
- Dimensionnement (phase 5) : au-dessous du volume de base (1,25 m³ de gravier, 2 406 kg), les turbines reçoivent de l'air trop froid (k = 0,5 : 16,8 %, k = 0,25 : 14,5 %) ; au-dessus, rien ne change (k = 2 : 17,2 %).
- Le passage de 16,8 % (B) à 17,1 % (D) n'est pas un gain de rendement : c'est le même rendement sans acheter de chaleur ; le gain réel est 16,8 → 13,9 % évité.

**Figure.** `figures/rendements_A_E`

**Preuve.**
- `rapports/scenarios/dormoy_gravier.md` (tableau des résultats, régime stable)
- `rapports/phase5/architectures.md` (sections 1 et 3)

**Confiance.** compresseur, refroidisseurs et réservoir validés sur mesure ; turbine validée sur fiche de fabricant ; lit de gravier vérifié contre la solution exacte de Schumann et croisé avec Tola (0,1 à 4 %), pas encore validé sur une mesure (Cascetta, Barbour en attente).

**Ce qui pourrait le faire changer.**
- Une mesure sur un lit de gravier (PDF de Cascetta 2018 ou Barbour 2015 à déposer).
- La corrélation d'échange de Tola, non publiée (Wakao utilisée).
- Le rendement de la turbine hors point nominal (données DEPRAG manquantes).

## 4. Combien de temps la chaleur se conserve-t-elle ?

**Chiffres clés.**
- Sous 20 cm de laine minérale à 20 °C : 70 % de la chaleur des cuves après 7 jours, 50 % après 14, 25 % après 28, 7 % après 56.
- Électricité livrée à l'arrivée : 39,0 kWh à 7 jours, 29,7 kWh à 56 jours, contre 40,6 kWh sans transport : l'air comprimé ne perd rien, seul le réchauffage des turbines manque.
- Constante de temps calculée à la main : 26 jours pour une cuve de 2 m³ sous 20 cm (fiche Dormoy : ≈ 23 jours) ; 18 jours pour la cuve 3 du banc (0,7 m³).
- Isolant 10 cm : 9 % de chaleur restante à 28 jours ; 40 cm : 48 %. Cuves quatre fois plus grosses : 39 % au lieu de 25 % à 28 jours.
- Fuites d'air : 0,5 %/j pendant 28 jours → 26,4 kWh livrés au lieu de 32,5 ; 2 %/j → 11,7 kWh.
- Chaudière d'appoint : 39,3 kWh livrés quelle que soit la durée, pour 1,6 kWh (7 j) à 40,3 kWh (56 j) de chaleur externe.

**Figure.** `figures/chaleur_restante_transport`

**Preuve.**
- `rapports/scenarios/transport.md` (tableaux 1 à 6)

**Confiance.** modèle non validé sur mesure (pertes d'un isolant plan, F41, conductivité d'Ablaoui 2023 ; lit de gravier croisé avec Tola) ; le taux de fuite est une hypothèse.

**Ce qui pourrait le faire changer.**
- Une mesure de refroidissement d'une cuve isolée réelle.
- La conductivité de la laine à la température de la cuve (0,047 W/m·K à 100 °C contre 0,036 à 20 °C).
- Une mesure d'étanchéité des bouteilles.

## 5. Quel est l'effet de l'hiver québécois ?

**Chiffres clés.**
- D avec l'air aspiré dehors : 19,4 % à −20 °C, 18,7 % à 0 °C, 17,7 % à 20 °C, 17,1 % à 30 °C (deux cycles).
- Au régime stable : D hiver 19,5 % contre D 17,1 %, mais air rejeté à -38 °C (cuves sous la cible) contre 15 °C.
- Transport en hiver (profil autour de −20 °C, 20 cm) : même part de chaleur restante qu'à 20 °C (50 % à 14 jours), électricité 32,3 kWh à 28 jours, air rejeté −100 °C, givre dans les refroidisseurs du compresseur.
- Eau et givre (phase 9) : avec des séparateurs seuls, le réservoir condense 0,04 kg d'eau par cycle à −20 °C et 1,0 kg à 30 °C ; le détendeur de B givre en hiver (5 à 12 g par décharge) ; le sécheur reste nécessaire dans les douze climats testés.

**Figure.** `figures/effet_temperature`

**Preuve.**
- `rapports/synthese/figures/effet_temperature.csv` (simulé par `synthese.py`)
- `rapports/scenarios/dormoy_gravier.md` (ligne D hiver)
- `rapports/scenarios/transport.md` (tableau 2)
- `rapports/phase9/humidite.md` (sections 2 et 3)

**Confiance.** la chaîne de charge est validée sur mesure à 20 °C seulement ; aucune mesure par temps froid ; l'air humide est extrapolé au-delà de 10 MPa ; les profils météo sont des sinusoïdes hypothétiques.

**Ce qui pourrait le faire changer.**
- Un essai de charge en hiver.
- Des normales climatiques à la place des profils sinusoïdaux.
- Le comportement des refroidisseurs quand leur condensat gèle.

## 6. Quels paramètres comptent le plus ?

**Chiffres clés.**
- Indices de Sobol du rendement de D isolée (384 simulations) : rendement mécanique du compresseur S_T = 0,39 [0,22 ; 0,60], volume des cuves 0,28 (seul : 0,05), pression maximale 0,26, température ambiante 0,11, isolant 0,09.
- Un paramètre à la fois : rendement mécanique ± 1,2 point de rendement, hiver + 1,5 point, pression 120 → 250 bar − 1,6 point mais électricité livrée 20 → 55 kWh.
- Fourchettes du registre propagées : rendement 17,2 % ± 1,05 point (5–95 %), électricité consommée 223 à 253 kWh, électricité livrée 40.0 à 40.7 kWh ; la marge vient du rendement mécanique (Spearman +0,96).
- Humidité ambiante : indice nul par construction (bilan sur l'air sec) ; granulométrie du gravier et épaisseur d'isolant : presque rien sur le rendement.

**Figure.** `figures/tornade` et `figures/sobol`

**Preuve.**
- `rapports/phase10/analyse.md` (sections 3, 4, 5)
- `rapports/phase10/evaluations.csv`

**Confiance.** méthode standard (Saltelli, scipy) sur un modèle validé en partie ; n = 32 : intervalles larges ; les plages « choix de l'analyse » ne sont pas publiées.

**Ce qui pourrait le faire changer.**
- Doubler n (double la durée, 50 min → 100 min).
- Une plage publiée pour la pression, les cuves et l'isolant.
- Inclure le givre ou l'eau dans les sorties (l'humidité compterait alors).

## 7. Quels compromis entre rendement, masse et volume ?

**Chiffres clés.**
- Front de Pareto électricité livrée contre masse (bouteilles + gravier) : de 24.4 kWh pour 2111 kg à 55.3 kWh pour 3947 kg ; coude à 250 bar et cuves × 0,5 (50,8 kWh, 2 907 kg).
- La configuration D de départ (40,5 kWh, 3 699 kg) est dominée : les mêmes 40 kWh s'obtiennent avec 2 519 kg (193 bar, cuves × 0,5, isolant 23 cm).
- La pression est à sa borne haute (250 bar) sur 47 % du front et les cuves à leur borne basse sur 39 % : la plage limite le front.
- Revers : à cuves × 0,5, l'air rejeté descend à −38 °C (givre) ; un objectif ou une contrainte manque.
- Rendement contre volume des cuves (phase 5) : k = 0,5 à 2 ne change le rendement que de 16,8 à 17,2 % ; k = 0,25 le fait tomber à 14,5 %.

**Figure.** `figures/pareto`

**Preuve.**
- `rapports/phase10/analyse.md` (section 6) et `evaluations.csv` (étape pareto)
- `rapports/phase5/architectures.md` (section 3)

**Confiance.** front approché (16 × 12, graine 1, reproductible) ; masse par paroi mince calibrée sur les bouteilles de Dormoy (107 kg retrouvés à 3 %) ; coefficient de sécurité et pression de service en hypothèses.

**Ce qui pourrait le faire changer.**
- Élargir la plage de pression (300 bar, service des bouteilles).
- Ajouter la contrainte « air rejeté > 0 °C ».
- Compter compresseur, turbine et échangeurs dans la masse.

## 8. Est-ce compétitif ? (résultat négatif)

**Chiffres clés.**
- Centre d'urgence, 7,2 MWh sur 72 h : 192 modules d'air comprimé, 710 t, 1125 m³ de bouteilles, 47 MWh d'électricité pour charger ; contre 3 Megapack (76 t, 90 m³) ou 2 + 2.23 t de diesel (4.2 t, 2627 L de diesel sur 72 h).
- Électricité livrée par tonne : 10.6 kWh/t (module D) contre 121 (Megapack), facteur 11 ; par m³ : 6.7 contre 103, facteur 15 ; rendement 16,0 % contre 90 %.
- Coûts d'après les sources : 1.4 à 1.8 (réservoirs seuls, 200–250 $/kWh) ; batteries 1.8 à 2.9 (projection 2030, 245–403 $/kWh).
- Un module livre 39,3 kWh à 62 kW en 38 min ; 192 modules chargés d'avance demandent 47 MWh d'électricité.
- Les leviers connus (pression glissante, pression plus haute, cuves réduites, meilleur compresseur) ne donnent pas un facteur 11 : l'air comprimé hors sol n'est pas une solution de secours transportable à cette échelle.

**Figure.** `figures/comparaison_technologies`

**Preuve.**
- `rapports/scenarios/centre_urgence.md` (tableaux 1 à 4)

**Confiance.** modèle D validé en partie (charge sur mesure) ; fiches Megapack 2020 et D100 GC 2020 (fabricant) ; coûts : NREL 2023 (projection 2030, dollars de 2022) et Bazdar 2022 via Dormoy ; profil de demande hypothétique ; masse du module sans compresseur ni turbine.

**Ce qui pourrait le faire changer.**
- Un profil de demande mesuré (données ouvertes de bâtiment).
- Des fiches de fabricant récentes (Megapack 2025 chiffrée).
- Le cas fixe de longue durée ou la caverne, où l'air comprimé a son intérêt (constat 9).

## 9. Qu'est-ce qui change à grande échelle ?

**Chiffres clés.**
- Shi 2024 (100 MW, réservoir de 118 000 m³, 4 à 10 MPa) contre D (5,86 m³, 190 bar) : rendement 65,0 % contre 17,1 % ; électricité par m³ de réservoir 4,6 contre 7,0 kWh/m³ ; par tonne d'air 102,3 contre 53,9 kWh/t.
- Quatre choix de modèle expliquent l'écart, tous visibles dans le YAML : réservoir adiabatique (la chaleur de compression reste dans l'air) contre paroi qui refroidit ; pression glissante contre détendeur ; eau sous pression contre gravier ; 10 MPa contre 19 MPa.
- Tableau de bord sur Shi : compresseurs 1 à 3 à 0,1 %, turbines à 3 %, rendement 65,0 % contre 67,64 % publié ; durées et masse à −6 à −9 % (expliqués) ; prépublication non révisée, aucune mesure.
- Sécheur (phase 9) : à 190 bar, l'air humide est extrapolé ; avec des séparateurs seuls B rend 20,7 % contre 16,8 % avec le sécheur de Dormoy, mais condense 0,9 kg d'eau par cycle.

**Figure.** aucune figure dédiée (tableau dans `comparaisons.md`)

**Preuve.**
- `rapports/scenarios/grande_echelle.md`
- `rapports/validation/tableau_de_bord.csv` (jeu Shi)
- `rapports/phase9/humidite.md` (tableau 1)

**Confiance.** croisement avec une simulation publiée non révisée ; aucune mesure à cette échelle.

**Ce qui pourrait le faire changer.**
- Une mesure sur une centrale A-CAES (aucune publiée avec données ouvertes).
- Le modèle thermique de la caverne (Tola ne le décrit pas).
