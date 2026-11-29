# Suivi des modèles de la bibliothèque

*Généré par `python docs/generer_suivi_modeles.py` (ne pas éditer à la main) depuis le code (`caes/composants/`), le registre, les scénarios, les tests et le tableau de bord de validation. Pour chaque type de composant et chaque modèle : ce qu'il fait, ce qu'il demande, qui l'alimente, qui l'utilise, qui le teste, ce qui le valide, et son **état**, le plus haut niveau atteint parmi : validé sur mesure, validé sur simulation publiée, testé non validé, non testé. Le registre lisible est dans `registre.md`.*

Les modèles marqués « réglage idéal » désactivent une fonction ou décrivent un cas parfait (`aucun`, `sans_pertes`, `source_externe`, `huile_ideale`, `isotherme`) : ce ne sont pas des équipements, et on ne les valide pas.

## Tableau récapitulatif

| Composant | Modèle | État | Scénarios (dont variantes) | Lignes de validation (reproduites) | Tests | Fiches |
|---|---|---|---|---|---|---|
| `compresseur` | `polytropique_dormoy` | validé sur mesure | 25 (7) | 5 (4) | 12 | F04, F08 |
| `compresseur` | `isentropique` | validé sur simulation publiée | 3 (2) | 8 (4) | 4 | F34 |
| `compresseur` | `polytropique_rendement` | validé sur simulation publiée | 2 (1) | 6 (4) | 3 | F35 |
| `compresseur` | `isotherme` | testé, non validé (réglage idéal) | 1 (1) | 0 (0) | 2 | F36 |
| `refroidisseur` | `efficacite` | validé sur mesure | 27 (9) | 7 (5) | 13 | F07, F09 |
| `refroidisseur` | `pincement` | validé sur simulation publiée | 4 (2) | 7 (4) | 4 | F32, F37 |
| `secheur` | `perte_debit` | validé sur mesure | 26 (10) | 2 (1) | 12 | F10, F43 |
| `secheur` | `aucun` | testé, non validé (réglage idéal) | 3 (1) | 0 (0) | 3 | F10, F13, F43 |
| `secheur` | `separateur` | testé, non validé | 4 (0) | 0 (0) | 1 | F43 |
| `perte_debit` | `fraction` | validé sur mesure | 29 (11) | 2 (1) | 12 | F13 |
| `reservoir_air` | `K_global` | validé sur mesure | 13 (6) | 8 (5) | 10 | F11, F12, F38 |
| `reservoir_air` | `paroi` | validé sur mesure | 28 (10) | 4 (3) | 10 | F11, F12, F38 |
| `reservoir_air` | `adiabatique` | validé sur simulation publiée | 2 (1) | 4 (1) | 3 | F11, F12, F38 |
| `stockage_chaleur` | `gravier` | validé sur simulation publiée | 8 (2) | 3 (3) | 7 | F19, F30, F31, F40, F41 |
| `stockage_chaleur` | `huile_ideale` | testé, non validé (réglage idéal) | 1 (0) | 0 (0) | 4 | F19, F30, F31, F40, F41 |
| `stockage_chaleur` | `source_externe` | validé sur simulation publiée (réglage idéal) | 15 (6) | 2 (1) | 9 | F19, F30, F31, F40, F41 |
| `stockage_chaleur` | `huile_deux_reservoirs` | testé, non validé | 1 (1) | 0 (0) | 2 | F40 |
| `stockage_chaleur` | `eau_sous_pression` | validé sur simulation publiée | 2 (1) | 2 (1) | 3 | F19, F40, F41 |
| `detente` | `isenthalpique` | validé sur mesure | 24 (6) | 7 (3) | 10 | F15 |
| `detente` | `cheayb` | validé sur mesure | 1 (1) | 1 (1) | 3 | F16 |
| `detente` | `isotherme` | testé, non validé (réglage idéal) | 1 (1) | 0 (0) | 2 | F15, F16, F39 |
| `detente` | `pression_glissante` | validé sur simulation publiée | 6 (2) | 6 (1) | 3 | F39 |
| `turbine` | `polytropique_deprag` | validé sur simulation publiée | 23 (6) | 11 (7) | 11 | F17, F18 |
| `turbine` | `isentropique` | validé sur simulation publiée | 3 (2) | 6 (4) | 4 | F34 |
| `turbine` | `polytropique_rendement` | validé sur simulation publiée | 4 (1) | 6 (0) | 3 | F35 |
| `turbine` | `flugel` | testé, non validé | 1 (1) | 0 (0) | 1 | F39 |
| `attente` | `pertes_statiques` | testé, non validé | 18 (3) | 0 (0) | 8 | F12, F29, F41 |
| `attente` | `sans_pertes` | validé sur simulation publiée (réglage idéal) | 2 (1) | 1 (1) | 3 | F12, F29, F41 |

## Ce qui manque

- **sans ligne de validation** : `secheur/separateur`, `stockage_chaleur/huile_deux_reservoirs`, `turbine/flugel`, `attente/pertes_statiques`

## Fiches par composant

### `compresseur` / `polytropique_dormoy`

**État : validé sur mesure**.

