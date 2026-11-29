# Comparaisons

*Généré par `python rapports/synthese.py` ; les CSV correspondants sont à côté. Deux rendements partout.*

## 1. Architectures A à E (régime stable, dernier cycle)

| Cas | Architecture | Électricité consommée (kWh) | Électricité livrée (kWh) | Chaleur des cuves → air (kWh) | Chaleur externe (kWh) | Rendement sans chaleur externe | Rendement avec chaleur externe | Masse bouteilles + gravier (kg) | Volume réservoir + cuves (m³) | Air rejeté min (°C) |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 1 étage, sans réchauffage (cas de base de Dormoy) | 324.5 | 14.05 | 0.0 | 0.0 | 4.3 % | 4.3 % | 1293 | 5.86 | -74 |
| B | 3 étages réchauffés par une source externe comptée | 243.2 | 40.96 | 0.0 | 51.2 | 16.8 % | 13.9 % | 1293 | 5.86 | 15 |
| C | 3 étages, réserve d'huile idéale (hypothèse comptable de Dormoy) | 243.2 | 40.96 | 51.2 | 0.0 | 16.8 % | 16.8 % | 1293 | 5.86 | 15 |
| D | 3 étages, cuves de gravier traversées par l'air comprimé (cas C de Tola) | 239.5 | 41.05 | 51.4 | 0.0 | 17.1 % | 17.1 % | 3699 | 7.11 | 15 |
| E | 3 étages, cuves de gravier et boucle d'air à pression atmosphérique | 239.4 | 41.01 | 51.2 | 0.0 | 17.1 % | 17.1 % | 3699 | 7.11 | 2 |
| D hiver | D par −20 °C, air aspiré à la température extérieure | 231.9 | 45.32 | 61.3 | 0.0 | 19.5 % | 19.5 % | 3699 | 7.11 | -38 |

Masse : bouteilles par paroi mince (F44, 190 bar, 1293 kg) et gravier des cuves (2406 kg pour 1,25 m³) ; compresseur, turbines, échangeurs non comptés. Avertissements par cas : `rapports/scenarios/dormoy_gravier.md`.

## 2. Choix de modèle : l'incertitude due au modèle

Chaque ligne change un seul composant par rapport à la référence de Dormoy (phase 7). Pour les cycles, l'écart est en points de rendement. À lire à côté de l'incertitude due aux données (phase 10 : ± 1,05 point de rendement, ± 15 kWh de charge).

| Étape | Scénario | Modèle changé | Électricité (kWh) | Écart à la référence |
|---|---|---|---|---|
| charge 1 → 190 bar | `dormoy_charge_1_190_aspiration_chaude.yaml` | référence (Dormoy) | 386.2 | +0.0 % |
| charge 1 → 190 bar | `charge_compresseur_isentropique.yaml` | compresseur isentropique η_s = 0,86 (Shi) | 445.3 | +15.3 % |
| charge 1 → 190 bar | `charge_compresseur_polytropique_rendement.yaml` | compresseur polytropique η_p = 0,88 (Tola) | 465.0 | +20.4 % |
| charge 1 → 190 bar | `charge_compresseur_isotherme.yaml` | compresseur isotherme (borne, Baniamerian) | 303.5 | -21.4 % |
| charge 1 → 190 bar | `charge_refroidisseur_pincement.yaml` | refroidisseurs à pincement 20 K (Tola) | 382.1 | -1.1 % |
| charge 1 → 190 bar | `charge_refroidisseur_perte_de_charge.yaml` | isentropique + pincement 10 K + Δp 0,04 MPa (Shi) | 448.3 | +16.1 % |
| charge 1 → 190 bar | `charge_secheur_aucun.yaml` | sans sécheur | 310.4 | -19.6 % |
| charge 1 → 190 bar | `charge_reservoir_adiabatique.yaml` | réservoir adiabatique + 0,2 MPa (Shi) | 251.6 | -34.9 % |
| décharge 190 → 55 bar | `dormoy_decharge_3etages.yaml` | référence (DEPRAG, détendeur) | 39.0 | +0.0 % |
| décharge 190 → 55 bar | `decharge_turbine_isentropique.yaml` | turbine isentropique η_s = 0,90 (Shi) | 33.1 | -15.2 % |
| décharge 190 → 55 bar | `decharge_turbine_polytropique_rendement.yaml` | turbine polytropique η_p = 0,86 (Tola) | 32.8 | -16.0 % |
| décharge 190 → 55 bar | `decharge_pression_glissante.yaml` | pression glissante, η_s constant (Shi) | 39.0 | -0.2 % |
| décharge 190 → 55 bar | `decharge_flugel.yaml` | pression glissante + Flügel (Zhang S.) | 41.0 | +5.1 % |
| cycles (stockage de chaleur, attente) | `D.yaml` | gravier direct, attente 1 h sans pertes (phase 5) | 41.0 | +0.0 pt |
| cycles (stockage de chaleur, attente) | `cycles_huile_deux_reservoirs.yaml` | huile à deux réservoirs (Tola, Wolf et Budt) | 41.0 | +0.1 pt |
| cycles (stockage de chaleur, attente) | `cycles_eau_sous_pression.yaml` | eau sous pression 18 bar (Shi) | 41.0 | +0.1 pt |
| cycles (stockage de chaleur, attente) | `cycles_attente_sans_pertes_14j.yaml` | gravier, 14 j sans pertes (borne) | 41.2 | +0.0 pt |
| cycles (stockage de chaleur, attente) | `cycles_gravier_isolant_14j.yaml` | gravier, 14 j, 20 cm de laine minérale | 37.4 | -1.0 pt |

