# Limites

*Généré par `python rapports/synthese.py`. Trois listes : les données, les modèles (domaine de validité et avertissements rencontrés), les hypothèses qui pèsent, classées par leur influence sur le rendement (phase 10).*

## 1. Limites des données

- Un seul banc mesuré : Dormoy 2024, deux essais (charge 1 → 190 bar ; décharge 190 → 50 bar sans turbine), cinq grandeurs ; courbes brutes non partagées (figures à numériser, `data/validation/dormoy/A_NUMERISER.md`).
- Aucune turbine mesurée : la DEPRAG n'est connue que par sa fiche (tableau 9, point nominal) ; rendement hors point nominal inconnu (Flügel avec des coefficients de grosses turbines).
- Jeux en attente : Castellani 2018 (micro-CAES mesuré), Cascetta 2018 et Barbour 2015 (lits de roches mesurés) : PDF en accès libre refusés aux robots, à déposer ; Luo (validation de Zhang S. à 90 L) introuvable ; Venkataramani 2018 non accessible légalement.
- Shi 2024 est une prépublication non révisée (SSRN) et ses chiffres ne sont pas tous cohérents (figure 7 contre tableau 4) ; Tola 2022 ne publie ni sa corrélation d'échange ni son modèle de caverne.
- Fiches de fabricant anciennes : Megapack rev. 2.1 (2020), Cat D100 GC (2020) ; coûts NREL en dollars de 2022 (projection 2030) ; coût CAES = réservoirs seuls (Bazdar 2022 via Dormoy).
- Les plages des analyses (pression, cuves, isolant, climat) sont des choix, pas des publications ; les profils météo et de demande sont des hypothèses.
- Registre : 377 paramètres, dont 23 au niveau hypothèse et 14 calibrés ; 89 orphelins (`docs/registre.md`).

## 2. Limites des modèles

État de chaque modèle (`docs/suivi-modeles.md`) :

| Composant | Modèle | État | Scénarios | Lignes de validation | Tests |
|---|---|---|---|---|---|
| `compresseur` | `polytropique_dormoy` | validé sur mesure | 25 (7) | 5 (4) | 12 |
| `compresseur` | `isentropique` | validé sur simulation publiée | 3 (2) | 8 (4) | 4 |
| `compresseur` | `polytropique_rendement` | validé sur simulation publiée | 2 (1) | 6 (4) | 3 |
| `compresseur` | `isotherme` | testé, non validé (réglage idéal) | 1 (1) | 0 (0) | 2 |
| `refroidisseur` | `efficacite` | validé sur mesure | 27 (9) | 7 (5) | 13 |
| `refroidisseur` | `pincement` | validé sur simulation publiée | 4 (2) | 7 (4) | 4 |
| `secheur` | `perte_debit` | validé sur mesure | 26 (10) | 2 (1) | 12 |
| `secheur` | `aucun` | testé, non validé (réglage idéal) | 3 (1) | 0 (0) | 3 |
| `secheur` | `separateur` | testé, non validé | 4 (0) | 0 (0) | 1 |
| `perte_debit` | `fraction` | validé sur mesure | 29 (11) | 2 (1) | 12 |
| `reservoir_air` | `K_global` | validé sur mesure | 13 (6) | 8 (5) | 10 |
| `reservoir_air` | `paroi` | validé sur mesure | 28 (10) | 4 (3) | 10 |
| `reservoir_air` | `adiabatique` | validé sur simulation publiée | 2 (1) | 4 (1) | 3 |
| `stockage_chaleur` | `gravier` | validé sur simulation publiée | 8 (2) | 3 (3) | 7 |
| `stockage_chaleur` | `huile_ideale` | testé, non validé (réglage idéal) | 1 (0) | 0 (0) | 4 |
| `stockage_chaleur` | `source_externe` | validé sur simulation publiée (réglage idéal) | 15 (6) | 2 (1) | 9 |
| `stockage_chaleur` | `huile_deux_reservoirs` | testé, non validé | 1 (1) | 0 (0) | 2 |
| `stockage_chaleur` | `eau_sous_pression` | validé sur simulation publiée | 2 (1) | 2 (1) | 3 |
| `detente` | `isenthalpique` | validé sur mesure | 24 (6) | 7 (3) | 10 |
| `detente` | `cheayb` | validé sur mesure | 1 (1) | 1 (1) | 3 |
| `detente` | `isotherme` | testé, non validé (réglage idéal) | 1 (1) | 0 (0) | 2 |
| `detente` | `pression_glissante` | validé sur simulation publiée | 6 (2) | 6 (1) | 3 |
| `turbine` | `polytropique_deprag` | validé sur simulation publiée | 23 (6) | 11 (7) | 11 |
| `turbine` | `isentropique` | validé sur simulation publiée | 3 (2) | 6 (4) | 4 |
| `turbine` | `polytropique_rendement` | validé sur simulation publiée | 4 (1) | 6 (0) | 3 |
| `turbine` | `flugel` | testé, non validé | 1 (1) | 0 (0) | 1 |
| `attente` | `pertes_statiques` | testé, non validé | 18 (3) | 0 (0) | 8 |
| `attente` | `sans_pertes` | validé sur simulation publiée (réglage idéal) | 2 (1) | 1 (1) | 3 |