**Ce que fait le modèle.** (phase 1, formules.md#F04 à #F08) : chaque étage suit p·vⁿ = constante ; rapports fixes des premiers étages, avant-dernier linéaire en pression de refoulement, dernier prend le reste ; rendement mécanique calibré linéaire en pression.

**Fichier et fiches.** `caes/composants/compresseur/__init__.py` ; fiches `formules.md#F04`, `formules.md#F08`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages (au moins un ; deux pour polytropique_dormoy) |
| `rendement_electrique` | oui | - | rendement du moteur électrique |
| `debit_volumique_aspire` | non | m3/s | débit volumique aspiré (ou débit massique) |
| `debit_massique_aspire` | non | kg/s | débit massique aspiré imposé |
| `pression_refoulement_min` | oui | Pa | pression de refoulement minimale (soupape) |
| `pression_refoulement_max` | oui | Pa | pression de refoulement maximale calibrée |
| `rendement_mecanique_min` | oui | - | rendement mécanique à la pression minimale (loi linéaire) |
| `rendement_mecanique_max` | oui | - | rendement mécanique à la pression maximale |
| `etages.indice_polytropique` | oui | - | indice polytropique de l'étage (F04) |
| `etages.rapport_pression` | non | - | rapport de pression fixe de l'étage |
| `etages.rapport_pression_min` | non | - | rapport minimal de l'avant-dernier étage (loi linéaire) |
| `etages.rapport_pression_max` | non | - | rapport maximal de l'avant-dernier étage |

**Machines du registre qui peuvent l'alimenter.** Compresseur Sauer WP4351 Basic, 4 étages à pistons (banc de Dormoy, ÉTS); Compresseurs CLP, CIP, CHP, CVHP (centrale LTA-CAES de Tola, 10 MW); Compresseurs 1 à 4 (centrale A-CAES de Shi, 100 MW)

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `dormoy_charge_1_190.yaml`, `dormoy_charge_1_190_aspiration_chaude.yaml`, `dormoy_charge_55_190.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/charge_refroidisseur_pincement.yaml`, `variantes/charge_reservoir_adiabatique.yaml`, `variantes/charge_secheur_aucun.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_scenario.py`, `test_systeme_charge.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | énergie électrique 1 → 190 bar | 396 | 386.2 kWh | -2.5 % | reproduit |
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | durée 1 → 190 bar | 10 | 9.886 h | -1.1 % | reproduit |
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | puissance moyenne | 39 | 39.07 kW | +0.2 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | durée 55 → 190 bar | 6.8 | 6.858 h | +0.9 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : température de sortie visée sous la température d'entrée ; rapport 1 (étage inactif)
- étage … : température visée inatteignable avec le rapport restant ; rapport maximal appliqué
- étage … : pression déjà atteinte en amont, étage inactif (rapport 1)
- refoulement au-dessus de la plage calibrée (… bar) : lois en pression bloquées à la borne

### `compresseur` / `isentropique`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Shi 2024, #F34) : rendement isentropique constant, compression adiabatique.

**Fichier et fiches.** `caes/composants/compresseur/__init__.py`, `caes/composants/compresseur/rendement.py` ; fiches `formules.md#F34`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages (au moins un ; deux pour polytropique_dormoy) |
| `rendement_electrique` | oui | - | rendement du moteur électrique |
| `debit_volumique_aspire` | non | m3/s | débit volumique aspiré (ou débit massique) |
| `debit_massique_aspire` | non | kg/s | débit massique aspiré imposé |
| `rendement_mecanique` | oui | - | rendement mécanique constant |
| `pression_refoulement_min` | non | Pa | pression de refoulement minimale (défaut 0) |
| `rendement_isentropique` | oui | - | rendement isentropique commun aux étages |
| `etages.rapport_pression` | non | - | rapport de pression fixe de l'étage |
| `etages.T_sortie` | non | K | température de sortie visée de l'étage (le rapport en découle) |
| `etages.rendement_isentropique` | non | - | rendement propre à l'étage |

**Machines du registre qui peuvent l'alimenter.** Compresseur Sauer WP4351 Basic, 4 étages à pistons (banc de Dormoy, ÉTS); Compresseurs CLP, CIP, CHP, CVHP (centrale LTA-CAES de Tola, 10 MW); Compresseurs 1 à 4 (centrale A-CAES de Shi, 100 MW)

**Scénarios qui l'utilisent.** `validation/shi_100MW.yaml`, `variantes/charge_compresseur_isentropique.yaml`, `variantes/charge_refroidisseur_perte_de_charge.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_humidite.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | rendement aller-retour | 67.64 | 65 % | -3.9 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | énergie consommée par cycle | 887.05 | 838.9 MWh | -5.4 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | durée de charge 4 → 10 MPa | 8 | 7.467 h | -6.7 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | puissance électrique à 7 MPa | 36230 | 3.622e+04 kW | -0.0 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | puissance électrique à 7 MPa | 33140 | 3.315e+04 kW | +0.0 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | puissance électrique à 7 MPa | 33150 | 3.315e+04 kW | -0.0 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | puissance électrique à 7 MPa | 10270 | 9522 kW | -7.3 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | durée de fonctionnement par charge | 7.04 | 7.467 h | +6.1 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : température de sortie visée sous la température d'entrée ; rapport 1 (étage inactif)
- étage … : température visée inatteignable avec le rapport restant ; rapport maximal appliqué
- étage … : pression déjà atteinte en amont, étage inactif (rapport 1)
- refoulement au-dessus de la plage calibrée (… bar) : lois en pression bloquées à la borne

### `compresseur` / `polytropique_rendement`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Tola 2022, #F35) : rendement polytropique constant, compression adiabatique.

**Fichier et fiches.** `caes/composants/compresseur/__init__.py`, `caes/composants/compresseur/rendement.py` ; fiches `formules.md#F35`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages (au moins un ; deux pour polytropique_dormoy) |
| `rendement_electrique` | oui | - | rendement du moteur électrique |
| `debit_volumique_aspire` | non | m3/s | débit volumique aspiré (ou débit massique) |
| `debit_massique_aspire` | non | kg/s | débit massique aspiré imposé |
| `rendement_mecanique` | oui | - | rendement mécanique constant |
| `pression_refoulement_min` | non | Pa | pression de refoulement minimale (défaut 0) |
| `rendement_polytropique` | oui | - | rendement polytropique commun aux étages |
| `etages.rapport_pression` | non | - | rapport de pression fixe de l'étage |
| `etages.T_sortie` | non | K | température de sortie visée de l'étage (le rapport en découle) |
| `etages.rendement_polytropique` | non | - | rendement propre à l'étage |

**Machines du registre qui peuvent l'alimenter.** Compresseur Sauer WP4351 Basic, 4 étages à pistons (banc de Dormoy, ÉTS); Compresseurs CLP, CIP, CHP, CVHP (centrale LTA-CAES de Tola, 10 MW); Compresseurs 1 à 4 (centrale A-CAES de Shi, 100 MW)

**Scénarios qui l'utilisent.** `validation/tola_charge.yaml`, `variantes/charge_compresseur_polytropique_rendement.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique moyenne (tableau 7) | 1980 | 1933 kW | -2.4 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique moyenne (tableau 7) | 1730 | 1684 kW | -2.6 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique moyenne (tableau 7) | 1720 | 1683 kW | -2.1 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique sur la charge (tableau 7) | 7.16 | 8.328 MWh | +16.3 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique totale (tableau 7) | 39.76 | 40.13 MWh | +0.9 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | rendement aller-retour (tableau 10, 0,97 des deux côtés) | 67.4 | 71.08 % | +5.5 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : température de sortie visée sous la température d'entrée ; rapport 1 (étage inactif)
- étage … : température visée inatteignable avec le rapport restant ; rapport maximal appliqué
- étage … : pression déjà atteinte en amont, étage inactif (rapport 1)
- refoulement au-dessus de la plage calibrée (… bar) : lois en pression bloquées à la borne

### `compresseur` / `isotherme`

**État : testé, non validé** ; réglage idéal, pas un équipement.

**Ce que fait le modèle.** (Baniamerian 2025, éq. 8, #F36) : borne inférieure du travail, température constante. Pour les trois modèles génériques, chaque étage déclare soit un ``rapport_pression`` fixe, soit une ``T_sortie`` visée (le rapport en découle, règle de Tola et de Shi), soit rien : les étages sans consigne se partagent à parts égales le rapport restant jusqu'à la pression de refoulement. Dans une chaîne, chaque étage est un maillon (``compresseur.1``, ``compresseur.2``, ...) ; la machine est préparée une fois par pas (:meth:`Compresseur.preparer`).

**Fichier et fiches.** `caes/composants/compresseur/__init__.py`, `caes/composants/compresseur/isotherme.py` ; fiches `formules.md#F36`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages (au moins un ; deux pour polytropique_dormoy) |
| `rendement_electrique` | oui | - | rendement du moteur électrique |
| `debit_volumique_aspire` | non | m3/s | débit volumique aspiré (ou débit massique) |
| `debit_massique_aspire` | non | kg/s | débit massique aspiré imposé |
| `rendement_mecanique` | oui | - | rendement mécanique constant |
| `pression_refoulement_min` | non | Pa | pression de refoulement minimale (défaut 0) |
| `etages.rapport_pression` | non | - | rapport de pression fixe de l'étage |
| `etages.T_sortie` | non | K | température de sortie visée de l'étage (le rapport en découle) |

**Machines du registre qui peuvent l'alimenter.** Compresseur Sauer WP4351 Basic, 4 étages à pistons (banc de Dormoy, ÉTS); Compresseurs CLP, CIP, CHP, CVHP (centrale LTA-CAES de Tola, 10 MW); Compresseurs 1 à 4 (centrale A-CAES de Shi, 100 MW)

**Scénarios qui l'utilisent.** `variantes/charge_compresseur_isotherme.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : température de sortie visée sous la température d'entrée ; rapport 1 (étage inactif)
- étage … : température visée inatteignable avec le rapport restant ; rapport maximal appliqué
- étage … : pression déjà atteinte en amont, étage inactif (rapport 1)
- refoulement au-dessus de la plage calibrée (… bar) : lois en pression bloquées à la borne

### `refroidisseur` / `efficacite`

**État : validé sur mesure**.

**Ce que fait le modèle.** (phase 1, formules.md#F09) : T_out = T_in − ε·(T_in − T_amb), efficacité fixe ou linéaire en pression de refoulement (refroidisseur 4 de Dormoy, formules.md#F07) ;

**Fichier et fiches.** `caes/composants/refroidisseur/__init__.py`, `caes/composants/refroidisseur/pincement.py` ; fiches `formules.md#F07`, `formules.md#F09`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `efficacite` | non | - | efficacité NTU constante (ou efficacite_min/max avec p_min/p_max) |
| `efficacite_min` | non | - | efficacité à p_min (loi linéaire en pression de refoulement) |
| `efficacite_max` | non | - | efficacité à p_max |
| `p_min` | non | Pa | pression de refoulement de la borne basse |
| `p_max` | non | Pa | pression de refoulement de la borne haute |
| `perte_de_charge` | non | Pa | perte de charge de l'échangeur (défaut 0) |
| `T_seuil_chaleur_utile` | non | K | seuil au-dessus duquel la chaleur retirée est comptée « utile » |
| `recuperation_vers` | non | texte | nom du stockage qui reçoit la chaleur retirée |

**Machines du registre qui peuvent l'alimenter.** Refroidisseurs intermédiaires air-air des 4 étages (banc de Dormoy); Échangeurs air / air et air / huile à pincement (Tola, cas A et B); Échangeurs à eau sous pression (Shi)

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `dormoy_charge_1_190.yaml`, `dormoy_charge_1_190_aspiration_chaude.yaml`, `dormoy_charge_55_190.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/charge_compresseur_isentropique.yaml`, `variantes/charge_compresseur_isotherme.yaml`, `variantes/charge_compresseur_polytropique_rendement.yaml`, `variantes/charge_reservoir_adiabatique.yaml`, `variantes/charge_secheur_aucun.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_humidite.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_scenario.py`, `test_systeme_charge.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | énergie électrique 1 → 190 bar | 396 | 386.2 kWh | -2.5 % | reproduit |
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | durée 1 → 190 bar | 10 | 9.886 h | -1.1 % | reproduit |
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | puissance moyenne | 39 | 39.07 kW | +0.2 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | durée 55 → 190 bar | 6.8 | 6.858 h | +0.9 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | chaleur rejetée 55 → 190 bar | 189.2 | 191.6 kWh | +1.3 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | chaleur rejetée au-dessus de 130 °C | 72.2 | 66.36 kWh | -8.1 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- air entrant plus froid que l'ambiant (le gravier amont a gardé du froid de la décharge) : le modèle à efficacité le réchauffe ; le modèle à pincement le laisse tel quel

### `refroidisseur` / `pincement`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Tola 2022, Shi 2024, formules.md#F37) : l'air ressort à T_amb + δ, écart minimal de l'échangeur. La source froide est **toujours** la température ambiante du bloc ``ambiance`` (F32). ``perte_de_charge`` (Shi : 0,04 MPa) abaisse la pression de sortie, pour les deux modèles. La chaleur cédée au-dessus de ``T_seuil_chaleur_utile`` est comptée à part (tableau 6 de Dormoy) ; avec ``recuperation_vers: <stockage>``, elle est déposée dans un stockage de modèle ``huile_ideale`` sans changer l'état de l'air (hypothèse comptable de Dormoy, § 3.3.5).

**Fichier et fiches.** `caes/composants/refroidisseur/__init__.py`, `caes/composants/refroidisseur/pincement.py` ; fiches `formules.md#F32`, `formules.md#F37`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `pincement` | oui | K | écart minimal entre l'air sorti et la source froide (F37) |
| `perte_de_charge` | non | Pa | perte de charge de l'échangeur (défaut 0) |
| `T_seuil_chaleur_utile` | non | K | seuil au-dessus duquel la chaleur retirée est comptée « utile » |
| `recuperation_vers` | non | texte | nom du stockage qui reçoit la chaleur retirée |

**Machines du registre qui peuvent l'alimenter.** Refroidisseurs intermédiaires air-air des 4 étages (banc de Dormoy); Échangeurs air / air et air / huile à pincement (Tola, cas A et B); Échangeurs à eau sous pression (Shi)

**Scénarios qui l'utilisent.** `validation/shi_100MW.yaml`, `validation/tola_charge.yaml`, `variantes/charge_refroidisseur_perte_de_charge.yaml`, `variantes/charge_refroidisseur_pincement.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_registre_lisible.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique moyenne (tableau 7) | 1980 | 1933 kW | -2.4 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique moyenne (tableau 7) | 1730 | 1684 kW | -2.6 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique moyenne (tableau 7) | 1720 | 1683 kW | -2.1 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | rendement aller-retour (tableau 10, 0,97 des deux côtés) | 67.4 | 71.08 % | +5.5 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | rendement aller-retour | 67.64 | 65 % | -3.9 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | énergie consommée par cycle | 887.05 | 838.9 MWh | -5.4 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | durée de charge 4 → 10 MPa | 8 | 7.467 h | -6.7 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- air entrant plus froid que l'ambiant (le gravier amont a gardé du froid de la décharge) : le modèle à efficacité le réchauffe ; le modèle à pincement le laisse tel quel

### `secheur` / `perte_debit`

**État : validé sur mesure**.

**Ce que fait le modèle.** (phase 1, formules.md#F10) : le sécheur par adsorption rejette une fraction du débit pour se régénérer ; pression et température ne changent pas. Avec ``debit_sortie_impose``, le débit sortant est forcé (valeur mesurée de 0,032 kg/s chez Dormoy) ; avec ``point_de_rosee_sortie`` (phase 9, #F43), la vapeur est ramenée au point de rosée sous pression et l'eau liquide est drainée.

**Fichier et fiches.** `caes/composants/secheur/__init__.py` ; fiches `formules.md#F10`, `formules.md#F43`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `efficacite` | oui | - | fraction du débit conservée (F10) |
| `debit_sortie_impose` | non | kg/s | débit sortant imposé (à la place de l'efficacité) |
| `point_de_rosee_sortie` | non | K | point de rosée sous pression à la sortie (F43) |

**Machines du registre qui peuvent l'alimenter.** Sécheur par adsorption (banc de Dormoy)

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `dormoy_charge_1_190.yaml`, `dormoy_charge_1_190_aspiration_chaude.yaml`, `dormoy_charge_55_190.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/charge_compresseur_isentropique.yaml`, `variantes/charge_compresseur_isotherme.yaml`, `variantes/charge_compresseur_polytropique_rendement.yaml`, `variantes/charge_refroidisseur_perte_de_charge.yaml`, `variantes/charge_refroidisseur_pincement.yaml`, `variantes/charge_reservoir_adiabatique.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_scenario.py`, `test_systeme_charge.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | énergie électrique 1 → 190 bar | 396 | 386.2 kWh | -2.5 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- débit imposé supérieur au débit entrant

### `secheur` / `aucun`

**État : testé, non validé** ; réglage idéal, pas un équipement.

**Ce que fait le modèle.** (phase 7) : pas de sécheur, l'air passe tel quel (grandes installations de Tola et de Shi, qui n'en ont pas).

**Fichier et fiches.** `caes/composants/secheur/__init__.py` ; fiches `formules.md#F10`, `formules.md#F13`, `formules.md#F43`.

**Machines du registre qui peuvent l'alimenter.** Sécheur par adsorption (banc de Dormoy)

**Scénarios qui l'utilisent.** `humidite/A_separateur.yaml`, `humidite/B_separateur.yaml`, `variantes/charge_secheur_aucun.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_registre_lisible.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- débit imposé supérieur au débit entrant

### `secheur` / `separateur`

**État : testé, non validé**.

**Ce que fait le modèle.** (phase 9, #F43) : retient une fraction de l'eau liquide entraînée (gouttes après un refroidisseur), sans perte d'air ni changement d'état ; la vapeur n'est pas touchée.

**Fichier et fiches.** `caes/composants/secheur/__init__.py` ; fiches `formules.md#F43`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `efficacite_separation` | oui | - | fraction de l'eau liquide retenue (F43) |

**Machines du registre qui peuvent l'alimenter.** Sécheur par adsorption (banc de Dormoy)

**Scénarios qui l'utilisent.** `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`

**Tests qui le couvrent.** `test_humidite.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- débit imposé supérieur au débit entrant

### `perte_debit` / `fraction`

**État : validé sur mesure**.

**Ce que fait le modèle.** (classe :class:`PerteDebit`, #F13) : une fraction du débit est perdue sans changement d'état ; représente le rendement volumétrique du compresseur selon la convention de Dormoy (tableau 6 : le travail s'applique au débit aspiré, 17 % n'est pas refoulé), ou une fuite.

**Fichier et fiches.** `caes/composants/secheur/__init__.py` ; fiches `formules.md#F13`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `fraction_conservee` | oui | - | fraction du débit conservée (F13) |

**Machines du registre qui peuvent l'alimenter.** aucune (le type n'a pas de paramètre d'équipement au registre)

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `dormoy_charge_1_190.yaml`, `dormoy_charge_1_190_aspiration_chaude.yaml`, `dormoy_charge_55_190.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/charge_compresseur_isentropique.yaml`, `variantes/charge_compresseur_isotherme.yaml`, `variantes/charge_compresseur_polytropique_rendement.yaml`, `variantes/charge_refroidisseur_perte_de_charge.yaml`, `variantes/charge_refroidisseur_pincement.yaml`, `variantes/charge_reservoir_adiabatique.yaml`, `variantes/charge_secheur_aucun.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_scenario.py`, `test_systeme_charge.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | énergie électrique 1 → 190 bar | 396 | 386.2 kWh | -2.5 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- débit imposé supérieur au débit entrant

### `reservoir_air` / `K_global`

**État : validé sur mesure**.

**Ce que fait le modèle.** pertes K·A·(T − T_amb) vers l'ambiant (éq. 14) ;

**Fichier et fiches.** `caes/composants/reservoir_air/__init__.py` ; fiches `formules.md#F11`, `formules.md#F12`, `formules.md#F38`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `volume` | oui | m3 | volume intérieur |
| `surface` | oui | m2 | surface d'échange |
| `K_global` | non | W/m2K | coefficient global air-ambiant (F12) ; lu par le modèle K_global, ignoré par les autres (0 par défaut) |
| `h_int` | non | W/m2K | convection intérieure air-paroi (F12, éq. 21) ; modèle paroi |
| `h_ext` | non | W/m2K | convection extérieure paroi-ambiant ; modèle paroi |
| `capacite_thermique_paroi` | non | J/K | capacité thermique de la paroi ; modèle paroi |
| `p_max` | non | Pa | pression maximale admise (avertissement) |
| `fuite_par_jour` | non | - | fraction de la masse perdue par jour pendant l'attente (défaut 0) |
| `surpression_entree` | non | Pa | surpression exigée à l'entrée (défaut 0) |

**Machines du registre qui peuvent l'alimenter.** 20 bouteilles composites (8 × 320 L, 12 × 270 L, aluminium + fibre de carbone, banc de Dormoy); Caverne de Tola (6 500 m³); Réservoir d'air isochore de 118 000 m³ (Shi); Caverne de Zhang S.

**Scénarios qui l'utilisent.** `dormoy_charge_1_190.yaml`, `dormoy_charge_1_190_aspiration_chaude.yaml`, `dormoy_charge_55_190.yaml`, `validation/tola_charge.yaml`, `validation/tola_decharge_A.yaml`, `validation/tola_decharge_B.yaml`, `validation/tola_decharge_C.yaml`, `variantes/charge_compresseur_isentropique.yaml`, `variantes/charge_compresseur_isotherme.yaml`, `variantes/charge_compresseur_polytropique_rendement.yaml`, `variantes/charge_refroidisseur_perte_de_charge.yaml`, `variantes/charge_refroidisseur_pincement.yaml`, `variantes/charge_secheur_aucun.yaml`

**Tests qui le couvrent.** `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_humidite.py`, `test_phase11.py`, `test_scenario.py`, `test_systeme_charge.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | énergie électrique 1 → 190 bar | 396 | 386.2 kWh | -2.5 % | reproduit |
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | durée 1 → 190 bar | 10 | 9.886 h | -1.1 % | reproduit |
| Dormoy 2024, essai de charge mesuré (§ 3.1, 20 réservoirs, 5 | mesure | puissance moyenne | 39 | 39.07 kW | +0.2 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | durée 55 → 190 bar | 6.8 | 6.858 h | +0.9 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique sur la charge (tableau 7) | 7.16 | 8.328 MWh | +16.3 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | pression en fin de charge de 6 h | 100 | 97.82 bar | -2.2 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | rendement aller-retour (tableau 10, 0,97 des deux côtés) | 67.4 | 71.08 % | +5.5 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- condensation d'eau dans le réservoir (air plus froid que son point de rosée sous pression)
- air entrant à une pression inférieure à celle du réservoir : physiquement, il ne pourrait pas entrer
- pression au-dessus de la pression maximale admise (… bar)
- température de l'air hors de la plage vérifiée (−73 à 177 °C)

### `reservoir_air` / `paroi`

**État : validé sur mesure**.

**Ce que fait le modèle.** la paroi a une capacité thermique, échanges intérieur et extérieur (éq. 21, nécessaire en décharge) ;

**Fichier et fiches.** `caes/composants/reservoir_air/__init__.py` ; fiches `formules.md#F11`, `formules.md#F12`, `formules.md#F38`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `volume` | oui | m3 | volume intérieur |
| `surface` | oui | m2 | surface d'échange |
| `K_global` | non | W/m2K | coefficient global air-ambiant (F12) ; lu par le modèle K_global, ignoré par les autres (0 par défaut) |
| `h_int` | non | W/m2K | convection intérieure air-paroi (F12, éq. 21) ; modèle paroi |
| `h_ext` | non | W/m2K | convection extérieure paroi-ambiant ; modèle paroi |
| `capacite_thermique_paroi` | non | J/K | capacité thermique de la paroi ; modèle paroi |
| `p_max` | non | Pa | pression maximale admise (avertissement) |
| `fuite_par_jour` | non | - | fraction de la masse perdue par jour pendant l'attente (défaut 0) |
| `surpression_entree` | non | Pa | surpression exigée à l'entrée (défaut 0) |

**Machines du registre qui peuvent l'alimenter.** 20 bouteilles composites (8 × 320 L, 12 × 270 L, aluminium + fibre de carbone, banc de Dormoy); Caverne de Tola (6 500 m³); Réservoir d'air isochore de 118 000 m³ (Shi); Caverne de Zhang S.

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `dormoy_decharge_3etages.yaml`, `dormoy_decharge_base.yaml`, `dormoy_decharge_essai.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`, `variantes/decharge_detendeur_cheayb.yaml`, `variantes/decharge_detendeur_isotherme.yaml`, `variantes/decharge_flugel.yaml`, `variantes/decharge_pression_glissante.yaml`, `variantes/decharge_turbine_isentropique.yaml`, `variantes/decharge_turbine_polytropique_rendement.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_exergie.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_reservoir.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de décharge mesuré (§ 3.1, 8 réservoirs,  | mesure | durée 190 → 50 bar (2,56 m³, 0,148 kg/s) | 38 | 37.27 min | -1.9 % | reproduit |
| Dormoy 2024, essai de décharge mesuré (§ 3.1, 8 réservoirs,  | mesure | durée 190 → 50 bar | 38 | 37.27 min | -1.9 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour (fig. 16) | 5.5 | 5.376 % | -2.2 % | reproduit |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- condensation d'eau dans le réservoir (air plus froid que son point de rosée sous pression)
- air entrant à une pression inférieure à celle du réservoir : physiquement, il ne pourrait pas entrer
- pression au-dessus de la pression maximale admise (… bar)
- température de l'air hors de la plage vérifiée (−73 à 177 °C)

### `reservoir_air` / `adiabatique`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Shi 2024) : aucun échange avec l'extérieur ; valable pour une caverne, pas pour les petits réservoirs de Dormoy. ``surpression_entree`` (Shi : 0,2 MPa) est la pression que la chaîne de compression doit fournir au-dessus de celle du réservoir. L'air qui arrive à une pression supérieure à celle du réservoir est laminé à enthalpie constante (le réservoir reçoit h_entrée). La température ambiante des pertes vient du contexte.

**Fichier et fiches.** `caes/composants/reservoir_air/__init__.py` ; fiches `formules.md#F11`, `formules.md#F12`, `formules.md#F38`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `volume` | oui | m3 | volume intérieur |
| `surface` | oui | m2 | surface d'échange |
| `K_global` | non | W/m2K | coefficient global air-ambiant (F12) ; lu par le modèle K_global, ignoré par les autres (0 par défaut) |
| `h_int` | non | W/m2K | convection intérieure air-paroi (F12, éq. 21) ; modèle paroi |
| `h_ext` | non | W/m2K | convection extérieure paroi-ambiant ; modèle paroi |
| `capacite_thermique_paroi` | non | J/K | capacité thermique de la paroi ; modèle paroi |
| `p_max` | non | Pa | pression maximale admise (avertissement) |
| `fuite_par_jour` | non | - | fraction de la masse perdue par jour pendant l'attente (défaut 0) |
| `surpression_entree` | non | Pa | surpression exigée à l'entrée (défaut 0) |

**Machines du registre qui peuvent l'alimenter.** 20 bouteilles composites (8 × 320 L, 12 × 270 L, aluminium + fibre de carbone, banc de Dormoy); Caverne de Tola (6 500 m³); Réservoir d'air isochore de 118 000 m³ (Shi); Caverne de Zhang S.

**Scénarios qui l'utilisent.** `validation/shi_100MW.yaml`, `variantes/charge_reservoir_adiabatique.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | rendement aller-retour | 67.64 | 65 % | -3.9 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | énergie consommée par cycle | 887.05 | 838.9 MWh | -5.4 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | durée de charge 4 → 10 MPa | 8 | 7.467 h | -6.7 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | masse d'air stockée par cycle | 5712.5 | 5332 t | -6.7 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- condensation d'eau dans le réservoir (air plus froid que son point de rosée sous pression)
- air entrant à une pression inférieure à celle du réservoir : physiquement, il ne pourrait pas entrer
- pression au-dessus de la pression maximale admise (… bar)
- température de l'air hors de la plage vérifiée (−73 à 177 °C)

### `stockage_chaleur` / `gravier`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** cuve cylindrique de gravier (modèle de Schumann 1D, :mod:`caes.lit_gravier`). En charge, l'air chaud la traverse de haut en bas avant le refroidisseur ; en décharge, l'air froid la traverse en sens inverse et en ressort chaud, avec un bypass qui vise la température cible de la turbine. ``pression: etage`` (air comprimé dans la cuve, architecture D) ou ``atmospherique`` (boucle d'air à 1 bar, architecture E) ; ``pincement`` est l'écart de chaque échangeur de la boucle (0 pour le passage direct).

**Fichier et fiches.** `caes/composants/stockage_chaleur/__init__.py` ; fiches `formules.md#F19`, `formules.md#F30`, `formules.md#F31`, `formules.md#F40`, `formules.md#F41`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `perte_de_charge` | non | Pa | perte de charge de la cuve (défaut 0) |
| `T_initiale` | non | K | température initiale imposée |
| `isolation` | non | bloc | isolant (F41) : materiau, epaisseur, conductivite, h_ext |
| `isolation.materiau` | oui | texte | identifiant du matériau du registre |
| `isolation.epaisseur` | oui | m | épaisseur d'isolant |
| `isolation.conductivite` | non | W/mK | conductivité de l'isolant (sinon registre) |
| `isolation.h_ext` | non | W/m2K | convection extérieure (sinon isolation.h_ext) |
| `materiau` | oui | texte | matériau du lit (materiau.<nom> du registre) |
| `diametre_particule` | non | m | granulométrie propre à la cuve (sinon celle du matériau) |
| `volume` | oui | m3 | volume du lit |
| `rapport_hauteur_diametre` | oui | - | H / D de la cuve |
| `n_cellules` | oui | - | nombre de cellules du lit (Schumann, F25) |
| `pression` | non | texte | « etage » (air comprimé traverse la cuve) ou « atmospherique » (boucle d'air) |
| `pincement` | non | K | écart minimal à l'échangeur (0 pour un passage direct) |
| `coefficient_perte` | non | W/m2K | pertes U vers l'ambiant (sinon bloc isolation) |
| `bypass` | non | - | contournement quand la cible est dépassée |

**Machines du registre qui peuvent l'alimenter.** Cuves de gravier TES-LP, TES-IP, TES-HP (Tola, cas C); Réservoirs d'eau chaude et froide sous pression (Shi)

**Scénarios qui l'utilisent.** `D.yaml`, `D_hiver.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`

**Tests qui le couvrent.** `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_integre.py`, `test_modeles_phase7.py`, `test_phase11.py`, `test_registre_lisible.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | chaleur rendue par cycle stable (tableau 8) | 9.6 | 9.45 MWh | -1.6 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | chaleur rendue par cycle stable (tableau 8) | 9.54 | 9.516 MWh | -0.2 % | reproduit |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | chaleur rendue par cycle stable (tableau 8) | 9.54 | 9.719 MWh | +1.9 % | reproduit |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- réserve d'huile idéale épuisée : appoint externe
- cuve trop froide pour atteindre la cible de … °C (pas d'appoint ; minimum suivi dans T_sortie_min_K)
- nombre de Reynolds … du domaine de Wakao (… à …) : coefficient d'échange extrapolé
- liquide plafonné à … °C (ébullition ou T_max) : l'air sort du compresseur plus chaud que ce que le stockage accepte
- réservoir froid vide : stockage saturé
- réserve d'huile idéale épuisée, sans appoint
- réservoir chaud vide ou trop froid pour la cible de … °C (pas d'appoint)

### `stockage_chaleur` / `huile_ideale`

**État : testé, non validé** ; réglage idéal, pas un équipement.

**Ce que fait le modèle.** réserve parfaite (hypothèse de Dormoy, § 3.3.5). Elle reçoit la chaleur au-dessus du seuil que les refroidisseurs lui déposent (``recuperation_vers``) et la rend à la turbine sans perte ; si la réserve manque, appoint externe (étiquette ``externe``) quand ``appoint_externe`` est vrai.

**Fichier et fiches.** `caes/composants/stockage_chaleur/__init__.py` ; fiches `formules.md#F19`, `formules.md#F30`, `formules.md#F31`, `formules.md#F40`, `formules.md#F41`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `perte_de_charge` | non | Pa | perte de charge de la cuve (défaut 0) |
| `T_initiale` | non | K | température initiale imposée |
| `appoint_externe` | non | - | appoint externe quand la réserve idéale est vide |
| `T_seuil` | non | K | seuil de récupération de la réserve idéale |

**Machines du registre qui peuvent l'alimenter.** Cuves de gravier TES-LP, TES-IP, TES-HP (Tola, cas C); Réservoirs d'eau chaude et froide sous pression (Shi)

**Scénarios qui l'utilisent.** `C.yaml`

**Tests qui le couvrent.** `test_composants.py`, `test_integre.py`, `test_non_regression.py`, `test_tableau_de_bord.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- réserve d'huile idéale épuisée : appoint externe
- cuve trop froide pour atteindre la cible de … °C (pas d'appoint ; minimum suivi dans T_sortie_min_K)
- nombre de Reynolds … du domaine de Wakao (… à …) : coefficient d'échange extrapolé
- liquide plafonné à … °C (ébullition ou T_max) : l'air sort du compresseur plus chaud que ce que le stockage accepte
- réservoir froid vide : stockage saturé
- réserve d'huile idéale épuisée, sans appoint
- réservoir chaud vide ou trop froid pour la cible de … °C (pas d'appoint)

### `stockage_chaleur` / `source_externe`

**État : validé sur simulation publiée** ; réglage idéal, pas un équipement.

**Ce que fait le modèle.** chaudière ou réseau de chaleur non modélisé : l'air atteint toujours la cible, et toute la chaleur est étiquetée ``externe`` (comptée dans le rendement « avec chaleur externe »).

**Fichier et fiches.** `caes/composants/stockage_chaleur/__init__.py` ; fiches `formules.md#F19`, `formules.md#F30`, `formules.md#F31`, `formules.md#F40`, `formules.md#F41`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `perte_de_charge` | non | Pa | perte de charge de la cuve (défaut 0) |
| `T_initiale` | non | K | température initiale imposée |

**Machines du registre qui peuvent l'alimenter.** Cuves de gravier TES-LP, TES-IP, TES-HP (Tola, cas C); Réservoirs d'eau chaude et froide sous pression (Shi)

**Scénarios qui l'utilisent.** `B.yaml`, `dormoy_decharge_3etages.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `validation/tola_decharge_A.yaml`, `validation/tola_decharge_B.yaml`, `validation/tola_decharge_C.yaml`, `variantes/decharge_detendeur_cheayb.yaml`, `variantes/decharge_detendeur_isotherme.yaml`, `variantes/decharge_flugel.yaml`, `variantes/decharge_pression_glissante.yaml`, `variantes/decharge_turbine_isentropique.yaml`, `variantes/decharge_turbine_polytropique_rendement.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_integre.py`, `test_phase11.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | chaleur de réchauffage (tableau 5 : 46,2 kWh) | 46.2 | 44.57 kWh | -3.5 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- réserve d'huile idéale épuisée : appoint externe
- cuve trop froide pour atteindre la cible de … °C (pas d'appoint ; minimum suivi dans T_sortie_min_K)
- nombre de Reynolds … du domaine de Wakao (… à …) : coefficient d'échange extrapolé
- liquide plafonné à … °C (ébullition ou T_max) : l'air sort du compresseur plus chaud que ce que le stockage accepte
- réservoir froid vide : stockage saturé
- réserve d'huile idéale épuisée, sans appoint
- réservoir chaud vide ou trop froid pour la cible de … °C (pas d'appoint)

### `stockage_chaleur` / `huile_deux_reservoirs`

**État : testé, non validé**.

**Ce que fait le modèle.** (Tola 2022 cas B, Wolf et Budt 2014, #F40) : réservoirs chaud et froid d'huile thermique, échangeurs à pincement.

**Fichier et fiches.** `caes/composants/stockage_chaleur/__init__.py` ; fiches `formules.md#F40`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `perte_de_charge` | non | Pa | perte de charge de la cuve (défaut 0) |
| `T_initiale` | non | K | température initiale imposée |
| `isolation` | non | bloc | isolant (F41) : materiau, epaisseur, conductivite, h_ext |
| `isolation.epaisseur` | oui | m | épaisseur d'isolant |
| `isolation.conductivite` | non | W/mK | conductivité de l'isolant (sinon registre) |
| `isolation.h_ext` | non | W/m2K | convection extérieure (sinon isolation.h_ext) |
| `coefficient_perte` | non | W/m2K | pertes U vers l'ambiant (sinon bloc isolation) |
| `pincement` | oui | K | pincement des échangeurs (F40) |
| `masse` | oui | kg | masse de liquide |
| `surface` | non | m2 | surface d'échange des réservoirs |
| `cp` | oui | J/kgK | chaleur massique de l'huile |
| `T_max` | non | K | température maximale de l'huile |
| `T_froid_maintenue` | non | K | réservoir froid maintenu à cette température (hypothèse de Shi) |

**Machines du registre qui peuvent l'alimenter.** Cuves de gravier TES-LP, TES-IP, TES-HP (Tola, cas C); Réservoirs d'eau chaude et froide sous pression (Shi)

**Scénarios qui l'utilisent.** `variantes/cycles_huile_deux_reservoirs.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- réserve d'huile idéale épuisée : appoint externe
- cuve trop froide pour atteindre la cible de … °C (pas d'appoint ; minimum suivi dans T_sortie_min_K)
- nombre de Reynolds … du domaine de Wakao (… à …) : coefficient d'échange extrapolé
- liquide plafonné à … °C (ébullition ou T_max) : l'air sort du compresseur plus chaud que ce que le stockage accepte
- réservoir froid vide : stockage saturé
- réserve d'huile idéale épuisée, sans appoint
- réservoir chaud vide ou trop froid pour la cible de … °C (pas d'appoint)

### `stockage_chaleur` / `eau_sous_pression`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Shi 2024, #F40) : même modèle avec de l'eau liquide à la pression de la cuve, plafonnée par l'ébullition. Le bloc ``isolation: {materiau, epaisseur}`` (#F41) remplace ``coefficient_perte`` par U = 1/(e/k + 1/h_ext) avec la conductivité de l'isolant lue au registre (laine minérale d'Ablaoui 2023). Toute chaleur ajoutée à l'air porte l'étiquette de sa source : le nom du composant pour un stockage réel, ``externe`` sinon (règle du bilan de chaleur, formules.md#F19).

**Fichier et fiches.** `caes/composants/stockage_chaleur/__init__.py` ; fiches `formules.md#F19`, `formules.md#F40`, `formules.md#F41`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `perte_de_charge` | non | Pa | perte de charge de la cuve (défaut 0) |
| `T_initiale` | non | K | température initiale imposée |
| `isolation` | non | bloc | isolant (F41) : materiau, epaisseur, conductivite, h_ext |
| `isolation.epaisseur` | oui | m | épaisseur d'isolant |
| `isolation.conductivite` | non | W/mK | conductivité de l'isolant (sinon registre) |
| `isolation.h_ext` | non | W/m2K | convection extérieure (sinon isolation.h_ext) |
| `coefficient_perte` | non | W/m2K | pertes U vers l'ambiant (sinon bloc isolation) |
| `pincement` | oui | K | pincement des échangeurs (F40) |
| `masse` | oui | kg | masse de liquide |
| `surface` | non | m2 | surface d'échange des réservoirs |
| `pression_cuve` | oui | Pa | pression de l'eau (plafond d'ébullition) |
| `marge_ebullition` | non | K | marge sous l'ébullition |
| `T_froid_maintenue` | non | K | réservoir froid maintenu à cette température (hypothèse de Shi) |

**Machines du registre qui peuvent l'alimenter.** Cuves de gravier TES-LP, TES-IP, TES-HP (Tola, cas C); Réservoirs d'eau chaude et froide sous pression (Shi)

**Scénarios qui l'utilisent.** `validation/shi_100MW.yaml`, `variantes/cycles_eau_sous_pression.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | rendement aller-retour | 67.64 | 65 % | -3.9 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | calcul personnel | chaleur stockée par charge (4193,7 t de 30 à 190 °C) | 780.96 | 725.5 MWh | -7.1 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- réserve d'huile idéale épuisée : appoint externe
- cuve trop froide pour atteindre la cible de … °C (pas d'appoint ; minimum suivi dans T_sortie_min_K)
- nombre de Reynolds … du domaine de Wakao (… à …) : coefficient d'échange extrapolé
- liquide plafonné à … °C (ébullition ou T_max) : l'air sort du compresseur plus chaud que ce que le stockage accepte
- réservoir froid vide : stockage saturé
- réserve d'huile idéale épuisée, sans appoint
- réservoir chaud vide ou trop froid pour la cible de … °C (pas d'appoint)

### `detente` / `isenthalpique`

**État : validé sur mesure**.

**Ce que fait le modèle.** laminage, h_out = h_in (formules.md#F15) ;

**Fichier et fiches.** `caes/composants/detente/__init__.py` ; fiches `formules.md#F15`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `p_consigne` | oui | Pa | pression de sortie du détendeur |
| `ecart_min` | oui | Pa | écart entrée-sortie minimal avant l'arrêt |
| `cheayb` | non | bloc | coefficients de l'éq. 15 de Dormoy (F16) |
| `cheayb.a1` | oui | - | coefficient de Cheayb |
| `cheayb.a2` | oui | - | coefficient de Cheayb |
| `cheayb.a3` | oui | - | coefficient de Cheayb |
| `cheayb.a4` | oui | - | coefficient de Cheayb |
| `cheayb.b1` | oui | - | coefficient de Cheayb |
| `cheayb.b2` | oui | - | coefficient de Cheayb |
| `cheayb.b3` | oui | - | coefficient de Cheayb |
| `cheayb.b4` | oui | - | coefficient de Cheayb |
| `cheayb.p_min_validite` | non | Pa | borne basse de validité de Cheayb |
| `cheayb.p_max_validite` | non | Pa | borne haute de validité |

**Machines du registre qui peuvent l'alimenter.** Détendeur du banc de Dormoy (190 → 3 à 40 bar)

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `dormoy_decharge_3etages.yaml`, `dormoy_decharge_base.yaml`, `dormoy_decharge_essai.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`, `variantes/decharge_turbine_isentropique.yaml`, `variantes/decharge_turbine_polytropique_rendement.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de décharge mesuré (§ 3.1, 8 réservoirs,  | mesure | durée 190 → 50 bar (2,56 m³, 0,148 kg/s) | 38 | 37.27 min | -1.9 % | reproduit |
| Dormoy 2024, essai de décharge mesuré (§ 3.1, 8 réservoirs,  | mesure | durée 190 → 50 bar | 38 | 37.27 min | -1.9 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | durée 190 → 55 bar | 40 | 37.57 min | -6.1 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | énergie produite (16 % de 290 kWh) | 46.4 | 39.04 kWh | -15.9 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | énergie produite (cas de base) | 16.93 | 14.35 kWh | -15.3 % | non expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour (fig. 16) | 5.5 | 5.376 % | -2.2 % | reproduit |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- pression d'entrée hors du domaine de Cheayb (25 à 150 bar)

### `detente` / `cheayb`

**État : validé sur mesure**.

**Ce que fait le modèle.** relation semi-empirique T(P) (#F16, 25 à 150 bar) ;

**Fichier et fiches.** `caes/composants/detente/__init__.py` ; fiches `formules.md#F16`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `p_consigne` | oui | Pa | pression de sortie du détendeur |
| `ecart_min` | oui | Pa | écart entrée-sortie minimal avant l'arrêt |
| `cheayb` | non | bloc | coefficients de l'éq. 15 de Dormoy (F16) |
| `cheayb.a1` | oui | - | coefficient de Cheayb |
| `cheayb.a2` | oui | - | coefficient de Cheayb |
| `cheayb.a3` | oui | - | coefficient de Cheayb |
| `cheayb.a4` | oui | - | coefficient de Cheayb |
| `cheayb.b1` | oui | - | coefficient de Cheayb |
| `cheayb.b2` | oui | - | coefficient de Cheayb |
| `cheayb.b3` | oui | - | coefficient de Cheayb |
| `cheayb.b4` | oui | - | coefficient de Cheayb |
| `cheayb.p_min_validite` | non | Pa | borne basse de validité de Cheayb |
| `cheayb.p_max_validite` | non | Pa | borne haute de validité |

**Machines du registre qui peuvent l'alimenter.** Détendeur du banc de Dormoy (190 → 3 à 40 bar)

**Scénarios qui l'utilisent.** `variantes/decharge_detendeur_cheayb.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_detendeur_turbine.py`, `test_systeme_decharge.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, essai de décharge mesuré (§ 3.1, 8 réservoirs,  | mesure | durée 190 → 50 bar | 38 | 37.27 min | -1.9 % | reproduit |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- pression d'entrée hors du domaine de Cheayb (25 à 150 bar)

### `detente` / `isotherme`

**État : testé, non validé** ; réglage idéal, pas un équipement.

**Ce que fait le modèle.** diagnostic seulement, pas physique ;

**Fichier et fiches.** `caes/composants/detente/__init__.py` ; fiches `formules.md#F15`, `formules.md#F16`, `formules.md#F39`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `p_consigne` | oui | Pa | pression de sortie du détendeur |
| `ecart_min` | oui | Pa | écart entrée-sortie minimal avant l'arrêt |
| `cheayb` | non | bloc | coefficients de l'éq. 15 de Dormoy (F16) |
| `cheayb.a1` | oui | - | coefficient de Cheayb |
| `cheayb.a2` | oui | - | coefficient de Cheayb |
| `cheayb.a3` | oui | - | coefficient de Cheayb |
| `cheayb.a4` | oui | - | coefficient de Cheayb |
| `cheayb.b1` | oui | - | coefficient de Cheayb |
| `cheayb.b2` | oui | - | coefficient de Cheayb |
| `cheayb.b3` | oui | - | coefficient de Cheayb |
| `cheayb.b4` | oui | - | coefficient de Cheayb |
| `cheayb.p_min_validite` | non | Pa | borne basse de validité de Cheayb |
| `cheayb.p_max_validite` | non | Pa | borne haute de validité |

**Machines du registre qui peuvent l'alimenter.** Détendeur du banc de Dormoy (190 → 3 à 40 bar)

**Scénarios qui l'utilisent.** `variantes/decharge_detendeur_isotherme.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- pression d'entrée hors du domaine de Cheayb (25 à 150 bar)

### `detente` / `pression_glissante`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Shi 2024, Zhang S. 2025, #F39) : pas de détendeur ; l'air arrive à la turbine à la pression du réservoir, qui baisse pendant la décharge. La décharge s'arrête à ``p_min``. La turbine aval doit accepter une pression d'entrée variable (modèles ``isentropique``, ``polytropique_rendement`` ou ``flugel``) ; une turbine à point fixe (``polytropique_deprag``) laminerait l'air à sa pression nominale, ce que l'assembleur signale. Pour les trois premiers modèles, le détendeur s'arrête quand la pression du réservoir passe sous ``p_consigne + ecart_min``.

**Fichier et fiches.** `caes/composants/detente/__init__.py` ; fiches `formules.md#F39`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `p_min` | oui | Pa | pression du réservoir à l'arrêt de la décharge |

**Machines du registre qui peuvent l'alimenter.** Détendeur du banc de Dormoy (190 → 3 à 40 bar)

**Scénarios qui l'utilisent.** `validation/shi_100MW.yaml`, `validation/tola_decharge_A.yaml`, `validation/tola_decharge_B.yaml`, `validation/tola_decharge_C.yaml`, `variantes/decharge_flugel.yaml`, `variantes/decharge_pression_glissante.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique produite sur 3 h (tableau 9) | 23.92 | 27.71 MWh | +15.8 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique produite sur 3 h (tableau 9) | 26.82 | 29.01 MWh | +8.2 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique produite sur 3 h (tableau 9) | 28.48 | 30.32 MWh | +6.5 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | rendement aller-retour | 67.64 | 65 % | -3.9 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | énergie produite par cycle | 600 | 545.3 MWh | -9.1 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | durée de décharge 10 → 4 MPa | 6 | 5.633 h | -6.1 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- pression d'entrée hors du domaine de Cheayb (25 à 150 bar)

### `turbine` / `polytropique_deprag`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (phase 2, formules.md#F17, #F18) : détente polytropique entre les pressions nominales de chaque étage, rendements mécanique et électrique par étage (tableau 9 de Dormoy) ; modèle à point fixe ;

**Fichier et fiches.** `caes/composants/turbine/__init__.py` ; fiches `formules.md#F17`, `formules.md#F18`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages |
| `debit_massique` | oui | kg/s | débit massique nominal |
| `T_sortie_min` | non | K | température de rejet sous laquelle on avertit (défaut 0 °C) |
| `pression_sortie_finale` | non | Pa | pression de sortie du dernier étage (répartition égale glissante) |
| `etages.p_entree` | non | Pa | pression d'entrée nominale de l'étage |
| `etages.p_sortie` | non | Pa | pression de sortie (absente : répartition glissante) |
| `etages.T_entree_cible` | non | K | température visée avant l'étage (réchauffage) |
| `etages.indice_polytropique` | oui | - | indice polytropique de l'étage (F17) |
| `etages.rendement_mecanique` | non | - | rendement mécanique de l'étage |
| `etages.rendement_electrique` | non | - | rendement électrique de l'étage |

**Machines du registre qui peuvent l'alimenter.** Turbine DEPRAG 3 étages (banc de Dormoy, tableau 9); Turbines TLP, TIP, THP (Tola); Turbines 1 à 3 (Shi); Turbine de Zhang S. (point nominal)

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `dormoy_decharge_3etages.yaml`, `dormoy_decharge_base.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`, `variantes/decharge_detendeur_cheayb.yaml`, `variantes/decharge_detendeur_isotherme.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_exergie.py`, `test_humidite.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_systeme_decharge.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Dormoy 2024, simulations publiées et données fabricant (tabl | fabricant | température de sortie | 59.2 | 60.59 °C | +2.4 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | fabricant | puissance électrique | 20 | 20.22 kW | +1.1 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | fabricant | température de sortie | 20.7 | 20.64 °C | -0.3 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | fabricant | puissance électrique | 20.1 | 20.11 kW | +0.0 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | fabricant | température de sortie | 16 | 14.54 °C | -9.1 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | fabricant | puissance électrique | 21.8 | 22.02 kW | +1.0 % | reproduit |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | durée 190 → 55 bar | 40 | 37.57 min | -6.1 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | énergie produite (16 % de 290 kWh) | 46.4 | 39.04 kWh | -15.9 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour sans compter la chaleur | 16 | 14.13 % | -11.7 % | écart expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | énergie produite (cas de base) | 16.93 | 14.35 kWh | -15.3 % | non expliqué |
| Dormoy 2024, simulations publiées et données fabricant (tabl | simulation publiée | rendement aller-retour (fig. 16) | 5.5 | 5.376 % | -2.2 % | reproduit |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : pression d'entrée au niveau de la sortie, aucune détente (étage inactif)
- étage … : air rejeté sous … °C : risque de givrage (humidité, phase 9)
- pression disponible insuffisante : débit nul
- étage … : pression reçue différente de celle prévue par la répartition des étages (loi de l'ellipse ou répartition égale)
- étage … : loin du point nominal (rendement relatif de Flügel sous 50 %) ; coefficients ajustés sur de grosses turbines
- étage … : air reçu au-dessus de la pression nominale d'entrée (… bar), laminé
- étage … : air reçu sous la pression nominale d'entrée (… bar) ; calcul fait à la pression nominale (modèle à point fixe, voir le modèle « flugel »)

### `turbine` / `isentropique`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Shi 2024, Zhang S. 2025, #F34) : rendement isentropique constant ; accepte une pression d'entrée variable ;

**Fichier et fiches.** `caes/composants/turbine/__init__.py`, `caes/composants/turbine/rendement.py` ; fiches `formules.md#F34`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages |
| `debit_massique` | oui | kg/s | débit massique nominal |
| `T_sortie_min` | non | K | température de rejet sous laquelle on avertit (défaut 0 °C) |
| `pression_sortie_finale` | non | Pa | pression de sortie du dernier étage (répartition égale glissante) |
| `rendement_isentropique` | oui | - | rendement commun aux étages |
| `rendement_mecanique` | oui | - | rendement mécanique commun |
| `rendement_electrique` | oui | - | rendement de la génératrice |
| `etages.p_entree` | non | Pa | pression d'entrée nominale de l'étage |
| `etages.p_sortie` | non | Pa | pression de sortie (absente : répartition glissante) |
| `etages.T_entree_cible` | non | K | température visée avant l'étage (réchauffage) |
| `etages.rendement_mecanique` | non | - | rendement mécanique de l'étage |
| `etages.rendement_electrique` | non | - | rendement électrique de l'étage |
| `etages.rendement_isentropique` | non | - | rendement propre à l'étage |

**Machines du registre qui peuvent l'alimenter.** Turbine DEPRAG 3 étages (banc de Dormoy, tableau 9); Turbines TLP, TIP, THP (Tola); Turbines 1 à 3 (Shi); Turbine de Zhang S. (point nominal)

**Scénarios qui l'utilisent.** `validation/shi_100MW.yaml`, `variantes/decharge_pression_glissante.yaml`, `variantes/decharge_turbine_isentropique.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_humidite.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | rendement aller-retour | 67.64 | 65 % | -3.9 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | énergie produite par cycle | 600 | 545.3 MWh | -9.1 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | durée de décharge 10 → 4 MPa | 6 | 5.633 h | -6.1 % | écart expliqué |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | puissance électrique à 7 MPa | 20440 | 2.043e+04 kW | -0.0 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | puissance électrique à 7 MPa | 39800 | 3.958e+04 kW | -0.6 % | reproduit |
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | puissance électrique à 7 MPa | 39770 | 3.853e+04 kW | -3.1 % | reproduit |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : pression d'entrée au niveau de la sortie, aucune détente (étage inactif)
- étage … : air rejeté sous … °C : risque de givrage (humidité, phase 9)
- pression disponible insuffisante : débit nul
- étage … : pression reçue différente de celle prévue par la répartition des étages (loi de l'ellipse ou répartition égale)
- étage … : loin du point nominal (rendement relatif de Flügel sous 50 %) ; coefficients ajustés sur de grosses turbines
- étage … : air reçu au-dessus de la pression nominale d'entrée (… bar), laminé
- étage … : air reçu sous la pression nominale d'entrée (… bar) ; calcul fait à la pression nominale (modèle à point fixe, voir le modèle « flugel »)

### `turbine` / `polytropique_rendement`

**État : validé sur simulation publiée**.

**Ce que fait le modèle.** (Tola 2022, #F35) : rendement polytropique constant ; accepte une pression d'entrée variable ;

**Fichier et fiches.** `caes/composants/turbine/__init__.py`, `caes/composants/turbine/rendement.py` ; fiches `formules.md#F35`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages |
| `debit_massique` | oui | kg/s | débit massique nominal |
| `T_sortie_min` | non | K | température de rejet sous laquelle on avertit (défaut 0 °C) |
| `pression_sortie_finale` | non | Pa | pression de sortie du dernier étage (répartition égale glissante) |
| `rendement_polytropique` | oui | - | rendement commun aux étages |
| `rendement_mecanique` | oui | - | rendement mécanique commun |
| `rendement_electrique` | oui | - | rendement de la génératrice |
| `etages.p_entree` | non | Pa | pression d'entrée nominale de l'étage |
| `etages.p_sortie` | non | Pa | pression de sortie (absente : répartition glissante) |
| `etages.T_entree_cible` | non | K | température visée avant l'étage (réchauffage) |
| `etages.rendement_mecanique` | non | - | rendement mécanique de l'étage |
| `etages.rendement_electrique` | non | - | rendement électrique de l'étage |
| `etages.rendement_polytropique` | non | - | rendement propre à l'étage |

**Machines du registre qui peuvent l'alimenter.** Turbine DEPRAG 3 étages (banc de Dormoy, tableau 9); Turbines TLP, TIP, THP (Tola); Turbines 1 à 3 (Shi); Turbine de Zhang S. (point nominal)

**Scénarios qui l'utilisent.** `validation/tola_decharge_A.yaml`, `validation/tola_decharge_B.yaml`, `validation/tola_decharge_C.yaml`, `variantes/decharge_turbine_polytropique_rendement.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique produite sur 3 h (tableau 9) | 23.92 | 27.71 MWh | +15.8 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique maximale (début de décharge, tableau 9) | 8300 | 9616 kW | +15.8 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique produite sur 3 h (tableau 9) | 26.82 | 29.01 MWh | +8.2 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique maximale (début de décharge, tableau 9) | 9500 | 1.007e+04 kW | +6.0 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | énergie mécanique produite sur 3 h (tableau 9) | 28.48 | 30.32 MWh | +6.5 % | écart expliqué |
| Tola 2022, LT-ACAES de 10 MW (tableaux 1, 6 à 10) | simulation publiée | puissance mécanique maximale (début de décharge, tableau 9) | 10000 | 1.052e+04 kW | +5.2 % | écart expliqué |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : pression d'entrée au niveau de la sortie, aucune détente (étage inactif)
- étage … : air rejeté sous … °C : risque de givrage (humidité, phase 9)
- pression disponible insuffisante : débit nul
- étage … : pression reçue différente de celle prévue par la répartition des étages (loi de l'ellipse ou répartition égale)
- étage … : loin du point nominal (rendement relatif de Flügel sous 50 %) ; coefficients ajustés sur de grosses turbines
- étage … : air reçu au-dessus de la pression nominale d'entrée (… bar), laminé
- étage … : air reçu sous la pression nominale d'entrée (… bar) ; calcul fait à la pression nominale (modèle à point fixe, voir le modèle « flugel »)

### `turbine` / `flugel`

**État : testé, non validé**.

**Ce que fait le modèle.** (Zhang S. 2025, #F39) : rendement isentropique nominal corrigé hors du point nominal, débit imposé par la loi de l'ellipse (pression glissante réelle : le débit varie avec la pression du réservoir). Dans une chaîne, chaque étage est un maillon (``turbine.1``, ...) précédé des stockages de chaleur qui le réchauffent. La température nominale d'entrée ``T_entree_cible`` est la **cible** des réchauffeurs placés avant l'étage ; sans réchauffeur, l'étage reçoit l'air tel quel (pas d'appoint implicite).

**Fichier et fiches.** `caes/composants/turbine/__init__.py`, `caes/composants/turbine/flugel.py` ; fiches `formules.md#F39`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `etages` | oui | bloc | liste des étages |
| `debit_massique` | oui | kg/s | débit massique nominal |
| `T_sortie_min` | non | K | température de rejet sous laquelle on avertit (défaut 0 °C) |
| `pression_sortie_finale` | non | Pa | pression de sortie du dernier étage (répartition égale glissante) |
| `rendement_isentropique` | oui | - | rendement commun aux étages |
| `rendement_mecanique` | oui | - | rendement mécanique commun |
| `rendement_electrique` | oui | - | rendement de la génératrice |
| `t4` | oui | - | coefficient de chute de rendement de Flügel (F39) |
| `etages.p_entree` | non | Pa | pression d'entrée nominale de l'étage |
| `etages.p_sortie` | non | Pa | pression de sortie (absente : répartition glissante) |
| `etages.T_entree_cible` | non | K | température visée avant l'étage (réchauffage) |
| `etages.T_entree_nominale` | non | K | température du point nominal (Flügel) |
| `etages.rendement_mecanique` | non | - | rendement mécanique de l'étage |
| `etages.rendement_electrique` | non | - | rendement électrique de l'étage |
| `etages.rendement_isentropique` | non | - | rendement propre à l'étage |

**Machines du registre qui peuvent l'alimenter.** Turbine DEPRAG 3 étages (banc de Dormoy, tableau 9); Turbines TLP, TIP, THP (Tola); Turbines 1 à 3 (Shi); Turbine de Zhang S. (point nominal)

**Scénarios qui l'utilisent.** `variantes/decharge_flugel.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :

- étage … : pression d'entrée au niveau de la sortie, aucune détente (étage inactif)
- étage … : air rejeté sous … °C : risque de givrage (humidité, phase 9)
- pression disponible insuffisante : débit nul
- étage … : pression reçue différente de celle prévue par la répartition des étages (loi de l'ellipse ou répartition égale)
- étage … : loin du point nominal (rendement relatif de Flügel sous 50 %) ; coefficients ajustés sur de grosses turbines
- étage … : air reçu au-dessus de la pression nominale d'entrée (… bar), laminé
- étage … : air reçu sous la pression nominale d'entrée (… bar) ; calcul fait à la pression nominale (modèle à point fixe, voir le modèle « flugel »)

### `attente` / `pertes_statiques`

**État : testé, non validé**.

**Ce que fait le modèle.** pendant ``duree``, le réservoir d'air et les stockages de chaleur restent au repos ; seules leurs pertes thermiques vers l'ambiant agissent (formules.md#F12 pour le réservoir, #F29 et #F41 pour les cuves), avec la température extérieure du profil météo s'il y en a un. Les pertes dépendent du ``coefficient_perte`` ou du bloc ``isolation`` de chaque stockage.

**Fichier et fiches.** `caes/composants/attente/__init__.py` ; fiches `formules.md#F12`, `formules.md#F29`, `formules.md#F41`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `duree` | oui | s | durée de l'attente |
| `dt` | non | s | pas de temps des pertes statiques (défaut 10 min) |

**Machines du registre qui peuvent l'alimenter.** aucune (le type n'a pas de paramètre d'équipement au registre)

**Scénarios qui l'utilisent.** `A.yaml`, `B.yaml`, `C.yaml`, `D.yaml`, `D_hiver.yaml`, `E.yaml`, `exemples/centre_urgence/module.yaml`, `exemples/transport/transport.yaml`, `exemples/transport/transport_appoint.yaml`, `humidite/A_secheur_adsorption.yaml`, `humidite/A_separateur.yaml`, `humidite/A_separateur_appoint.yaml`, `humidite/B_secheur_adsorption.yaml`, `humidite/B_separateur.yaml`, `humidite/B_separateur_appoint.yaml`, `variantes/cycles_eau_sous_pression.yaml`, `variantes/cycles_gravier_isolant_14j.yaml`, `variantes/cycles_huile_deux_reservoirs.yaml`

**Tests qui le couvrent.** `test_analyse.py`, `test_assembleur.py`, `test_combinaisons.py`, `test_composants.py`, `test_integre.py`, `test_phase11.py`, `test_registre_lisible.py`, `test_tableau_de_bord.py`

**Validation.** Aucune ligne du tableau de bord ne désigne ce modèle.

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :


### `attente` / `sans_pertes`

**État : validé sur simulation publiée** ; réglage idéal, pas un équipement.

**Ce que fait le modèle.** le temps passe, rien ne change (isolation parfaite et réservoir sans échange) : l'hypothèse de la phase 5, utile comme borne. L'air comprimé ne perd pas son énergie utile en refroidissant (seule la chaleur stockée se perd) : c'est ce que les scénarios de transport (phase 11) mesurent.

**Fichier et fiches.** `caes/composants/attente/__init__.py` ; fiches `formules.md#F12`, `formules.md#F29`, `formules.md#F41`.

**Paramètres demandés** (unité SI après résolution ; `bloc.nom` pour un paramètre d'un sous-bloc) :

| Paramètre | Obligatoire | Unité | Description |
|---|---|---|---|
| `duree` | oui | s | durée de l'attente |

**Machines du registre qui peuvent l'alimenter.** aucune (le type n'a pas de paramètre d'équipement au registre)

**Scénarios qui l'utilisent.** `validation/shi_100MW.yaml`, `variantes/cycles_attente_sans_pertes_14j.yaml`

**Tests qui le couvrent.** `test_combinaisons.py`, `test_modeles_phase7.py`, `test_tableau_de_bord.py`

**Validation (tableau de bord).**

| Jeu | Nature | Grandeur | Référence | Simulé | Écart | Verdict |
|---|---|---|---|---|---|---|
| Shi 2024, A-CAES de 100 MW (prépublication non révisée ; tab | simulation publiée | rendement aller-retour | 67.64 | 65 % | -3.9 % | reproduit |

**Domaine de validité et avertissements du module** (textes de `avertir()`, parties variables en « … ») :