## 3. Nos chiffres face à la littérature

### Le banc de Dormoy, mesures

| Grandeur | Composant ou chaîne | Publié | Simulé | Écart | Verdict | Explication |
|---|---|---|---|---|---|---|
| énergie électrique 1 → 190 bar | chaîne de charge (compresseur, refroidisseurs, sécheur, réservoir) | 396 kWh | 386.2 | -2.5 % | reproduit | – |
| durée 1 → 190 bar | chaîne de charge | 10 h | 9.886 | -1.1 % | reproduit | – |
| puissance moyenne | chaîne de charge | 39 kW | 39.07 | +0.2 % | reproduit | – |
| durée 190 → 50 bar (2,56 m³, 0,148 kg/s) | réservoir (paroi) + détendeur isenthalpique | 38 min | 37.27 | -1.9 % | reproduit | – |
| durée 190 → 50 bar | réservoir (paroi) + détendeur de Cheayb | 38 min | 37.27 | -1.9 % | reproduit | – |

### Le banc de Dormoy, simulations et fiche DEPRAG

| Grandeur | Composant ou chaîne | Publié | Simulé | Écart | Verdict | Explication |
|---|---|---|---|---|---|---|
| durée 55 → 190 bar | chaîne de charge | 6.8 h | 6.858 | +0.9 % | reproduit | – |
| chaleur rejetée 55 → 190 bar | refroidisseurs (efficacité) | 189.2 kWh | 191.6 | +1.3 % | reproduit | – |
| chaleur rejetée au-dessus de 130 °C | refroidisseurs (efficacité) | 72.2 kWh | 66.36 | -8.1 % | écart expliqué | chaleur_sup130 |
| température de sortie | turbine DEPRAG, étage 1 | 59.2 °C | 60.59 | +2.4 % | reproduit | – |
| puissance électrique | turbine DEPRAG, étage 1 | 20 kW | 20.22 | +1.1 % | reproduit | – |
| température de sortie | turbine DEPRAG, étage 2 | 20.7 °C | 20.64 | -0.3 % | reproduit | – |
| puissance électrique | turbine DEPRAG, étage 2 | 20.1 kW | 20.11 | +0.0 % | reproduit | – |
| température de sortie | turbine DEPRAG, étage 3 | 16 °C | 14.54 | -9.1 % | reproduit | – |
| puissance électrique | turbine DEPRAG, étage 3 | 21.8 kW | 22.02 | +1.0 % | reproduit | – |
| chaleur de réchauffage (tableau 5 : 46,2 kWh) | réchauffage à 3 étages | 46.2 kWh | 44.57 | -3.5 % | reproduit | – |
| durée 190 → 55 bar | décharge à 3 étages | 40 min | 37.57 | -6.1 % | écart expliqué | trois_etages |
| énergie produite (16 % de 290 kWh) | décharge à 3 étages | 46.4 kWh | 39.04 | -15.9 % | écart expliqué | trois_etages |
| rendement aller-retour sans compter la chaleur | cycle à 3 étages | 16 % | 14.13 | -11.7 % | écart expliqué | trois_etages |
| énergie produite (cas de base) | décharge à 1 étage sans réchauffage | 16.93 kWh | 14.35 | -15.3 % | non expliqué | cas_base |
| rendement aller-retour (fig. 16) | cycle à 1 étage réchauffé à 90 °C | 5.5 % | 5.376 | -2.2 % | reproduit | – |