Ce qui manque :- **sans ligne de validation** : `secheur/separateur`, `stockage_chaleur/huile_deux_reservoirs`, `turbine/flugel`, `attente/pertes_statiques`

Avertissements de domaine rencontrés pendant les balayages de la phase 10 (662 simulations de D isolée, `rapports/phase10/analyse.md` section 7) :

| Avertissement | Simulations | Part | Au nominal ? |
|---|---|---|---|
| [refroidisseur_3] air entrant plus froid que l'ambiant (le gravier amont a gardé du froid de la décharge) : le modèle à efficacité le réchauffe ; le modèle à pincement le laisse tel quel | 662 | 100 % | oui |
| [refroidisseur_4] air humide au-delà de 10 MPa : teneur à saturation extrapolée (formulation RP-1485 valable jusqu'à 10 MPa) | 662 | 100 % | oui |
| [compresseur] air humide au-delà de 10 MPa : teneur à saturation extrapolée (formulation RP-1485 valable jusqu'à 10 MPa) | 662 | 100 % | oui |
| [cuve_3] en charge, condensation d'eau (air refroidi sous son point de rosée) | 661 | 100 % | oui |
| [cuve_3] en charge, givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 653 | 99 % | oui |
| [cuve_2] en charge, condensation d'eau (air refroidi sous son point de rosée) | 642 | 97 % | oui |
| [cuve_1] en charge, condensation d'eau (air refroidi sous son point de rosée) | 561 | 85 % | oui |
| [cuve_3] cuve trop froide pour atteindre la cible de 130 °C (pas d'appoint ; minimum suivi dans T_sortie_min_K) | 433 | 65 % | non |
| [cuve_2] cuve trop froide pour atteindre la cible de 90 °C (pas d'appoint ; minimum suivi dans T_sortie_min_K) | 371 | 56 % | non |
| [cuve_1] cuve trop froide pour atteindre la cible de 90 °C (pas d'appoint ; minimum suivi dans T_sortie_min_K) | 330 | 50 % | non |
| [refroidisseur_1] air entrant plus froid que l'ambiant (le gravier amont a gardé du froid de la décharge) : le modèle à efficacité le réchauffe ; le modèle à pincement le laisse tel quel | 300 | 45 % | non |
| [compresseur] refoulement au-dessus de la plage calibrée (190 bar) : lois en pression bloquées à la borne | 296 | 45 % | non |
| [turbine] étage 3 : air rejeté sous 0 °C : risque de givrage (humidité, phase 9) | 260 | 39 % | non |
| [turbine] étage 2 : air rejeté sous 0 °C : risque de givrage (humidité, phase 9) | 250 | 38 % | non |
| [cuve_1] en charge, givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 245 | 37 % | non |
| [refroidisseur_3] givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 204 | 31 % | non |
| [cuve_2] en charge, givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 186 | 28 % | non |
| [refroidisseur_1] givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 170 | 26 % | non |
| [refroidisseur_2] givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 151 | 23 % | non |
| [turbine] étage 1 : air rejeté sous 0 °C : risque de givrage (humidité, phase 9) | 125 | 19 % | non |
| [detendeur] à la sortie, givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 113 | 17 % | non |
| [refroidisseur_2] air entrant plus froid que l'ambiant (le gravier amont a gardé du froid de la décharge) : le modèle à efficacité le réchauffe ; le modèle à pincement le laisse tel quel | 100 | 15 % | non |
| [refroidisseur_4] givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 96 | 15 % | non |
| [reservoir] condensation d'eau dans le réservoir (air plus froid que son point de rosée sous pression) | 95 | 14 % | non |
| [turbine] étage 1 : givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 22 | 3 % | non |
| [turbine] étage 2 : givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 19 | 3 % | non |
| [turbine] étage 3 : givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 3 | 0 % | non |
| [cuve_2] en décharge, givre : de l'eau se dépose en glace (air sous 0 °C et sous son point de givre) | 1 | 0 % | non |

Avertissements des scénarios d'exemple (par rapport) : `rapports/scenarios/dormoy_gravier.md` (givre à la turbine de A ; cuves de D en charge sous 0 °C : condensation et givre dans le lit), `rapports/scenarios/transport.md` (hiver : givre dans les refroidisseurs, condensation dans le réservoir), `rapports/phase7/variantes.md` (colonne « avertissements » : air humide au-delà de 10 MPa partout, Flügel loin du point nominal, adiabatique sur un petit réservoir).

Domaines de validité (F·· de `docs/formules.md`) : Wakao Re 15–8500 ; Cheayb 25–150 bar ; air humide 10 Pa–10 MPa (extrapolé à 19 MPa) ; isolant plan (25 % d'erreur sur U pour 20 cm sur 0,6 m, sens prudent) ; eau sous pression plafonnée à l'ébullition ; paroi mince t/r < 0,1 ; équilibre instantané de l'eau (pas de cinétique de givrage).

## 3. Hypothèses qui pèsent (à mesurer en priorité)

Paramètres de niveau `hypothese` ou `calibration` du registre croisés avec la sensibilité du rendement de D isolée (indice total de Sobol, phase 10). « non balayé » : paramètre absent de l'analyse, influence inconnue.

| Paramètre | Niveau | Valeur | Paramètre d'analyse | S_T (rendement) | Effet connu ailleurs |
|---|---|---|---|---|---|
| `compresseur.loi_rendement_mecanique` | hypothese | linéaire en pression de refoulement, de  | Rendement mécanique du compresseur (facteur) | 0.39 | – |
| `compresseur.rendement_mecanique` | calibration | 69–74 % | Rendement mécanique du compresseur (facteur) | 0.39 | – |
| `ambiance.T_amb_essai_charge` | hypothese | 20 degC | Température ambiante | 0.11 | – |
| `refroidisseur.loi_efficacite_etage4` | hypothese | linéaire en pression de refoulement, de  | Efficacité des refroidisseurs (facteur) | 0.01 | – |
| `materiau.gravier_tola.conductivite` | hypothese | 2.5 W/mK | Diamètre des particules de gravier | 0.01 | – |
| `refroidisseur.efficacite_etage1` | calibration | 82 % | Efficacité des refroidisseurs (facteur) | 0.01 | – |
| `refroidisseur.efficacite_etage2` | calibration | 85 % | Efficacité des refroidisseurs (facteur) | 0.01 | – |
| `refroidisseur.efficacite_etage3` | calibration | 88 % | Efficacité des refroidisseurs (facteur) | 0.01 | – |
| `refroidisseur.efficacite_etage4` | calibration | 74–85 % | Efficacité des refroidisseurs (facteur) | 0.01 | – |
| `ambiance.humidite_relative_essai` | hypothese | 50 % | Humidité relative ambiante | 0.00 | – |
| `reservoir.fibre.conductivite` | hypothese | 0.6 W/mK | non balayé | – | – |
| `reservoir.fibre.cp` | hypothese | 900 J/kgK | non balayé | – | – |
| `reservoir.fibre.masse_volumique` | hypothese | 1400 kg/m3 | non balayé | – | – |
| `ambiance.p_amb_essai` | hypothese | 1.01325 bar | non balayé | – | – |
| `compresseur.loi_rapport_etage3` | hypothese | linéaire en pression de refoulement, de  | non balayé | – | phase 8 : chaleur > 130 °C −8 % |
| `essai_decharge.temperature_paroi_initiale` | hypothese | 55 degC | non balayé | – | phase 2 : reproduit le tableau 5 |
| `cas_base.temperature_initiale_decharge` | hypothese | 55 degC | non balayé | – | phase 2 : −15 % indépendant de T₀ |
| `secheur.point_de_rosee_sortie` | hypothese | -40 degC | non balayé | – | phase 9 : à −40 °C le sécheur protège partout ; purge 19 → 5 % : +2,9 points (B) |
| `separateur.efficacite` | hypothese | 0.98 - | non balayé | – | phase 9 : jamais suffisant seul |
| `secheur.appoint.efficacite` | hypothese | 0.95 - | non balayé | – | phase 9 : B 19,7 % au lieu de 16,8 % |
| `reservoir.pression_service` | hypothese | 300 bar | non balayé | – | phase 10 : calibration de la résistance spécifique |
| `reservoir.coefficient_securite` | hypothese | 2.25 - | non balayé | – | phase 10 : masse ∝ S |
| `reservoir.fuite_par_jour` | hypothese | 0.5 % | non balayé | – | phase 11 : 0,5 %/j → −19 % d'électricité à 28 jours |
| `centre_urgence.puissance_moyenne` | hypothese | 100 kW | non balayé | – | – |
| `centre_urgence.duree` | hypothese | 72 h | non balayé | – | – |
| `centre_urgence.facteur_jour` | hypothese | 1.2 - | non balayé | – | phase 11 : 192 modules (229 à demande constante) |
| `centre_urgence.facteur_nuit` | hypothese | 0.6 - | non balayé | – | idem |
| `meteo.amplitude_journaliere` | hypothese | 5 K | non balayé | – | phase 11 : pas d'effet visible sur la chaleur restante |
| `compresseur.indice_polytropique_etage1` | calibration | 1.35 - | non balayé | – | – |
| `compresseur.indice_polytropique_etage2` | calibration | 1.38 - | non balayé | – | – |
| `compresseur.indice_polytropique_etage3` | calibration | 1.44 - | non balayé | – | – |
| `compresseur.indice_polytropique_etage4` | calibration | 1.52 - | non balayé | – | – |
| `reservoir.K_global` | calibration | 8.8 W/m2K | non balayé | – | phase 1 : calibré sur la charge (13,9 → 8,8 W/m²K) |
| `reservoir.h_conv_ext` | calibration | 2.47 W/m2K | non balayé | – | phase 2 : idem |
| `reservoir.h_conv_int` | calibration | 25.42 W/m2K | non balayé | – | phase 2 : nécessaire pour la durée de l'essai de décharge (36 min sans) |
| `isolation.h_ext` | calibration | 2.5 W/m2K | non balayé | – | – |
| `reservoir.resistance_specifique_equivalente` | calibration | 385 kJ/kg | non balayé | – | phase 10 : masse des bouteilles retrouvée à 3 % |

Lecture : le rendement mécanique du compresseur (calibration 69–74 %, loi linéaire supposée) est l'hypothèse qui pèse le plus sur le rendement ; viennent ensuite la température ambiante de l'essai (hypothèse 20 °C) et les efficacités des refroidisseurs. Les hypothèses de la phase 9 (sécheur, séparateur) ne touchent pas le rendement mais décident de l'eau et du givre ; celles du centre d'urgence décident du nombre de modules.