### Cuves de gravier et centrale de Tola

| Grandeur | Composant ou chaîne | Publié | Simulé | Écart | Verdict | Explication |
|---|---|---|---|---|---|---|
| chaleur rendue par cycle stable (tableau 8) | lit de gravier (Schumann), cuve TES-LP | 9.6 MWh | 9.45 | -1.6 % | reproduit | – |
| chaleur rendue par cycle stable (tableau 8) | lit de gravier (Schumann), cuve TES-IP | 9.54 MWh | 9.516 | -0.2 % | reproduit | – |
| chaleur rendue par cycle stable (tableau 8) | lit de gravier (Schumann), cuve TES-HP | 9.54 MWh | 9.719 | +1.9 % | reproduit | – |
| puissance mécanique moyenne (tableau 7) | compresseur polytropique (0,88) + pincement 20 K, étage CLP | 1980 kW | 1933 | -2.4 % | reproduit | – |
| puissance mécanique moyenne (tableau 7) | compresseur polytropique (0,88) + pincement 20 K, étage CIP | 1730 kW | 1684 | -2.6 % | reproduit | – |
| puissance mécanique moyenne (tableau 7) | compresseur polytropique (0,88) + pincement 20 K, étage CHP | 1720 kW | 1683 | -2.1 % | reproduit | – |
| énergie mécanique sur la charge (tableau 7) | compresseur CVHP (6,4 → 10 MPa) et caverne | 7.16 MWh | 8.328 | +16.3 % | écart expliqué | tola_cave |
| énergie mécanique totale (tableau 7) | chaîne de compression | 39.76 MWh | 40.13 | +0.9 % | reproduit | – |
| pression en fin de charge de 6 h | caverne (quasi isotherme) | 100 bar | 97.82 | -2.2 % | reproduit | – |
| énergie mécanique produite sur 3 h (tableau 9) | turbines polytropiques (0,86) en pression glissante, cas A | 23.92 MWh | 27.71 | +15.8 % | écart expliqué | tola_turbines |
| puissance mécanique maximale (début de décharge, tableau 9) | turbines, cas A | 8300 kW | 9616 | +15.8 % | écart expliqué | tola_turbines |
| énergie mécanique produite sur 3 h (tableau 9) | turbines polytropiques (0,86) en pression glissante, cas B | 26.82 MWh | 29.01 | +8.2 % | écart expliqué | tola_turbines |
| puissance mécanique maximale (début de décharge, tableau 9) | turbines, cas B | 9500 kW | 1.007e+04 | +6.0 % | écart expliqué | tola_turbines |
| énergie mécanique produite sur 3 h (tableau 9) | turbines polytropiques (0,86) en pression glissante, cas C | 28.48 MWh | 30.32 | +6.5 % | écart expliqué | tola_turbines |
| puissance mécanique maximale (début de décharge, tableau 9) | turbines, cas C | 10000 kW | 1.052e+04 | +5.2 % | écart expliqué | tola_turbines |
| rendement aller-retour (tableau 10, 0,97 des deux côtés) | cycle complet, cas C | 67.4 % | 71.08 | +5.5 % | écart expliqué | tola_turbines |

### Centrale de 100 MW de Shi

| Grandeur | Composant ou chaîne | Publié | Simulé | Écart | Verdict | Explication |
|---|---|---|---|---|---|---|
| rendement aller-retour | cycle complet | 67.64 % | 65 | -3.9 % | reproduit | – |
| énergie consommée par cycle | chaîne de charge (isentropique 0,86, eau sous pression, réservoir adiabatique) | 887.05 MWh | 838.9 | -5.4 % | écart expliqué | shi_eau |
| durée de charge 4 → 10 MPa | chaîne de charge | 8 h | 7.467 | -6.7 % | écart expliqué | shi_cycle |
| énergie produite par cycle | chaîne de décharge (pression glissante, isentropique 0,90) | 600 MWh | 545.3 | -9.1 % | écart expliqué | shi_cycle |
| durée de décharge 10 → 4 MPa | chaîne de décharge | 6 h | 5.633 | -6.1 % | écart expliqué | shi_cycle |
| masse d'air stockée par cycle | réservoir adiabatique de 1,18 × 10⁵ m³ | 5712.5 t | 5332 | -6.7 % | écart expliqué | shi_cycle |
| puissance électrique à 7 MPa | compresseur 1 (isentropique 0,86) | 36230 kW | 3.622e+04 | -0.0 % | reproduit | – |
| puissance électrique à 7 MPa | compresseur 2 (isentropique 0,86) | 33140 kW | 3.315e+04 | +0.0 % | reproduit | – |
| puissance électrique à 7 MPa | compresseur 3 (isentropique 0,86) | 33150 kW | 3.315e+04 | -0.0 % | reproduit | – |
| puissance électrique à 7 MPa | compresseur 4 (isentropique 0,86) | 10270 kW | 9522 | -7.3 % | écart expliqué | shi_comp4 |
| puissance électrique à 7 MPa | turbine 1 (isentropique 0,90) | 20440 kW | 2.043e+04 | -0.0 % | reproduit | – |
| puissance électrique à 7 MPa | turbine 2 (isentropique 0,90) | 39800 kW | 3.958e+04 | -0.6 % | reproduit | – |
| puissance électrique à 7 MPa | turbine 3 (isentropique 0,90) | 39770 kW | 3.853e+04 | -3.1 % | reproduit | – |
| durée de fonctionnement par charge | compresseur 4 (étage libre) | 7.04 h | 7.467 | +6.1 % | écart expliqué | shi_comp4 |
| chaleur stockée par charge (4193,7 t de 30 à 190 °C) | stockage d'eau sous pression | 780.96 MWh | 725.5 | -7.1 % | écart expliqué | shi_eau |

Les paragraphes d'explication sont dans `rapports/validation/tableau_de_bord.md` (clé entre parenthèses) et repris dans `ecarts-litterature.md`.

## 4. Autres technologies (centre d'urgence, 7,2 MWh sur 72 h)

| Solution | Unités | Énergie disponible (MWh) | Masse (t) | Volume ou emprise (m³) | Consommable | Coût d'après les sources | Source (année) |
|---|---|---|---|---|---|---|---|
| Modules d'air comprimé (D isolée, 190 bar) | 192 modules | 7.5 | 710.0 | 1125 | 47 MWh d'électricité pour charger | 1.4 à 1.8 (réservoirs seuls, 200–250 $/kWh) | Dormoy tableau 1 (Bazdar 2022) |
| Batteries lithium-ion en conteneur (Megapack 4 h, 2020) | 3 | 9.2 | 76.0 | 90 | 8.0 MWh d'électricité pour charger | 1.8 à 2.9 (projection 2030, 245–403 $/kWh) | Tesla 2020, NREL 2023 |
| Génératrices diesel Cat D100 GC (100 kW) + carburant | 2 + 2.23 t de diesel | nan | 4.2 | 3 | 2627 L de diesel sur 72 h | non chiffré | Caterpillar 2020 |

| Indicateur | Module D | Megapack | Rapport |
|---|---|---|---|
| Électricité livrée par tonne (kWh/t) | 10.6 | 121 | × 11 |
| Électricité livrée par m³ (kWh/m³) | 6.7 | 103 | × 15 |
| Rendement aller-retour | 16 | 90 | × 5.6 |

Limites des sources : fiche Megapack rev. 2.1 (2020, les fiches 2025 sont chiffrées) ; fiche Cat D100 GC (2020) ; coûts NREL 2023 en dollars de 2022 pour 2030 ; coût CAES = réservoirs seuls (Dormoy d'après Bazdar 2022) ; profil de demande hypothétique.
