# Le registre scientifique, lisible

*Généré par `python docs/generer_registre_md.py` depuis `data/registre/parametres.csv` et `references.csv` (ne pas éditer à la main). Chaque chiffre du simulateur est ici avec sa source, son unité, son niveau de preuve, sa catégorie et ceux qui s'en servent. Le suivi des modèles qui lisent ces entrées est dans `suivi-modeles.md`.*

## 1. La chaîne et les mots

```text
réseau électrique
   │
   ▼
moteur électrique ──► COMPRESSEUR (N étages à pistons)
                          │  après chaque étage :
                          ▼
                     REFROIDISSEUR ──► (STOCKAGE DE CHALEUR : cuve de
                          │             gravier, huile ou eau, qui garde
                          ▼             la chaleur de compression)
                       SÉCHEUR
                          │
                          ▼
                 RÉSERVOIR D'AIR (bouteilles ou caverne)
                          │       ◄── ATTENTE (le temps passe)
                          ▼
                 DÉTENDEUR (ou pression glissante)
                          │  avant chaque étage :
                          ▼
   (STOCKAGE DE CHALEUR qui réchauffe l'air) ──► TURBINE (N étages)
                                                     │
                                                     ▼
                                                génératrice ──► réseau
```

Il n'y a **pas d'hélice** : la turbine est une machine à air comprimé (ici
une DEPRAG à trois étages), et le compresseur est à pistons. Le **moteur**
du compresseur et la **génératrice** de la turbine n'existent pas comme
composants : ils ne sont aujourd'hui qu'un `rendement_electrique` par
machine ou par étage (question ouverte dans `JOURNAL.md`).

### Glossaire

- **compresseur** : machine qui pousse l'air dans un volume de plus en plus petit pour en monter la pression ; l'air chauffe en même temps (comme une pompe à vélo).
- **étage** : une des compressions (ou détentes) successives : on ne passe pas de 1 à 190 bar d'un coup, mais en quatre fois, avec un refroidissement entre chaque.
- **turbine** : machine qui laisse l'air se détendre à travers des aubes et récupère l'énergie sur un arbre ; l'air en sort froid.
- **détendeur** : vanne qui abaisse la pression du réservoir (190 bar) à celle que la turbine accepte (40 bar) sans produire de travail : l'énergie correspondante est perdue.
- **refroidisseur** : échangeur qui retire à l'air la chaleur de compression ; dans ce projet, cette chaleur peut être gardée dans une cuve pour réchauffer l'air avant la turbine.
- **sécheur** : appareil qui enlève la vapeur d'eau de l'air comprimé ; celui de Dormoy rejette 19 % de l'air pour se régénérer.
- **rendement isentropique** : rapport entre le travail idéal (sans frottement ni échange de chaleur) et le travail réel d'une machine ; 0,86 veut dire 14 % de pertes internes.
- **rendement polytropique** : même idée, mais défini étage par étage infinitésimal : il ne dépend pas du rapport de pression, ce qui le rend plus commode pour comparer des machines.
- **rendement mécanique** : part du travail qui traverse les paliers et les engrenages sans se perdre en frottement.
- **rendement électrique** : part de l'énergie qui traverse le moteur ou la génératrice sans se perdre en chaleur.
- **point nominal** : les conditions (pression, température, débit) pour lesquelles une machine a été conçue et où son rendement est garanti par le fabricant ; ailleurs, il baisse.
- **niveau de preuve** : d'où vient un chiffre : `mesure` (relevé sur une vraie machine), `fabricant` (fiche technique), `calibration` (ajusté pour reproduire une mesure), `simulation_publiee` (sorti d'un modèle d'un article), `calcul_personnel` (dérivé par nous d'autres chiffres), `hypothese` (choisi faute de donnée).
- **entrée et valeur de comparaison** : une **entrée** est un chiffre que le simulateur lit pour calculer (un rendement, un volume) ; une **valeur de comparaison** est un chiffre publié que le simulateur doit retrouver (une énergie, une durée) : elle ne sert jamais au calcul.

## 2. Résumé chiffré

377 paramètres, 26 références, 89 orphelins.

| Catégorie | Nombre | Ce que c'est |
|---|---|---|
| `equipement` | 130 | Entrées des modèles (caractéristiques des machines) |
| `resultat_publie` | 118 | Valeurs de comparaison (résultats publiés) |
| `cas_d_etude` | 41 | Cas d'étude (réglages d'un essai ou d'un cas d'article) |
| `comparaison` | 22 | Points de comparaison (batteries, diesel, coûts) |
| `propriete_physique` | 43 | Propriétés physiques et coefficients de corrélation |
| `hypothese` | 23 | Hypothèses du projet |

| Installation | Nombre |
|---|---|
| Banc d'essai de Dormoy et al. 2024 (ÉTS / Hydro-Québec, 190 bar, 45 kW) | 197 |
| Centrale LTA-CAES de Tola et al. 2022 (10 MW, simulation) | 66 |
| Centrale A-CAES de Shi et al. 2024 (100 MW, prépublication) | 53 |
| Générique (matériaux, air, eau, corrélations, hypothèses du projet) | 40 |
| Tesla Megapack (fiche 2020) | 8 |
| Génératrice Cat D100 GC (fiche 2020) | 7 |
| Système de Zhang S. et al. 2025 (vanne ON/OFF, tampon) | 6 |

| Composant | Nombre |
|---|---|
| Installation entière ou grandeur sans composant (`aucun`) | 92 |
| Turbine (`turbine`) | 76 |
| Compresseur (`compresseur`) | 56 |
| Réservoir d'air (`reservoir_air`) | 51 |
| Stockage de chaleur (`stockage_chaleur`) | 34 |
| Refroidisseurs (`refroidisseur`) | 22 |
| Détendeur (`detente`) | 14 |
| Matériaux (`materiau`) | 11 |
| Air et eau (propriétés) (`air`) | 8 |
| Ambiance (`ambiance`) | 7 |
| Sécheur (`secheur`) | 6 |

| Niveau de preuve | Nombre |
|---|---|
| `simulation_publiee` | 209 |
| `fabricant` | 83 |
| `mesure` | 36 |
| `hypothese` | 23 |
| `calibration` | 14 |
| `calcul_personnel` | 12 |

## 3. Entrées des modèles : les machines décrites

Ce sont les chiffres que le simulateur **lit** ; ils sont regroupés par installation, puis par équipement. La colonne « utilisé par » dit quels scénarios (`registre:<id>`) ou quels fichiers de code citent le paramètre ; « aucun » signale un orphelin (section 6).

### Banc d'essai de Dormoy et al. 2024 (ÉTS / Hydro-Québec, 190 bar, 45 kW)

#### Compresseur Sauer WP4351 Basic, 4 étages à pistons (banc de Dormoy, ÉTS)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `compresseur.marque_modele`<br>Compresseur : marque et modèle | Sauer WP4351 Basic |  |  | fabricant | dormoy2024supp (tableau 7) | **aucun** |
| `compresseur.puissance_arbre`<br>Puissance nominale à l'arbre du compresseur | 45 | kW |  | fabricant | dormoy2024supp (tableau 7 ; §2.1) | **aucun** |
| `compresseur.nb_etages`<br>Nombre d'étages de compression | 4 |  |  | fabricant | dormoy2024supp (tableau 7 ; §2.1) | **aucun** |
| `compresseur.pression_max_conception`<br>Pression maximale de conception du compresseur | 350 | bar |  | fabricant | dormoy2024supp (tableau 7 ; §2.1) | **aucun** |
| `compresseur.vitesse_rotation`<br>Vitesse de rotation du vilebrequin | 1782 | rpm | constante pendant la charge | fabricant | dormoy2024supp (tableau 7 ; §2.1) | **aucun** |
| `compresseur.cylindree_piston1`<br>Volume déplacé par le premier piston à chaque tour | 0.001609 | m3/tr |  | fabricant | dormoy2024supp (tableau 7) | **aucun** |
| `compresseur.debit_volumique_entree`<br>Débit volumique aspiré par l'étage 1 | 172.4 | m3/h | conditions d'aspiration | fabricant | dormoy2024 (§2.1 ; §3.1) | 29 scénario(s), 1 fichier(s) de code |
| `compresseur.debit_volumique_reel_115bar`<br>Débit volumique réel annoncé à 115 bar | 129.2 | m3/h | refoulement à 115 bar | fabricant | dormoy2024supp (tableau 7) | **aucun** |
| `compresseur.debit_volumique_reel_200bar`<br>Débit volumique réel annoncé à 200 bar | 125.4 | m3/h | refoulement à 200 bar | fabricant | dormoy2024supp (tableau 7) | **aucun** |
| `compresseur.rendement_electrique`<br>Rendement électrique du moteur du compresseur (plage) | 94 à 95 | % |  | fabricant | dormoy2024supp (tableau 7) | 29 scénario(s), 0 fichier(s) de code |
| `compresseur.rendement_volumetrique`<br>Rendement volumétrique moyen du compresseur | 83 | % | charge 1 → 190 bar | calcul_personnel | dormoy2024 (§3.1 ; tableau 7 (supp.)) | 29 scénario(s), 0 fichier(s) de code |
| `compresseur.debit_massique_entree_moyen`<br>Débit massique moyen à l'entrée du compresseur (point 1) | 0.052 | kg/s | charge 1 → 190 bar, état ambiant mesuré | mesure | dormoy2024 (§3.1) | dormoy_charge_1_190.yaml, dormoy_charge_55_190.yaml |
| `compresseur.debit_massique_sortie`<br>Débit massique à la sortie du compresseur (point 9) | 0.043 | kg/s | valeur annoncée par le fabricant, pas mesurée | fabricant | dormoy2024 (§3.1) | **aucun** |
| `compresseur.rapport_compression_etage1`<br>Rapport de compression moyen, étage 1 | 3.25 |  | stable pendant la charge | mesure | dormoy2024 (§3.1 ; fig. 8 ; tableau 7 (supp.)) | 29 scénario(s), 1 fichier(s) de code |
| `compresseur.rapport_compression_etage2`<br>Rapport de compression moyen, étage 2 | 3.75 |  | stable pendant la charge | mesure | dormoy2024 (§3.1 ; fig. 8 ; tableau 7 (supp.)) | 29 scénario(s), 1 fichier(s) de code |
| `compresseur.rapport_compression_etage3`<br>Rapport de compression, étage 3 (plage) | 3.54 à 4.44 |  | croît linéairement avec la pression du réservoir au-dessus de 60 bar | mesure | dormoy2024 (§3.1 ; fig. 8 ; tableau 7 (supp.)) | 25 scénario(s), 0 fichier(s) de code |
| `compresseur.rapport_compression_etage4`<br>Rapport de compression, étage 4 (plage) | 1.52 à 3.5 |  | croît linéairement avec la pression du réservoir au-dessus de 60 bar | mesure | dormoy2024 (§3.1 ; fig. 8) | **aucun** |
| `compresseur.indice_polytropique_etage1`<br>Indice polytropique calibré, étage 1 | 1.35 |  | charge 1 → 190 bar | calibration | dormoy2024 (tableau 2) | 25 scénario(s), 0 fichier(s) de code |
| `compresseur.indice_polytropique_etage2`<br>Indice polytropique calibré, étage 2 | 1.38 |  | charge 1 → 190 bar | calibration | dormoy2024 (tableau 2) | 25 scénario(s), 0 fichier(s) de code |
| `compresseur.indice_polytropique_etage3`<br>Indice polytropique calibré, étage 3 | 1.44 |  | charge 1 → 190 bar | calibration | dormoy2024 (tableau 2) | 25 scénario(s), 0 fichier(s) de code |
| `compresseur.indice_polytropique_etage4`<br>Indice polytropique calibré, étage 4 | 1.52 |  | charge 1 → 190 bar | calibration | dormoy2024 (tableau 2) | 25 scénario(s), 0 fichier(s) de code |
| `compresseur.rendement_mecanique`<br>Rendement mécanique calibré du compresseur (plage) | 69 à 74 | % | varie avec la pression du réservoir | calibration | dormoy2024 (tableau 2 ; §3.2) | 29 scénario(s), 0 fichier(s) de code |
| `compresseur.pression_refoulement_max`<br>Pression de refoulement maximale du compresseur pendant les essais (borne haute des lois calibrées) | 190 | bar | borne haute des lois linéaires en pression (rapport de l'étage 3, rendement mécanique, efficacité du refroidisseur 4) | calcul_personnel | dormoy2024 (§3.1 ; fig. 8 ; fig. 10) | 28 scénario(s), 0 fichier(s) de code |
| `compresseur.pression_refoulement_min`<br>Pression de refoulement minimale du compresseur (soupape de pression minimale avant le sécheur) | 66 | bar | pression de réservoir sous laquelle les rapports des étages 3 et 4 restent constants | calcul_personnel | dormoy2024 (§3.1 ; fig. 8) | 29 scénario(s), 2 fichier(s) de code |

#### Refroidisseurs intermédiaires air-air des 4 étages (banc de Dormoy)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `refroidisseur.nb_etages`<br>Nombre d'étages de refroidissement | 4 |  |  | fabricant | dormoy2024supp (tableau 7) | code : validation/tableau_de_bord.py (préfixe) |
| `refroidisseur.debit_volumique_air_froid`<br>Débit volumique de la source froide (air ambiant) du refroidisseur | 11000 | m3/h |  | fabricant | dormoy2024supp (tableau 7) | code : validation/tableau_de_bord.py (préfixe) |
| `refroidisseur.efficacite_etage1`<br>Efficacité NTU calibrée du refroidisseur, étage 1 | 82 | % | charge 1 → 190 bar | calibration | dormoy2024 (tableau 2) | 27 scénario(s), 1 fichier(s) de code |
| `refroidisseur.efficacite_etage2`<br>Efficacité NTU calibrée du refroidisseur, étage 2 | 85 | % | charge 1 → 190 bar | calibration | dormoy2024 (tableau 2) | 27 scénario(s), 1 fichier(s) de code |
| `refroidisseur.efficacite_etage3`<br>Efficacité NTU calibrée du refroidisseur, étage 3 | 88 | % | charge 1 → 190 bar | calibration | dormoy2024 (tableau 2) | 27 scénario(s), 1 fichier(s) de code |
| `refroidisseur.efficacite_etage4`<br>Efficacité NTU calibrée du refroidisseur, étage 4 (plage) | 74 à 85 | % | croît avec la pression du réservoir | calibration | dormoy2024 (tableau 2 ; §3.2) | 27 scénario(s), 1 fichier(s) de code |

#### Sécheur par adsorption (banc de Dormoy)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `secheur.efficacite`<br>Efficacité massique du sécheur par adsorption (débit sortant / entrant) | 81 | % | charge | mesure | dormoy2024 (§2.2.3 ; éq. 10) | 24 scénario(s), 1 fichier(s) de code |
| `secheur.perte_debit_fabricant`<br>Perte de débit annoncée par le fabricant du sécheur (plage) | 20 à 25 | % |  | fabricant | dormoy2024 (§2.1 ; §2.2.3) | **aucun** |
| `secheur.debit_massique_sortie`<br>Débit massique moyen à la sortie du sécheur (point 10), entrant dans les réservoirs | 0.032 | kg/s | charge 1 → 190 bar | mesure | dormoy2024 (§3.1) | dormoy_charge_1_190.yaml ; code : validation/dormoy_charge.py |

#### 20 bouteilles composites (8 × 320 L, 12 × 270 L, aluminium + fibre de carbone, banc de Dormoy)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `reservoir.nb_320L`<br>Nombre de réservoirs de 320 L | 8 |  |  | fabricant | dormoy2024 (§1 (contributions) ; éq. 11-12) | **aucun** |
| `reservoir.nb_270L`<br>Nombre de réservoirs de 270 L | 12 |  |  | fabricant | dormoy2024 (§1 (contributions) ; éq. 11-12) | **aucun** |
| `reservoir.volume_unitaire_320L`<br>Volume intérieur d'un réservoir de 320 L | 0.32 | m3 |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.volume_unitaire_270L`<br>Volume intérieur d'un réservoir de 270 L | 0.27 | m3 |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.volume_total`<br>Volume total du système de réservoirs (réservoir équivalent) | 5.86 | m3 |  | fabricant | dormoy2024 (§2.1 ; §3.1 ; §3.3) | 37 scénario(s), 4 fichier(s) de code |
| `reservoir.diametre_interieur`<br>Diamètre intérieur d'un réservoir (les deux modèles) | 0.372 | m |  | fabricant | dormoy2024supp (tableau 8) | analyse/B_rapide.yaml, analyse/D.yaml ; code : rapports/scenarios_centre_urgence.py |
| `reservoir.surface_interieure_320L`<br>Surface intérieure d'un réservoir de 320 L | 3.6 | m2 |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.surface_interieure_270L`<br>Surface intérieure d'un réservoir de 270 L | 3.06 | m2 |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.surface_equivalente_totale`<br>Surface d'échange du réservoir équivalent (éq. 12) | 65.52 | m2 |  | calcul_personnel | dormoy2024 (éq. 12 ; tableau 8 (supp.)) | 37 scénario(s), 1 fichier(s) de code |
| `reservoir.masse_320L`<br>Masse d'un réservoir de 320 L | 107 | kg |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.masse_270L`<br>Masse d'un réservoir de 270 L | 95 | kg |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.alu.epaisseur`<br>Épaisseur de la couche intérieure en aluminium 6061-T6 | 0.005 | m |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.alu.masse_320L`<br>Masse de la couche d'aluminium, réservoir de 320 L | 53 | kg |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.alu.masse_270L`<br>Masse de la couche d'aluminium, réservoir de 270 L | 45 | kg |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.fibre.epaisseur`<br>Épaisseur de la couche extérieure en fibre de carbone | 0.011 | m |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.fibre.masse_320L`<br>Masse de la couche de fibre de carbone, réservoir de 320 L | 54 | kg |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.fibre.masse_270L`<br>Masse de la couche de fibre de carbone, réservoir de 270 L | 50 | kg |  | fabricant | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.K_global`<br>Coefficient de transfert thermique global du réservoir équivalent (éq. 14) | 8.8 | W/m2K | charge | calibration | dormoy2024 (tableau 2 ; §3.2) | 37 scénario(s), 0 fichier(s) de code |
| `reservoir.h_conv_ext`<br>Coefficient de convection extérieur paroi-ambiant (éq. 21) | 2.47 | W/m2K | décharge | calibration | dormoy2024 (§3.2) | 37 scénario(s), 0 fichier(s) de code |
| `reservoir.h_conv_int`<br>Coefficient de convection intérieur air-paroi (éq. 21) | 25.42 | W/m2K | décharge | calibration | dormoy2024 (§3.2) | 37 scénario(s), 0 fichier(s) de code |
| `reservoir.capacite_thermique_paroi`<br>Capacité thermique totale des parois des 20 réservoirs | 1.767e+06 | J/K |  | calcul_personnel | dormoy2024supp (tableau 8) | 36 scénario(s), 0 fichier(s) de code |
| `reservoir.resistance_specifique_equivalente`<br>Résistance spécifique équivalente (σ_adm / ρ) de la paroi composite des réservoirs de Dormoy, déduite de leur masse | 385 (374 à 395) | kJ/kg | paroi mince, pression de service 300 bar, coefficient 2,25 | calibration | dormoy2024supp (tableau 8 (masse, diamètre, volume)) | analyse/B_rapide.yaml, analyse/D.yaml ; code : rapports/scenarios_centre_urgence.py |

#### Détendeur du banc de Dormoy (190 → 3 à 40 bar)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `detendeur.pression_sortie_min`<br>Pression de sortie minimale réglable du détendeur | 17 | bar |  | fabricant | dormoy2024 (§2.1) | **aucun** |
| `detendeur.pression_sortie_max`<br>Pression de sortie maximale réglable du détendeur | 275 | bar |  | fabricant | dormoy2024 (§2.1) | **aucun** |
| `detendeur.ecart_pression_min`<br>Écart de pression minimal entrée-sortie pour une sortie stable ; arrêt automatique sous ce seuil | 15 | bar | observation sur le banc | mesure | dormoy2024 (§2.1) | 26 scénario(s), 0 fichier(s) de code |

#### Turbine DEPRAG 3 étages (banc de Dormoy, tableau 9)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `turbine.etage1.pression_entree`<br>Turbine DEPRAG, étage 1 : Pression d'entrée | 40 | bar | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 21 scénario(s), 0 fichier(s) de code |
| `turbine.etage2.pression_entree`<br>Turbine DEPRAG, étage 2 : Pression d'entrée | 11 | bar | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage3.pression_entree`<br>Turbine DEPRAG, étage 3 : Pression d'entrée | 3 | bar | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 27 scénario(s), 0 fichier(s) de code |
| `turbine.etage1.pression_sortie`<br>Turbine DEPRAG, étage 1 : Pression de sortie | 11.5 | bar | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage2.pression_sortie`<br>Turbine DEPRAG, étage 2 : Pression de sortie | 3.5 | bar | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage3.pression_sortie`<br>Turbine DEPRAG, étage 3 : Pression de sortie | 1 | bar | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 27 scénario(s), 0 fichier(s) de code |
| `turbine.etage1.temperature_entree`<br>Turbine DEPRAG, étage 1 : Température d'entrée (réchauffage requis) | 130 | degC | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 36 scénario(s), 1 fichier(s) de code |
| `turbine.etage2.temperature_entree`<br>Turbine DEPRAG, étage 2 : Température d'entrée (réchauffage requis) | 90 | degC | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage3.temperature_entree`<br>Turbine DEPRAG, étage 3 : Température d'entrée (réchauffage requis) | 90 | degC | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 1 fichier(s) de code |
| `turbine.etage1.temperature_sortie`<br>Turbine DEPRAG, étage 1 : Température de sortie | 59.2 | degC | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage2.temperature_sortie`<br>Turbine DEPRAG, étage 2 : Température de sortie | 20.7 | degC | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage3.temperature_sortie`<br>Turbine DEPRAG, étage 3 : Température de sortie | 16 | degC | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage1.rapport_detente`<br>Turbine DEPRAG, étage 1 : Rapport de détente (p_sortie / p_entrée) | 0.29 |  | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage2.rapport_detente`<br>Turbine DEPRAG, étage 2 : Rapport de détente (p_sortie / p_entrée) | 0.32 |  | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage3.rapport_detente`<br>Turbine DEPRAG, étage 3 : Rapport de détente (p_sortie / p_entrée) | 0.34 |  | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage1.indice_polytropique`<br>Turbine DEPRAG, étage 1 : Indice polytropique calculé | 1.19 |  | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 18 scénario(s), 0 fichier(s) de code |
| `turbine.etage2.indice_polytropique`<br>Turbine DEPRAG, étage 2 : Indice polytropique calculé | 1.23 |  | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 18 scénario(s), 0 fichier(s) de code |
| `turbine.etage3.indice_polytropique`<br>Turbine DEPRAG, étage 3 : Indice polytropique calculé | 1.27 |  | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 23 scénario(s), 0 fichier(s) de code |
| `turbine.etage1.debit_massique`<br>Turbine DEPRAG, étage 1 : Débit massique nominal | 0.321 | kg/s | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 1 fichier(s) de code |
| `turbine.etage2.debit_massique`<br>Turbine DEPRAG, étage 2 : Débit massique nominal | 0.321 | kg/s | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage3.debit_massique`<br>Turbine DEPRAG, étage 3 : Débit massique nominal | 0.321 | kg/s | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 5 scénario(s), 0 fichier(s) de code |
| `turbine.etage1.rendement_mecanique`<br>Turbine DEPRAG, étage 1 : Rendement mécanique | 53 | % | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage2.rendement_mecanique`<br>Turbine DEPRAG, étage 2 : Rendement mécanique | 64 | % | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage3.rendement_mecanique`<br>Turbine DEPRAG, étage 3 : Rendement mécanique | 73 | % | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 27 scénario(s), 0 fichier(s) de code |
| `turbine.etage1.rendement_electrique`<br>Turbine DEPRAG, étage 1 : Rendement électrique de la génératrice | 90 | % | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage2.rendement_electrique`<br>Turbine DEPRAG, étage 2 : Rendement électrique de la génératrice | 91 | % | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 22 scénario(s), 0 fichier(s) de code |
| `turbine.etage3.rendement_electrique`<br>Turbine DEPRAG, étage 3 : Rendement électrique de la génératrice | 92 | % | conditions nominales | fabricant | dormoy2024supp (tableau 9) | 27 scénario(s), 0 fichier(s) de code |
| `turbine.etage1.puissance_mecanique`<br>Turbine DEPRAG, étage 1 : Puissance mécanique | 22.1 | kW | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage2.puissance_mecanique`<br>Turbine DEPRAG, étage 2 : Puissance mécanique | 22 | kW | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage3.puissance_mecanique`<br>Turbine DEPRAG, étage 3 : Puissance mécanique | 23.7 | kW | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage1.puissance_electrique`<br>Turbine DEPRAG, étage 1 : Puissance électrique | 20 | kW | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage2.puissance_electrique`<br>Turbine DEPRAG, étage 2 : Puissance électrique | 20.1 | kW | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.etage3.puissance_electrique`<br>Turbine DEPRAG, étage 3 : Puissance électrique | 21.8 | kW | conditions nominales | fabricant | dormoy2024supp (tableau 9) | **aucun** |
| `turbine.puissance_electrique_totale`<br>Puissance électrique totale des 3 étages de turbine | 62 | kW | avec réchauffage 130/90/90 °C | fabricant | dormoy2024 (§2.1) | code : validation/dormoy_decharge.py |

### Centrale LTA-CAES de Tola et al. 2022 (10 MW, simulation)

#### Cuves de gravier TES-LP, TES-IP, TES-HP (Tola, cas C)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `tola.tes_lp.diametre`<br>Cuve TES-LP (cas C) : diamètre | 5.2 | m |  | simulation_publiee | tola2022 (tableau 8) | code : validation/lit_gravier.py, validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes_lp.rapport_hauteur_diametre`<br>Cuve TES-LP : rapport hauteur / diamètre | 2 |  |  | simulation_publiee | tola2022 (tableau 8 ; §3.3 (« an aspect ratio of 2 was set »)) | code : validation/lit_gravier.py, validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes_lp.volume`<br>Cuve TES-LP : volume | 220.8 | m3 |  | simulation_publiee | tola2022 (tableau 8) | code : validation/tableau_de_bord.py (préfixe) |
| `tola.tes_lp.pression_charge`<br>Cuve TES-LP : pression en charge | 3.9 | bar |  | simulation_publiee | tola2022 (tableau 4) | code : validation/lit_gravier.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes_ip.pression_charge`<br>Cuve TES-IP : pression en charge | 11.9 | bar |  | simulation_publiee | tola2022 (tableau 4) | code : validation/lit_gravier.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes_hp.pression_charge`<br>Cuve TES-HP : pression en charge | 36.8 | bar |  | simulation_publiee | tola2022 (tableau 4) | code : validation/lit_gravier.py, validation/tableau_de_bord.py (préfixe) |
| `tola.huile.cp`<br>Chaleur massique de l'huile thermique Therminol 66 (conditions ambiantes) | 1494 | J/kgK | à l'ambiant ; croît avec la température | simulation_publiee | tola2022 (tableau 2) | 1 scénario(s), 2 fichier(s) de code |

#### Compresseurs CLP, CIP, CHP, CVHP (centrale LTA-CAES de Tola, 10 MW)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `tola.compresseur.rendement_polytropique`<br>Rendement polytropique des compresseurs (CLP, CIP, CHP, CVHP au point nominal) | 0.88 |  | turbomachines commerciales (réf. [21] de Tola) | simulation_publiee | tola2022 (tableau 1 ; §2.1) | 2 scénario(s), 2 fichier(s) de code |
| `tola.compresseur.CLP.rapport`<br>Rapport de pression du compresseur basse pression (CLP) | 3.8 |  |  | simulation_publiee | tola2022 (tableau 1) | code : validation/tableau_de_bord.py (préfixe) |
| `tola.compresseur.CIP.rapport`<br>Rapport de pression du compresseur moyenne pression (CIP) | 3.1 |  |  | simulation_publiee | tola2022 (tableau 1) | code : validation/tableau_de_bord.py (préfixe) |
| `tola.compresseur.CHP.rapport`<br>Rapport de pression du compresseur haute pression (CHP) | 3.1 |  |  | simulation_publiee | tola2022 (tableau 1) | code : validation/tableau_de_bord.py (préfixe) |

#### Turbines TLP, TIP, THP (Tola)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `tola.turbine.rendement_polytropique`<br>Rendement polytropique des trois turbines | 0.86 |  |  | simulation_publiee | tola2022 (tableau 6) | 4 scénario(s), 2 fichier(s) de code |
| `tola.turbine.debit`<br>Débit massique d'air des turbines | 24.5 | kg/s |  | simulation_publiee | tola2022 (tableau 10) | 3 scénario(s), 1 fichier(s) de code |

#### (Installation entière ou grandeur sans composant, sans équipement désigné)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `tola.rendement_moteur_generateur`<br>Rendement du moteur et de la génératrice (mécanique → électrique) | 0.97 |  |  | simulation_publiee | tola2022 (§4) | 4 scénario(s), 2 fichier(s) de code |

#### Échangeurs air / air et air / huile à pincement (Tola, cas A et B)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `tola.pincement_air`<br>Écart minimal de température des échangeurs air / air (cas A) | 20 | K |  | simulation_publiee | tola2022 (tableau 2 ; §2.1) | 2 scénario(s), 2 fichier(s) de code |
| `tola.pincement_huile`<br>Écart minimal de température des échangeurs air / huile (cas B) | 10 | K |  | simulation_publiee | tola2022 (tableau 2 ; §2.1) | 1 scénario(s), 2 fichier(s) de code |

#### Caverne de Tola (6 500 m³)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `tola.cave.pression_min`<br>Pression minimale de la caverne | 64 | bar |  | simulation_publiee | tola2022 (§2.2) | 4 scénario(s), 1 fichier(s) de code |
| `tola.cave.pression_max`<br>Pression maximale de la caverne | 100 | bar |  | simulation_publiee | tola2022 (§2.2) | 4 scénario(s), 2 fichier(s) de code |
| `tola.cave.volume`<br>Volume de la caverne | 6500 | m3 |  | simulation_publiee | tola2022 (§3.2) | 4 scénario(s), 1 fichier(s) de code |

### Centrale A-CAES de Shi et al. 2024 (100 MW, prépublication)

#### Compresseurs 1 à 4 (centrale A-CAES de Shi, 100 MW)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `shi.compresseur.rendement_isentropique`<br>Rendement isentropique des compresseurs | 0.86 |  |  | simulation_publiee | shi2024 (tableau 4) | 3 scénario(s), 2 fichier(s) de code |

#### Turbines 1 à 3 (Shi)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `shi.turbine.rendement_isentropique`<br>Rendement isentropique des turbines | 0.9 |  |  | simulation_publiee | shi2024 (tableau 4) | 3 scénario(s), 2 fichier(s) de code |

#### (Installation entière ou grandeur sans composant, sans équipement désigné)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `shi.rendement_mecanique`<br>Rendement mécanique des compresseurs et des turbines | 0.99 |  |  | simulation_publiee | shi2024 (tableau 4) | 5 scénario(s), 3 fichier(s) de code |
| `shi.rendement_electrique`<br>Rendement électrique des moteurs et des génératrices | 0.98 |  |  | simulation_publiee | shi2024 (tableau 4) | 5 scénario(s), 3 fichier(s) de code |

#### Échangeurs à eau sous pression (Shi)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `shi.pincement`<br>Écart minimal de température (PPTD) des réchauffeurs et des refroidisseurs | 10 | K |  | simulation_publiee | shi2024 (tableau 4) | 3 scénario(s), 2 fichier(s) de code |
| `shi.perte_charge_echangeur`<br>Perte de charge dans chaque échangeur | 0.4 | bar |  | simulation_publiee | shi2024 (tableau 4) | 2 scénario(s), 2 fichier(s) de code |

#### Réservoir d'air isochore de 118 000 m³ (Shi)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `shi.perte_charge_entree_reservoir`<br>Surpression requise à l'entrée du réservoir d'air | 2 | bar |  | simulation_publiee | shi2024 (tableau 4 ; §4) | 2 scénario(s), 2 fichier(s) de code |
| `shi.reservoir.pression_min`<br>Pression minimale du réservoir d'air (réservoir isochore adiabatique) | 40 | bar |  | simulation_publiee | shi2024 (tableau 4) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.reservoir.pression_max`<br>Pression maximale du réservoir d'air | 100 | bar |  | simulation_publiee | shi2024 (tableau 4) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.reservoir.volume`<br>Volume du réservoir d'air | 118000 | m3 |  | simulation_publiee | shi2024 (tableau 5 ; §5) | 1 scénario(s), 2 fichier(s) de code |

#### Réservoirs d'eau chaude et froide sous pression (Shi)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `shi.T_eau_froide`<br>Température de l'eau froide à l'entrée des refroidisseurs | 30 | degC |  | simulation_publiee | shi2024 (tableau 4) | 1 scénario(s), 2 fichier(s) de code |
| `shi.eau.pression`<br>Pression des réservoirs d'eau chaude et froide | 18 | bar |  | simulation_publiee | shi2024 (figure 7) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.eau.T_chaud`<br>Température de l'eau chaude stockée | 190 | degC |  | simulation_publiee | shi2024 (figure 7) | code : validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `shi.eau.volume_chaud`<br>Volume du réservoir d'eau chaude | 4783.5 | m3 |  | simulation_publiee | shi2024 (tableau 5) | code : validation/tableau_de_bord.py (préfixe) |
| `shi.eau.volume_froid`<br>Volume du réservoir d'eau froide | 4208.8 | m3 |  | simulation_publiee | shi2024 (tableau 5) | code : validation/tableau_de_bord.py (préfixe) |

### Système de Zhang S. et al. 2025 (vanne ON/OFF, tampon)

#### Turbine de Zhang S. (point nominal)

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `zhangS.turbine.rendement_isentropique`<br>Rendement isentropique de la turbine au point nominal | 0.88 |  | turbine de 10 MW | simulation_publiee | zhangS2025 (§4.1.1) | variantes/decharge_flugel.yaml ; code : scenarios/variantes/generer_variantes.py |
| `zhangS.turbine.T_entree`<br>Température d'entrée de la turbine au point nominal | 336.88 | K |  | simulation_publiee | zhangS2025 (§4.1.1) | **aucun** |
| `zhangS.turbine.pression_entree`<br>Pression d'entrée de la turbine au point nominal | 70 | bar |  | simulation_publiee | zhangS2025 (§4.1.1 ; §4.1.2) | **aucun** |

#### Caverne de Zhang S.

| Paramètre | Valeur | Unité | Conditions | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `zhangS.reservoir.pression_max`<br>Pression maximale de la caverne | 100 | bar |  | simulation_publiee | zhangS2025 (§4.1.1) | **aucun** |

## 4. Valeurs de comparaison (résultats publiés)

Ces chiffres sont **publiés par les articles** et servent à vérifier le simulateur : ils ne sont jamais lus pour calculer. Quand le tableau de bord de validation (`rapports/validation/tableau_de_bord.md`) compare l'un d'eux, la dernière colonne donne le verdict.

### Banc d'essai de Dormoy et al. 2024 (ÉTS / Hydro-Québec, 190 bar, 45 kW)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Tableau de bord |
|---|---|---|---|---|---|---|
| `essai_charge.duree`<br>Durée de l'essai de charge complet | 10 | h | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | tableau de bord : « durée 1 → 190 bar » → reproduit (-1.1 %) |
| `essai_charge.energie_consommee`<br>Énergie électrique consommée, essai de charge | 396 | kWh | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | tableau de bord : « énergie électrique 1 → 190 bar » → reproduit (-2.5 %) |
| `essai_charge.puissance_moyenne`<br>Puissance électrique moyenne, essai de charge | 39 | kW | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | tableau de bord : « puissance moyenne » → reproduit (+0.2 %) |
| `essai_decharge.pression_arret`<br>Pression du réservoir à l'arrêt de l'essai de décharge | 50 | bar | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | – |
| `essai_decharge.duree`<br>Durée de l'essai de décharge | 38 | min | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | tableau de bord : « durée 190 → 50 bar (2,56 m³, 0,148 kg/s) » → reproduit (-1.9 %) |
| `essai_decharge.debit_massique`<br>Débit massique moyen mesuré au débitmètre, essai de décharge | 0.148 | kg/s | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | – |
| `dormoy_modele.charge.MAPE_max`<br>MAPE maximal du modèle de Dormoy sur la charge (tous paramètres) | 3.58 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (tableau 3) | – |
| `dormoy_modele.charge.T_etage4.RMSE_calibre`<br>RMSE de la température de sortie de l'étage 4 après calibration | 2.83 | degC | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.2 ; fig. 9) | – |
| `dormoy_modele.charge.T_etage4.MAPE_calibre`<br>MAPE de la température de sortie de l'étage 4 après calibration | 1.9 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.2 ; fig. 9) | – |
| `dormoy_modele.decharge.MAPE_max_reservoir`<br>MAPE maximal du modèle de Dormoy sur la décharge (réservoir) | 1.1 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (tableau 4) | – |
| `dormoy_modele.decharge.MAPE_detendeur_isenthalpique`<br>MAPE de la température de sortie du détendeur, modèle isenthalpique | 0.39 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (tableau 4) | tableau de bord : « puissance moyenne » → reproduit (+0.2 %) |
| `dormoy_modele.decharge.MAPE_detendeur_cheayb`<br>MAPE de la température de sortie du détendeur, modèle de Cheayb | 0.21 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (tableau 4) | – |
| `cas_base.energie_produite`<br>Énergie produite, cas de base simulé (1 étage, sans réchauffage, 190 bar, 5,86 m3) | 16.93 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3) | tableau de bord : « énergie produite (cas de base) » → non expliqué (-15.3 %) |
| `cas_base.energie_consommee`<br>Énergie consommée, cas de base simulé | 366.75 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3) | – |
| `cas_base.rte_annonce`<br>Rendement aller-retour annoncé pour le cas de base | 4.3 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3) | – |
| `cas_base.rte_recalcule`<br>Rendement aller-retour recalculé pour le cas de base | 4.6 | % | Installation entière ou grandeur sans composant | calcul_personnel | dormoy2024 (§3.3) | – |
| `cas_Tamb.debit_massique_-15C`<br>Débit massique de charge à -15 °C | 0.065 | kg/s | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1 ; fig. 11) | – |
| `cas_Tamb.debit_massique_25C`<br>Débit massique de charge à 25 °C | 0.056 | kg/s | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1 ; fig. 11) | – |
| `cas_Tamb.duree_charge_25C`<br>Durée de charge à 25 °C | 595 | min | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1) | – |
| `cas_Tamb.energie_produite_prechauffe_-15C`<br>Énergie produite avec réchauffage à -15 °C | 27 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1 ; fig. 12) | – |
| `cas_Tamb.energie_produite_prechauffe_25C`<br>Énergie produite avec réchauffage à 25 °C | 22 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1 ; fig. 12) | – |
| `cas_Tamb.rte_prechauffe_-15C`<br>RTE avec réchauffage à -15 °C | 6.3 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1 ; fig. 12) | – |
| `cas_Tamb.rte_prechauffe_25C`<br>RTE avec réchauffage à 25 °C | 5.4 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1 ; fig. 12) | – |
| `cas_pmax.puissance_compresseur_300bar`<br>Puissance du compresseur à 300 bar | 48 | kW | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.2) | – |
| `cas_pmax.optimum_prechauffe`<br>Pression maximale optimale, système avec réchauffage | 150 | bar | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.2 ; fig. 13) | – |
| `cas_pmax.optimum_sans_prechauffage`<br>Pression maximale optimale, système sans réchauffage | 125 | bar | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.2 ; fig. 13) | – |
| `cas_n.energie_produite_n1_sans`<br>Énergie produite avec indice polytropique 1 (isotherme), sans réchauffage | 17.9 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.3 ; fig. 15) | – |
| `cas_n.energie_produite_n1_avec`<br>Énergie produite avec indice polytropique 1, avec réchauffage | 22.8 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.3 ; fig. 15) | – |
| `cas_n.rte_n1_avec`<br>RTE avec indice polytropique 1 et réchauffage | 7.5 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.3) | – |
| `cas_n.puissance_compresseur_n1`<br>Puissance du compresseur avec indice polytropique 1 (borne haute) | 36 | kW | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.3 ; fig. 14) | – |
| `cas_etages.energie_consommee_1etage`<br>Énergie de charge avec turbine à 1 étage (pression de travail minimale basse) | 380 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.4) | – |
| `cas_etages.energie_consommee_3etages`<br>Énergie de charge avec turbine à 3 étages (recharge depuis ~55 bar) | 290 | kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.4) | – |
| `cas_etages.rte_1etage_prechauffe`<br>RTE avec 1 étage et réchauffage | 5.5 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.4 ; fig. 16) | tableau de bord : « rendement aller-retour (fig. 16) » → reproduit (-2.2 %) |
| `cas_etages.rte_3etages_prechauffe`<br>RTE avec 3 étages et réchauffage | 16 | % | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.4 ; fig. 16 ; §4) | tableau de bord : « température de sortie » → reproduit (-9.1 %) |
| `turbine.etage1.puissance_chaleur_requise`<br>Puissance thermique requise pour réchauffer l'air avant la turbine 1 (plage) | 33.5 à 38 | kW | Turbine | simulation_publiee | dormoy2024 (tableau 5) | – |
| `turbine.etage2.puissance_chaleur_requise`<br>Puissance thermique requise pour réchauffer l'air avant la turbine 2 | 9.6 | kW | Turbine | simulation_publiee | dormoy2024 (tableau 5) | tableau de bord : « chaleur rendue par cycle stable (tableau 8) » → reproduit (-1.6 %) |
| `turbine.etage3.puissance_chaleur_requise`<br>Puissance thermique requise pour réchauffer l'air avant la turbine 3 | 22.5 | kW | Turbine | simulation_publiee | dormoy2024 (tableau 5) | – |
| `turbine.etage1.energie_chaleur_requise`<br>Énergie thermique requise avant la turbine 1, sur la décharge | 24.8 | kWh | Turbine | simulation_publiee | dormoy2024 (tableau 5) | – |
| `turbine.etage2.energie_chaleur_requise`<br>Énergie thermique requise avant la turbine 2, sur la décharge | 6.4 | kWh | Turbine | simulation_publiee | dormoy2024 (tableau 5) | – |
| `turbine.etage3.energie_chaleur_requise`<br>Énergie thermique requise avant la turbine 3, sur la décharge | 15 | kWh | Turbine | simulation_publiee | dormoy2024 (tableau 5) | – |
| `turbine.energie_chaleur_requise_totale`<br>Énergie thermique totale requise par la turbine à 3 étages | 46.2 | kWh | Turbine | simulation_publiee | dormoy2024 (tableau 5 ; §3.3.5) | tableau de bord : « chaleur de réchauffage (tableau 5 : 46,2 kWh) » → reproduit (-3.5 %) |
| `decharge_3etages.duree`<br>Durée de la décharge simulée avec 3 étages | 40 | min | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.5) | tableau de bord : « durée 190 → 55 bar » → écart expliqué (-6.1 %) |
| `refroidisseur.etage1.puissance_chaleur_sup130`<br>Puissance thermique récupérable au-dessus de 130 °C, refroidisseur 1 | 1.9 | kW | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.etage1.energie_chaleur_sup130`<br>Énergie thermique récupérable au-dessus de 130 °C, refroidisseur 1 | 12.5 | kWh | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.etage2.puissance_chaleur_sup130`<br>Puissance thermique récupérable au-dessus de 130 °C, refroidisseur 2 | 3.8 | kW | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.etage2.energie_chaleur_sup130`<br>Énergie thermique récupérable au-dessus de 130 °C, refroidisseur 2 | 23.4 | kWh | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.etage3.puissance_chaleur_sup130`<br>Puissance thermique récupérable au-dessus de 130 °C, refroidisseur 3 | 5 | kW | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.etage3.energie_chaleur_sup130`<br>Énergie thermique récupérable au-dessus de 130 °C, refroidisseur 3 | 30 | kWh | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.etage4.puissance_chaleur_sup130`<br>Puissance thermique récupérable au-dessus de 130 °C, refroidisseur 4 | 3.5 | kW | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.etage4.energie_chaleur_sup130`<br>Énergie thermique récupérable au-dessus de 130 °C, refroidisseur 4 | 6.3 | kWh | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6) | – |
| `refroidisseur.energie_chaleur_sup130_totale`<br>Énergie thermique totale récupérable au-dessus de 130 °C (4 refroidisseurs) | 72.2 | kWh | Refroidisseurs | simulation_publiee | dormoy2024 (tableau 6 ; §3.3.5) | tableau de bord : « chaleur rejetée au-dessus de 130 °C » → écart expliqué (-8.1 %) |
| `refroidisseur.energie_chaleur_totale`<br>Énergie thermique totale rejetée par les 4 refroidisseurs (toutes températures) | 189.2 | kWh | Refroidisseurs | simulation_publiee | dormoy2024 (§3.3.5) | tableau de bord : « chaleur rejetée 55 → 190 bar » → reproduit (+1.3 %) |
| `charge_55_190.duree`<br>Durée de la charge simulée de 55 à 190 bar | 6.8 | h | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.5) | tableau de bord : « durée 55 → 190 bar » → reproduit (+0.9 %) |
| `fig18.T_sortie_etage3_max`<br>Température maximale de sortie de l'étage 3 (lecture de la fig. 18) | 200 | degC | Compresseur | mesure | dormoy2024 (§3.3.5 ; fig. 18) | – |
| `fig18.T_sortie_etages1a3_min`<br>Température de sortie des étages 1 à 3 (lecture de la fig. 18, borne basse) | 150 | degC | Compresseur | mesure | dormoy2024 (§3.3.5 ; fig. 18) | – |

### Centrale LTA-CAES de Tola et al. 2022 (10 MW, simulation)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Tableau de bord |
|---|---|---|---|---|---|---|
| `tola.tes_lp.energie_stockee`<br>Cuve TES-LP : énergie stockée | 9.6 | MWh | Stockage de chaleur | simulation_publiee | tola2022 (tableau 8) | tableau de bord : « chaleur rendue par cycle stable (tableau 8) » → reproduit (-1.6 %) |
| `tola.tes_ip.energie_stockee`<br>Cuve TES-IP : énergie stockée | 9.54 | MWh | Stockage de chaleur | simulation_publiee | tola2022 (tableau 8) | tableau de bord : « chaleur rendue par cycle stable (tableau 8) » → reproduit (-0.2 %) |
| `tola.tes_hp.energie_stockee`<br>Cuve TES-HP : énergie stockée | 9.54 | MWh | Stockage de chaleur | simulation_publiee | tola2022 (tableau 8) | tableau de bord : « chaleur rendue par cycle stable (tableau 8) » → reproduit (-0.2 %) |
| `tola.tes.nb_cycles_stabilisation`<br>Nombre de cycles simulés jusqu'au régime stable | 20 |  | Stockage de chaleur | simulation_publiee | tola2022 (§3.3) | tableau de bord : « puissance électrique » → reproduit (+1.1 %) |
| `tola.tes.fraction_sortie_constante`<br>Fraction de la charge ou de la décharge pendant laquelle la température de sortie reste constante | 0.67 |  | Stockage de chaleur | simulation_publiee | tola2022 (§3.3 ; fig. 4) | – |
| `tola.rte.cas_A`<br>Rendement aller-retour, cas A (air) | 0.566 |  | Installation entière ou grandeur sans composant | simulation_publiee | tola2022 (tableau 10) | – |
| `tola.rte.cas_B`<br>Rendement aller-retour, cas B (huile) | 0.635 |  | Installation entière ou grandeur sans composant | simulation_publiee | tola2022 (tableau 10) | – |
| `tola.rte.cas_C`<br>Rendement aller-retour, cas C (gravier direct) | 0.674 |  | Installation entière ou grandeur sans composant | simulation_publiee | tola2022 (tableau 10) | tableau de bord : « rendement aller-retour (tableau 10, 0,97 des deux côtés) » → écart expliqué (+5.5 %) |
| `tola.compresseur.CLP.puissance`<br>Puissance électrique du compresseur CLP (constante pendant la charge) | 1980 | kW | Compresseur | simulation_publiee | tola2022 (tableau 7) | tableau de bord : « puissance mécanique moyenne (tableau 7) » → reproduit (-2.4 %) |
| `tola.compresseur.CLP.energie`<br>Énergie électrique du compresseur CLP sur la charge de 6 h | 11.9 | MWh | Compresseur | simulation_publiee | tola2022 (tableau 7) | – |
| `tola.compresseur.CIP.puissance`<br>Puissance électrique du compresseur CIP (constante pendant la charge) | 1730 | kW | Compresseur | simulation_publiee | tola2022 (tableau 7) | tableau de bord : « puissance mécanique moyenne (tableau 7) » → reproduit (-2.6 %) |
| `tola.compresseur.CIP.energie`<br>Énergie électrique du compresseur CIP sur la charge de 6 h | 10.38 | MWh | Compresseur | simulation_publiee | tola2022 (tableau 7) | – |
| `tola.compresseur.CHP.puissance`<br>Puissance électrique du compresseur CHP (constante pendant la charge) | 1720 | kW | Compresseur | simulation_publiee | tola2022 (tableau 7) | tableau de bord : « puissance mécanique moyenne (tableau 7) » → reproduit (-2.1 %) |
| `tola.compresseur.CHP.energie`<br>Énergie électrique du compresseur CHP sur la charge de 6 h | 10.31 | MWh | Compresseur | simulation_publiee | tola2022 (tableau 7) | – |
| `tola.compresseur.CVHP.puissance`<br>Puissance électrique du compresseur très haute pression (CVHP), de 6,4 à 10 MPa | 790 à 1550 | kW | Compresseur | simulation_publiee | tola2022 (tableau 7) | – |
| `tola.compresseur.CVHP.energie`<br>Énergie électrique du compresseur CVHP sur la charge | 7.16 | MWh | Compresseur | simulation_publiee | tola2022 (tableau 7) | tableau de bord : « énergie mécanique sur la charge (tableau 7) » → écart expliqué (+16.3 %) |
| `tola.compresseur.energie_totale`<br>Énergie électrique totale de la chaîne de compression (6 h) | 39.76 | MWh | Compresseur | simulation_publiee | tola2022 (tableau 7 ; tableau 10) | tableau de bord : « énergie mécanique totale (tableau 7) » → reproduit (+0.9 %) |
| `tola.turbine.T_entree_cas_A`<br>Température d'entrée nominale des turbines, cas A | 130 | degC | Turbine | simulation_publiee | tola2022 (tableau 6) | – |
| `tola.turbine.energie_cas_A`<br>Énergie électrique produite par les trois turbines sur 3 h, cas A | 23.92 | MWh | Turbine | simulation_publiee | tola2022 (tableau 9 ; tableau 10) | tableau de bord : « énergie mécanique produite sur 3 h (tableau 9) » → écart expliqué (+15.8 %) |
| `tola.turbine.puissance_max_cas_A`<br>Puissance électrique maximale des trois turbines (début de décharge), cas A | 8300 | kW | Turbine | simulation_publiee | tola2022 (tableau 9 ; tableau 10) | tableau de bord : « puissance mécanique maximale (début de décharge, tableau 9) » → écart expliqué (+15.8 %) |
| `tola.turbine.T_entree_cas_B`<br>Température d'entrée nominale des turbines, cas B | 150 | degC | Turbine | simulation_publiee | tola2022 (tableau 6) | – |
| `tola.turbine.energie_cas_B`<br>Énergie électrique produite par les trois turbines sur 3 h, cas B | 26.82 | MWh | Turbine | simulation_publiee | tola2022 (tableau 9 ; tableau 10) | tableau de bord : « énergie mécanique produite sur 3 h (tableau 9) » → écart expliqué (+8.2 %) |
| `tola.turbine.puissance_max_cas_B`<br>Puissance électrique maximale des trois turbines (début de décharge), cas B | 9500 | kW | Turbine | simulation_publiee | tola2022 (tableau 9 ; tableau 10) | tableau de bord : « puissance mécanique maximale (début de décharge, tableau 9) » → écart expliqué (+6.0 %) |
| `tola.turbine.T_entree_cas_C`<br>Température d'entrée nominale des turbines, cas C | 170 | degC | Turbine | simulation_publiee | tola2022 (tableau 6) | – |
| `tola.turbine.energie_cas_C`<br>Énergie électrique produite par les trois turbines sur 3 h, cas C | 28.48 | MWh | Turbine | simulation_publiee | tola2022 (tableau 9 ; tableau 10) | tableau de bord : « énergie mécanique produite sur 3 h (tableau 9) » → écart expliqué (+6.5 %) |
| `tola.turbine.puissance_max_cas_C`<br>Puissance électrique maximale des trois turbines (début de décharge), cas C | 10000 | kW | Turbine | simulation_publiee | tola2022 (tableau 9 ; tableau 10) | tableau de bord : « puissance mécanique maximale (début de décharge, tableau 9) » → écart expliqué (+5.2 %) |
| `tola.turbine.THP.energie_cas_C`<br>Énergie produite par la turbine THP, cas C | 9.41 | MWh | Turbine | simulation_publiee | tola2022 (tableau 9) | – |
| `tola.turbine.TIP.energie_cas_C`<br>Énergie produite par la turbine TIP, cas C | 9.53 | MWh | Turbine | simulation_publiee | tola2022 (tableau 9) | – |
| `tola.turbine.TLP.energie_cas_C`<br>Énergie produite par la turbine TLP, cas C | 9.54 | MWh | Turbine | simulation_publiee | tola2022 (tableau 9) | tableau de bord : « chaleur rendue par cycle stable (tableau 8) » → reproduit (-0.2 %) |
| `tola.cave.masse_min`<br>Masse d'air dans la caverne à la pression minimale | 470 | t | Réservoir d'air | simulation_publiee | tola2022 (§3.2) | – |
| `tola.cave.masse_max`<br>Masse d'air dans la caverne en fin de charge | 735 | t | Réservoir d'air | simulation_publiee | tola2022 (§3.2) | – |
| `tola.cave.T_min`<br>Température minimale de l'air dans la caverne | 15 | degC | Réservoir d'air | simulation_publiee | tola2022 (§2.2) | – |
| `tola.cave.T_max`<br>Température maximale de l'air dans la caverne | 55 | degC | Réservoir d'air | simulation_publiee | tola2022 (§2.2) | – |
| `tola.rte.energie_decharge_cas_C`<br>Énergie produite, cas C (tableau 10) | 28.5 | MWh | Installation entière ou grandeur sans composant | simulation_publiee | tola2022 (tableau 10) | – |

### Centrale A-CAES de Shi et al. 2024 (100 MW, prépublication)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Tableau de bord |
|---|---|---|---|---|---|---|
| `shi.rte`<br>Rendement aller-retour au point de conception | 0.6764 |  | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (tableau 5 ; §5) | tableau de bord : « rendement aller-retour » → reproduit (-3.9 %) |
| `shi.compresseur.puissance_1`<br>Puissance électrique du compresseur 1 quand le réservoir est à 7 MPa | 36230 | kW | Compresseur | simulation_publiee | shi2024 (§5 ; figure 7) | tableau de bord : « puissance électrique à 7 MPa » → reproduit (-0.0 %) |
| `shi.compresseur.puissance_2`<br>Puissance électrique du compresseur 2 quand le réservoir est à 7 MPa | 33140 | kW | Compresseur | simulation_publiee | shi2024 (§5 ; figure 7) | tableau de bord : « puissance électrique à 7 MPa » → reproduit (+0.0 %) |
| `shi.compresseur.puissance_3`<br>Puissance électrique du compresseur 3 quand le réservoir est à 7 MPa | 33150 | kW | Compresseur | simulation_publiee | shi2024 (§5 ; figure 7) | tableau de bord : « puissance électrique à 7 MPa » → reproduit (-0.0 %) |
| `shi.compresseur.puissance_4`<br>Puissance électrique du compresseur 4 quand le réservoir est à 7 MPa | 10270 | kW | Compresseur | simulation_publiee | shi2024 (§5 ; figure 7) | tableau de bord : « puissance électrique à 7 MPa » → écart expliqué (-7.3 %) |
| `shi.turbine.puissance_1`<br>Puissance électrique de la turbine 1 quand le réservoir est à 7 MPa | 20440 | kW | Turbine | simulation_publiee | shi2024 (§5 ; figure 7) | tableau de bord : « puissance électrique à 7 MPa » → reproduit (-0.0 %) |
| `shi.turbine.puissance_2`<br>Puissance électrique de la turbine 2 quand le réservoir est à 7 MPa | 39800 | kW | Turbine | simulation_publiee | shi2024 (§5 ; figure 7) | tableau de bord : « puissance électrique à 7 MPa » → reproduit (-0.6 %) |
| `shi.turbine.puissance_3`<br>Puissance électrique de la turbine 3 quand le réservoir est à 7 MPa | 39770 | kW | Turbine | simulation_publiee | shi2024 (§5 ; figure 7) | tableau de bord : « puissance électrique à 7 MPa » → reproduit (-3.1 %) |
| `shi.compresseur.p_sortie_1`<br>Pression de sortie du compresseur 1 | 4.3 | bar | Compresseur | simulation_publiee | shi2024 (figure 7) | – |
| `shi.compresseur.p_sortie_2`<br>Pression de sortie du compresseur 2 | 14 | bar | Compresseur | simulation_publiee | shi2024 (figure 7) | – |
| `shi.compresseur.p_sortie_3`<br>Pression de sortie du compresseur 3 | 48.6 | bar | Compresseur | simulation_publiee | shi2024 (figure 7) | – |
| `shi.compresseur.p_sortie_4`<br>Pression de sortie du compresseur 4 (réservoir à 7 MPa) | 75.5 | bar | Compresseur | simulation_publiee | shi2024 (figure 7) | – |
| `shi.refroidisseur.T_sortie_air`<br>Température de l'air à la sortie des refroidisseurs | 40 | degC | Refroidisseurs | simulation_publiee | shi2024 (figure 7) | tableau de bord : « durée 190 → 55 bar » → écart expliqué (-6.1 %) |
| `shi.turbine.T_entree`<br>Température d'entrée des turbines (eau à 190 °C, pincement 10 K) | 180 | degC | Turbine | simulation_publiee | shi2024 (figure 7) | – |
| `shi.turbine.p_sortie_1`<br>Pression de sortie de la turbine 1 | 32.6 | bar | Turbine | simulation_publiee | shi2024 (figure 7) | – |
| `shi.turbine.p_entree_2`<br>Pression d'entrée de la turbine 2 (après le réchauffeur, 0,04 MPa de perte) | 32.2 | bar | Turbine | simulation_publiee | shi2024 (figure 7) | – |
| `shi.turbine.p_sortie_2`<br>Pression de sortie de la turbine 2 | 5.9 | bar | Turbine | simulation_publiee | shi2024 (figure 7) | – |
| `shi.turbine.p_entree_3`<br>Pression d'entrée de la turbine 3 | 5.5 | bar | Turbine | simulation_publiee | shi2024 (figure 7) | tableau de bord : « rendement aller-retour (fig. 16) » → reproduit (-2.2 %) |
| `shi.turbine.p_sortie_3`<br>Pression de sortie de la turbine 3 | 1 | bar | Turbine | simulation_publiee | shi2024 (figure 7) | – |
| `shi.turbine.T_sortie_1`<br>Température de sortie de la turbine 1 (réservoir à 7 MPa) | 100 | degC | Turbine | simulation_publiee | shi2024 (figure 7) | tableau de bord : « pression en fin de charge de 6 h » → reproduit (-2.2 %) |
| `shi.turbine.T_sortie_2`<br>Température de sortie de la turbine 2 (réservoir à 7 MPa) | 24 | degC | Turbine | simulation_publiee | shi2024 (figure 7) | – |
| `shi.turbine.T_sortie_3`<br>Température de sortie de la turbine 3 (réservoir à 7 MPa) | 24 | degC | Turbine | simulation_publiee | shi2024 (figure 7) | – |
| `shi.masse_air`<br>Masse d'air stockée par cycle | 5712.5 | t | Réservoir d'air | simulation_publiee | shi2024 (tableau 5) | tableau de bord : « masse d'air stockée par cycle » → écart expliqué (-6.7 %) |
| `shi.masse_eau`<br>Masse d'eau stockée par cycle | 4193.7 | t | Stockage de chaleur | simulation_publiee | shi2024 (tableau 5) | – |
| `shi.compresseur4.duree_fonctionnement`<br>Durée de fonctionnement du compresseur 4 pendant la charge de 8 h | 7.04 | h | Compresseur | simulation_publiee | shi2024 (tableau 5 ; §5) | tableau de bord : « durée de fonctionnement par charge » → écart expliqué (+6.1 %) |
| `shi.energie_charge`<br>Énergie électrique consommée par cycle | 887.05 | MWh | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (tableau 5 ; §5) | tableau de bord : « énergie consommée par cycle » → écart expliqué (-5.4 %) |
| `shi.energie_decharge`<br>Énergie électrique produite par cycle | 600 | MWh | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (tableau 5) | tableau de bord : « énergie produite par cycle » → écart expliqué (-9.1 %) |
| `shi.reservoir.T_min`<br>Température de l'air dans le réservoir en début de charge | 2.78 | degC | Réservoir d'air | simulation_publiee | shi2024 (§4 (texte) ; figure 7) | – |
| `shi.reservoir.T_max`<br>Température de l'air dans le réservoir en fin de charge | 70 | degC | Réservoir d'air | simulation_publiee | shi2024 (figure 7) | – |

## 5a. Cas d'étude (réglages d'un essai ou d'un cas d'article)

Réglages d'un essai mesuré ou d'un cas simulé par un article (pressions initiales, durées, plages d'une analyse paramétrique) : utiles pour reproduire le cas, pas des caractéristiques de machine.

### Banc d'essai de Dormoy et al. 2024 (ÉTS / Hydro-Québec, 190 bar, 45 kW)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `essai_charge.pression_initiale`<br>Pression initiale du réservoir, essai de charge | 1.01325 | bar | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | 9 scénario(s), 2 fichier(s) de code |
| `essai_charge.pression_finale`<br>Pression finale du réservoir, essai de charge | 190 | bar | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | 37 scénario(s), 2 fichier(s) de code |
| `essai_charge.pas_acquisition`<br>Pas de temps d'acquisition des mesures | 1 | s | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | code : validation/tableau_de_bord.py (préfixe) |
| `essai_decharge.volume`<br>Volume de réservoir utilisé, essai de décharge | 2.56 | m3 | Réservoir d'air | mesure | dormoy2024 (§3.1) | dormoy_decharge_essai.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `essai_decharge.pression_initiale`<br>Pression initiale, essai de décharge | 190 | bar | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | dormoy_decharge_essai.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `essai_decharge.pression_consigne_detendeur`<br>Pression de consigne en sortie du détendeur, essai de décharge | 35 | bar | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | dormoy_decharge_essai.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `essai_decharge.temperature_initiale`<br>Température moyenne initiale de l'air dans le réservoir, essai de décharge | 55 | degC | Installation entière ou grandeur sans composant | mesure | dormoy2024 (§3.1) | dormoy_decharge_essai.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `cas_Tamb.plage_min`<br>Température ambiante minimale de l'analyse paramétrique | -15 | degC | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1) | **aucun** |
| `cas_Tamb.plage_max`<br>Température ambiante maximale de l'analyse paramétrique | 25 | degC | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.1) | **aucun** |
| `cas_pmax.plage_min`<br>Pression maximale de stockage, borne basse de l'analyse | 75 | bar | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.2) | **aucun** |
| `cas_pmax.plage_max`<br>Pression maximale de stockage, borne haute de l'analyse | 300 | bar | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.2) | **aucun** |
| `turbine.nb_etages_max`<br>Nombre d'étages de turbine (configuration simulée) | 3 |  | Turbine | simulation_publiee | dormoy2024 (§2.1) | **aucun** |
| `charge_55_190.pression_min`<br>Pression minimale de travail du banc avec turbine à 3 étages | 55 | bar | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (§3.3.5) | 18 scénario(s), 4 fichier(s) de code |
| `essai_decharge.surface`<br>Surface d'échange des 8 réservoirs de 320 L utilisés à la décharge | 28.8 | m2 | Réservoir d'air | calcul_personnel | dormoy2024supp (tableau 8) | dormoy_decharge_essai.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `essai_decharge.capacite_thermique_paroi`<br>Capacité thermique des parois des 8 réservoirs de 320 L | 757400 | J/K | Réservoir d'air | calcul_personnel | dormoy2024supp (tableau 8) | dormoy_decharge_essai.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `cas_base.turbine`<br>Détendeur du cas de base (1 étage, sans réchauffage) | étage 3 de la turbine DEPRAG (3 → 1 bar, n = 1,27, 0,321 kg/s) |  | Turbine | simulation_publiee | dormoy2024 (§3.3) | code : validation/dormoy_decharge.py, validation/tableau_de_bord.py (préfixe) |
| `cas_base.pression_arret`<br>Pression d'arrêt de la décharge, cas de base (3 bar + 15 bar d'écart) | 18 | bar | Installation entière ou grandeur sans composant | calcul_personnel | dormoy2024 (§2.1 ; §3.3 ; tableau 9 (supp.)) | 4 scénario(s), 3 fichier(s) de code |
| `cas_2etages.pression_arret`<br>Pression d'arrêt de la décharge avec 2 étages (étages 2 et 3) | 26 | bar | Installation entière ou grandeur sans composant | calcul_personnel | dormoy2024 (§3.3.4 ; tableau 9 (supp.)) | code : validation/dormoy_decharge.py |
| `turbine.rechauffage.source`<br>Source de la chaleur de réchauffage dans les simulations de Dormoy | externe, non comptée dans le rendement |  | Turbine | simulation_publiee | dormoy2024 (§2.4 ; §3.3.4) | code : validation/dormoy_decharge.py |

### Centrale LTA-CAES de Tola et al. 2022 (10 MW, simulation)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `tola.tes.debit_charge`<br>Cuves du cas C : débit d'air en charge | 12.3 | kg/s | Stockage de chaleur | simulation_publiee | tola2022 (tableau 8 ; §3.3) | code : validation/lit_gravier.py, validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes.debit_decharge`<br>Cuves du cas C : débit d'air en décharge | 24.5 | kg/s | Stockage de chaleur | simulation_publiee | tola2022 (tableau 8 ; §3.3) | code : validation/lit_gravier.py, validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes.T_entree_charge`<br>Cuves du cas C : température d'entrée en charge | 170 | degC | Stockage de chaleur | simulation_publiee | tola2022 (tableau 4 et 8) | code : validation/lit_gravier.py, validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes.T_entree_decharge`<br>Cuves du cas C : température d'entrée en décharge | 35 | degC | Stockage de chaleur | simulation_publiee | tola2022 (tableau 4 et 8) | code : validation/lit_gravier.py, validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `tola.tes.duree_charge`<br>Durée de la charge | 6 | h | Stockage de chaleur | simulation_publiee | tola2022 (§3.3) | 1 scénario(s), 3 fichier(s) de code |
| `tola.tes.duree_decharge`<br>Durée de la décharge | 3 | h | Stockage de chaleur | simulation_publiee | tola2022 (§3.3) | 3 scénario(s), 3 fichier(s) de code |
| `tola.tes.T_sortie_min_decharge`<br>Température minimale de sortie imposée en décharge (1er cycle) | 100 | degC | Stockage de chaleur | simulation_publiee | tola2022 (§3.3) | code : validation/tableau_de_bord.py (préfixe) |
| `tola.compresseur.T_sortie`<br>Température de sortie imposée des compresseurs CLP, CIP, CHP | 170 | degC | Compresseur | simulation_publiee | tola2022 (tableau 1) | validation/tola_charge.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `tola.compresseur.T_entree`<br>Température d'entrée des compresseurs après refroidissement | 35 | degC | Compresseur | simulation_publiee | tola2022 (tableau 1 ; §2.1) | code : validation/tableau_de_bord.py (préfixe) |
| `tola.turbine.T_sortie_min`<br>Température minimale de sortie de chaque turbine (vanne de laminage sinon) | 15 | degC | Turbine | simulation_publiee | tola2022 (tableau 6) | code : validation/tableau_de_bord.py (préfixe) |
| `tola.T_amb`<br>Température ambiante (entrée du compresseur basse pression) | 15 | degC | Ambiance | simulation_publiee | tola2022 (tableau 1) | 4 scénario(s), 2 fichier(s) de code |
| `tola.p_amb`<br>Pression ambiante (entrée du compresseur basse pression) | 1.01 | bar | Ambiance | simulation_publiee | tola2022 (tableau 1) | 4 scénario(s), 1 fichier(s) de code |
| `tola.compresseur.debit_entree`<br>Débit massique d'air à l'entrée du compresseur basse pression | 12.35 | kg/s | Compresseur | simulation_publiee | tola2022 (tableau 7 ; tableau 10) | validation/tola_charge.yaml ; code : validation/tableau_de_bord.py (préfixe) |

### Centrale A-CAES de Shi et al. 2024 (100 MW, prépublication)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `shi.compresseur.T_sortie`<br>Température de sortie imposée des compresseurs 1 à 3 | 200 | degC | Compresseur | simulation_publiee | shi2024 (tableau 4) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.T_amb`<br>Température ambiante | 25 | degC | Ambiance | simulation_publiee | shi2024 (tableau 4) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.puissance_decharge`<br>Puissance de décharge | 100000 | kW | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (tableau 4) | code : validation/tableau_de_bord.py (préfixe) |
| `shi.duree_decharge`<br>Durée de décharge | 6 | h | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (tableau 4) | code : validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `shi.duree_charge`<br>Durée de charge | 8 | h | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (tableau 4) | code : validation/tableau_de_bord.py, validation/tableau_de_bord.py (préfixe) |
| `shi.p_amb`<br>Pression ambiante | 1 | bar | Ambiance | simulation_publiee | shi2024 (figure 7) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.debit_charge`<br>Débit massique d'air pendant la charge | 198.35 | kg/s | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (figure 7 ; §5) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.debit_decharge`<br>Débit massique d'air pendant la décharge | 260.15 | kg/s | Installation entière ou grandeur sans composant | simulation_publiee | shi2024 (figure 7 ; §5) | validation/shi_100MW.yaml ; code : validation/tableau_de_bord.py (préfixe) |
| `shi.compresseur.T_sortie_4`<br>Température de sortie du compresseur 4 (réservoir à 7 MPa) | 90 | degC | Compresseur | simulation_publiee | shi2024 (figure 7) | code : validation/tableau_de_bord.py (préfixe) |

## 5b. Points de comparaison (batteries, diesel, coûts)

Solutions concurrentes et coûts, utilisés par les scénarios d'exemple (centre d'urgence).

### Générique (matériaux, air, eau, corrélations, hypothèses du projet)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `wolfbudt.rte`<br>Rendement aller-retour attendu d'un LTA-CAES (deux réservoirs de liquide, basse température) | 0.52 à 0.6 |  | Installation entière ou grandeur sans composant | simulation_publiee | bazdar2022 (tableau 3 (d'après Wolf & Budt 2014, réf. [110])) | **aucun** |
| `wolfbudt.demarrage`<br>Temps de démarrage d'un LTA-CAES | 5 | min | Installation entière ou grandeur sans composant | simulation_publiee | bazdar2022 (tableau 3 (d'après Wolf & Budt 2014)) | **aucun** |
| `zhangZ.autodecharge_tes`<br>Autodécharge d'un stockage de chaleur (grandes installations) | 0.05 à 1 | % | Installation entière ou grandeur sans composant | simulation_publiee | zhangZ2021 (tableau 11) | **aucun** |
| `batterie.cout_2030_bas`<br>Coût projeté (bas) d'une batterie lithium-ion de 4 h en 2030, dollars américains de 2022 | 245 | $/kWh | Installation entière ou grandeur sans composant | simulation_publiee | nrel2023 (résumé (notice OSTI)) | code : rapports/scenarios_centre_urgence.py (préfixe) |
| `batterie.cout_2030_moyen`<br>Coût projeté (moyen) d'une batterie lithium-ion de 4 h en 2030, dollars américains de 2022 | 326 | $/kWh | Installation entière ou grandeur sans composant | simulation_publiee | nrel2023 (résumé (notice OSTI)) | code : rapports/scenarios_centre_urgence.py (préfixe) |
| `batterie.cout_2030_haut`<br>Coût projeté (haut) d'une batterie lithium-ion de 4 h en 2030, dollars américains de 2022 | 403 | $/kWh | Installation entière ou grandeur sans composant | simulation_publiee | nrel2023 (résumé (notice OSTI)) | code : rapports/scenarios_centre_urgence.py (préfixe) |
| `caes.cout_reservoir_hors_sol`<br>Coût du stockage d'air hors sol (réservoirs) par kWh | 200 à 250 | $/kWh | Installation entière ou grandeur sans composant | simulation_publiee | dormoy2024 (tableau 1 (d'après Bazdar et al. 2022)) | code : docs/generer_api.py (préfixe), rapports/scenarios_centre_urgence.py |

### Tesla Megapack (fiche 2020)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `megapack.energie`<br>Énergie disponible d'un Megapack « 4-Hour Standard » | 3080.4 | kWh | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2, Standard System Specifications) | code : rapports/scenarios_centre_urgence.py |
| `megapack.puissance`<br>Puissance d'un Megapack « 4-Hour Standard » | 770.1 | kW | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2) | **aucun** |
| `megapack.rendement_aller_retour`<br>Rendement aller-retour d'un Megapack 4 h | 90 | % | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2) | code : rapports/scenarios_centre_urgence.py |
| `megapack.masse`<br>Masse maximale à l'expédition d'un Megapack standard | 25400 | kg | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2, Mechanical and Mounting) | code : rapports/scenarios_centre_urgence.py |
| `megapack.longueur`<br>Longueur de l'enveloppe d'un Megapack | 7.168 | m | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2) | code : rapports/scenarios_centre_urgence.py |
| `megapack.largeur`<br>Profondeur de l'enveloppe d'un Megapack | 1.659 | m | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2) | code : rapports/scenarios_centre_urgence.py |
| `megapack.hauteur`<br>Hauteur de l'enveloppe d'un Megapack | 2.522 | m | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2) | code : rapports/scenarios_centre_urgence.py |
| `megapack.T_min`<br>Température ambiante minimale de fonctionnement d'un Megapack | -30 | degC | Installation entière ou grandeur sans composant | fabricant | tesla2020 (page 2) | **aucun** |

### Génératrice Cat D100 GC (fiche 2020)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `groupe_diesel.puissance`<br>Puissance électrique de secours (standby) de la génératrice Cat D100 GC, 60 Hz | 100 | kW | Installation entière ou grandeur sans composant | fabricant | caterpillar2020 (page 1) | code : rapports/scenarios_centre_urgence.py |
| `groupe_diesel.conso_100`<br>Consommation de carburant à 100 % de charge (triphasé, avec ventilateur) | 27.9 | L/h | Installation entière ou grandeur sans composant | fabricant | caterpillar2020 (page 1, Fuel Consumption) | code : rapports/scenarios_centre_urgence.py |
| `groupe_diesel.conso_75`<br>Consommation à 75 % de charge | 22.5 | L/h | Installation entière ou grandeur sans composant | fabricant | caterpillar2020 (page 1) | code : rapports/scenarios_centre_urgence.py |
| `groupe_diesel.conso_50`<br>Consommation à 50 % de charge | 16.7 | L/h | Installation entière ou grandeur sans composant | fabricant | caterpillar2020 (page 1) | code : rapports/scenarios_centre_urgence.py |
| `groupe_diesel.masse`<br>Masse à sec de la génératrice D100 GC | 1008 | kg | Installation entière ou grandeur sans composant | fabricant | caterpillar2020 (page 2, Weights & Dimensions) | code : rapports/scenarios_centre_urgence.py |
| `groupe_diesel.pci`<br>Pouvoir calorifique inférieur du diesel n° 2 (18 390 BTU/lb) | 42.78 | MJ/kg | Installation entière ou grandeur sans composant | calcul_personnel | caterpillar2020 (page 2, note 2) | **aucun** |
| `groupe_diesel.masse_volumique`<br>Masse volumique du diesel n° 2 à 35° API | 850 | kg/m3 | Installation entière ou grandeur sans composant | calcul_personnel | caterpillar2020 (page 2, note 2) | code : rapports/scenarios_centre_urgence.py |

## 5c. Propriétés physiques et coefficients de corrélation

Propriétés de matériaux, de l'air et de l'eau, et coefficients de corrélations publiées (Wakao, Ergun, Cheayb, Flügel).

### Banc d'essai de Dormoy et al. 2024 (ÉTS / Hydro-Québec, 190 bar, 45 kW)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `reservoir.alu.conductivite`<br>Conductivité thermique de l'aluminium 6061-T6 | 167 | W/mK | Réservoir d'air | mesure | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.alu.cp`<br>Chaleur massique de l'aluminium 6061-T6 | 869 | J/kgK | Réservoir d'air | mesure | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.alu.masse_volumique`<br>Masse volumique de l'aluminium 6061-T6 | 2700 | kg/m3 | Réservoir d'air | mesure | dormoy2024supp (tableau 8) | **aucun** |
| `detendeur.cheayb.pression_min_validite`<br>Borne basse de validité du modèle de Cheayb et al. (éq. 15) | 25 | bar | Détendeur | simulation_publiee | dormoy2024 (§2.2.5) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.pression_max_validite`<br>Borne haute de validité du modèle de Cheayb et al. (éq. 15) | 150 | bar | Détendeur | simulation_publiee | dormoy2024 (§2.2.5) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.a1`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), a : terme en 1/T_in | 0.0297 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.a2`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), a : terme en 1/T_in^2 (soustrait) | 1.674 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.a3`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), a : terme en 1/T_in^3 (soustrait) | 19093 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.a4`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), a : constante (ajoutée) | 1.57e-05 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.b1`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), b : terme en 1/T_in | 50.1 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.b2`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), b : terme en 1/T_in^2 | 14830 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.b3`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), b : terme en 1/T_in^3 | 366000 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `detendeur.cheayb.b4`<br>Coefficient de l'éq. 15 (modèle de Cheayb et al.), b : constante (soustraite) | 0.122 |  | Détendeur | simulation_publiee | dormoy2024 (§2.2.5, éq. 15) | 7 scénario(s), 0 fichier(s) de code |
| `reservoir.alu.limite_elastique`<br>Limite d'élasticité de l'aluminium 6061-T6 (valeur typique) | 276 | MPa | Réservoir d'air | fabricant | asm1990 (propriétés typiques de l'alliage 6061-T6) | **aucun** |

### Système de Zhang S. et al. 2025 (vanne ON/OFF, tampon)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `zhangS.flugel.t4`<br>Coefficient t4 de la formule de Flügel modifiée (chute de rendement hors du point nominal) | 0.3 |  | Turbine | simulation_publiee | zhangS2025 (éq. 3) | variantes/decharge_flugel.yaml ; code : scenarios/variantes/generer_variantes.py |
| `zhangS.vanne.Cq`<br>Coefficient de débit des vannes ON/OFF et de réglage | 0.95 |  | Détendeur | simulation_publiee | zhangS2025 (§4.1.1 (tableau des paramètres)) | **aucun** |

### Générique (matériaux, air, eau, corrélations, hypothèses du projet)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `air.R_specifique`<br>Constante spécifique de l'air sec (R / M) | 287.05 | J/kgK | Air et eau (propriétés) | mesure | lemmon2000 (§2 (M = 28,9586 g/mol)) | code : caes/composants/base.py (préfixe), caes/proprietes.py, caes/proprietes.py (préfixe) |
| `air.cp_1bar_20C`<br>Chaleur massique à pression constante de l'air | 1006.1 | J/kgK | Air et eau (propriétés) | mesure | lemmon2000 (équation d'état, via CoolProp) | code : caes/composants/base.py (préfixe), caes/proprietes.py, caes/proprietes.py (préfixe) |
| `materiau.gravier_tola.masse_volumique`<br>Masse volumique du gravier | 2750 | kg/m3 | Matériaux | simulation_publiee | tola2022 (tableau 3) | 0 scénario(s), 4 fichier(s) de code |
| `materiau.gravier_tola.cp`<br>Chaleur massique du gravier | 900 | J/kgK | Matériaux | simulation_publiee | tola2022 (tableau 3) | code : caes/composants/isolation.py (préfixe), caes/materiaux.py (préfixe), rapports/scenarios_transport.py |
| `materiau.gravier_tola.diametre_particule`<br>Diamètre moyen des particules de gravier | 0.03 | m | Matériaux | simulation_publiee | tola2022 (tableau 3) | 8 scénario(s), 2 fichier(s) de code |
| `materiau.gravier_tola.porosite`<br>Fraction de vide du lit de gravier | 0.3 |  | Matériaux | simulation_publiee | tola2022 (tableau 3 ; §2.3) | 0 scénario(s), 4 fichier(s) de code |
| `lit.wakao.a`<br>Corrélation de Wakao : Nu = a + b Re^c Pr^(1/3), a | 2 |  | Stockage de chaleur | simulation_publiee | wakao1979 (éq. 11) | 0 scénario(s), 4 fichier(s) de code |
| `lit.wakao.b`<br>Corrélation de Wakao : b | 1.1 |  | Stockage de chaleur | simulation_publiee | wakao1979 (éq. 11) | 0 scénario(s), 4 fichier(s) de code |
| `lit.wakao.c`<br>Corrélation de Wakao : exposant de Re | 0.6 |  | Stockage de chaleur | simulation_publiee | wakao1979 (éq. 11) | 0 scénario(s), 4 fichier(s) de code |
| `lit.wakao.Re_min`<br>Borne basse de validité de Wakao | 15 |  | Stockage de chaleur | simulation_publiee | wakao1979 (§ résultats) | 0 scénario(s), 4 fichier(s) de code |
| `lit.wakao.Re_max`<br>Borne haute de validité de Wakao | 8500 |  | Stockage de chaleur | simulation_publiee | wakao1979 (§ résultats) | 0 scénario(s), 4 fichier(s) de code |
| `lit.ergun.A`<br>Équation d'Ergun : terme visqueux | 150 |  | Stockage de chaleur | simulation_publiee | ergun1949 (éq. 6 (constantes de 1952)) | 0 scénario(s), 4 fichier(s) de code |
| `lit.ergun.B`<br>Équation d'Ergun : terme inertiel | 1.75 |  | Stockage de chaleur | simulation_publiee | ergun1949 (éq. 6 (constantes de 1952)) | 0 scénario(s), 4 fichier(s) de code |
| `lit.jeffreson.facteur`<br>Correction de Jeffreson : h_eff = h / (1 + Bi / facteur) | 5 |  | Stockage de chaleur | simulation_publiee | jeffreson1972 (éq. 9) | 0 scénario(s), 4 fichier(s) de code |
| `air.sutherland.mu_ref`<br>Viscosité de référence de l'air (loi de Sutherland) | 1.716e-05 | Pa.s | Air et eau (propriétés) | mesure | sutherland1893 (constantes usuelles pour l'air) | code : caes/composants/base.py (préfixe), caes/proprietes.py, caes/proprietes.py (préfixe) |
| `air.sutherland.T_ref`<br>Température de référence de Sutherland | 273.15 | K | Air et eau (propriétés) | mesure | sutherland1893 (constantes usuelles) | code : caes/composants/base.py (préfixe), caes/proprietes.py, caes/proprietes.py (préfixe) |
| `air.sutherland.S`<br>Constante de Sutherland pour l'air | 110.4 | K | Air et eau (propriétés) | mesure | sutherland1893 (constantes usuelles) | code : caes/composants/base.py (préfixe), caes/proprietes.py, caes/proprietes.py (préfixe) |
| `air.prandtl`<br>Nombre de Prandtl de l'air (modèle gaz parfait) | 0.71 |  | Air et eau (propriétés) | mesure | lemmon2000 (propriétés de transport via CoolProp) | code : caes/composants/base.py (préfixe), caes/proprietes.py, caes/proprietes.py (préfixe) |
| `eau.cp_source`<br>Chaleur massique et saturation de l'eau liquide : équation d'état IAPWS-95 via CoolProp | IAPWS-95 (CoolProp, Water) |  | Matériaux | mesure | wagner2002 (équation d'état) | **aucun** |
| `materiau.laine_minerale.conductivite`<br>Conductivité thermique de la laine minérale à 20 °C (densité > 26 kg/m3) | 0.036 (0.03 à 0.046) | W/mK | Matériaux | fabricant | ablaoui2023 (tableau 1 (projet d'Eurocode, réf. [19] d'Ablaoui)) | code : caes/composants/isolation.py (préfixe), caes/materiaux.py (préfixe), rapports/scenarios_transport.py |
| `materiau.laine_minerale.conductivite_100C`<br>Conductivité thermique de la laine minérale à 100 °C | 0.047 | W/mK | Matériaux | fabricant | ablaoui2023 (tableau 1) | code : caes/composants/isolation.py (préfixe), caes/materiaux.py (préfixe) |
| `materiau.laine_minerale.cp`<br>Chaleur massique de la laine minérale à 20 °C | 880 | J/kgK | Matériaux | fabricant | ablaoui2023 (tableau 1) | code : caes/composants/isolation.py (préfixe), caes/materiaux.py (préfixe) |
| `materiau.laine_minerale.masse_volumique`<br>Masse volumique de la laine minérale testée par Ablaoui | 114 | kg/m3 | Matériaux | mesure | ablaoui2023 (§4 ; tableau 4) | code : caes/composants/isolation.py (préfixe), caes/materiaux.py (préfixe) |
| `isolation.h_ext`<br>Coefficient d'échange convectif extérieur d'une cuve isolée (air calme) | 2.5 | W/m2K | Stockage de chaleur | calibration | dormoy2024 (§2.2.5 (h_conv,ext des réservoirs)) | code : caes/composants/isolation.py, rapports/scenarios_transport.py |
| `humidite.formulation`<br>Propriétés de l'air humide : formulation ASHRAE RP-1485 via CoolProp (HAPropsSI) | RP-1485 (CoolProp HumidAir) |  | Air et eau (propriétés) | mesure | herrmann2009 (article entier) | **aucun** |
| `humidite.pression_max_validite`<br>Pression maximale de validité de la formulation d'air humide | 100 | bar | Air et eau (propriétés) | simulation_publiee | herrmann2009 (résumé ; §2) | **aucun** |
| `eau.enthalpie_fusion`<br>Enthalpie de fusion de la glace Ih au point triple | 333.4 | kJ/kg | Matériaux | mesure | feistel2006 (tableau des propriétés au point triple) | **aucun** |

## 5d. Hypothèses du projet

Chiffres choisis par le projet faute de donnée publiée, avec la raison dans les notes du registre : à remplacer dès qu'une source existe.

### Banc d'essai de Dormoy et al. 2024 (ÉTS / Hydro-Québec, 190 bar, 45 kW)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `reservoir.fibre.conductivite`<br>Conductivité thermique de la fibre de carbone (composite) | 0.6 | W/mK | Réservoir d'air | hypothese | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.fibre.cp`<br>Chaleur massique de la fibre de carbone (composite) | 900 | J/kgK | Réservoir d'air | hypothese | dormoy2024supp (tableau 8) | **aucun** |
| `reservoir.fibre.masse_volumique`<br>Masse volumique de la fibre de carbone (composite) | 1400 | kg/m3 | Réservoir d'air | hypothese | dormoy2024supp (tableau 8) | **aucun** |
| `ambiance.T_amb_essai_charge`<br>Température ambiante pendant l'essai de charge | 20 | degC | Ambiance | hypothese | dormoy2024 (§3.1) | 37 scénario(s), 2 fichier(s) de code |
| `ambiance.p_amb_essai`<br>Pression atmosphérique pendant les essais | 1.01325 | bar | Ambiance | hypothese | dormoy2024 (§3.1) | 38 scénario(s), 2 fichier(s) de code |
| `ambiance.humidite_relative_essai`<br>Humidité relative de l'air ambiant pendant les essais | 50 | % | Ambiance | hypothese | dormoy2024 (§3.1) | 43 scénario(s), 1 fichier(s) de code |
| `compresseur.loi_rapport_etage3`<br>Loi de variation du rapport de pression de l'étage 3 | linéaire en pression de refoulement, de 3,54 à p_refoulement_min jusqu'à 4,44 à 190 bar |  | Compresseur | hypothese | dormoy2024 (§3.1 ; fig. 8) | code : validation/dormoy_charge.py |
| `compresseur.loi_rendement_mecanique`<br>Loi de variation du rendement mécanique du compresseur | linéaire en pression de refoulement, de 69 % à p_refoulement_min jusqu'à 74 % à 190 bar |  | Compresseur | hypothese | dormoy2024 (tableau 2 ; §3.2) | code : validation/dormoy_charge.py |
| `refroidisseur.loi_efficacite_etage4`<br>Loi de variation de l'efficacité du refroidisseur 4 | linéaire en pression de refoulement, de 74 % à p_refoulement_min jusqu'à 85 % à 190 bar |  | Refroidisseurs | hypothese | dormoy2024 (§3.2) | code : validation/dormoy_charge.py, validation/tableau_de_bord.py (préfixe) |
| `essai_decharge.temperature_paroi_initiale`<br>Température initiale de la structure des réservoirs, essai de décharge | 55 | degC | Réservoir d'air | hypothese | dormoy2024 (§3.1 ; §3.2) | 1 scénario(s), 2 fichier(s) de code |
| `cas_base.temperature_initiale_decharge`<br>Température initiale de l'air et des parois pour les cas de décharge simulés | 55 | degC | Installation entière ou grandeur sans composant | hypothese | dormoy2024 (§3.1 ; §3.3 ; tableau 5) | 8 scénario(s), 2 fichier(s) de code |
| `secheur.point_de_rosee_sortie`<br>Point de rosée sous pression à la sortie d'un sécheur par adsorption | -40 | degC | Sécheur | hypothese | dormoy2024 (§2.1 (sécheur par adsorption, non spécifié)) | 26 scénario(s), 0 fichier(s) de code |
| `separateur.efficacite`<br>Fraction de l'eau liquide entraînée retenue par un séparateur cyclonique ou à coalescence | 0.98 |  | Sécheur | hypothese | dormoy2024 (§2.1 (non décrit)) | 4 scénario(s), 0 fichier(s) de code |
| `secheur.appoint.efficacite`<br>Fraction du débit conservée par un petit sécheur d'appoint (purge réduite) | 0.95 |  | Sécheur | hypothese | dormoy2024 (§2.1 (non décrit)) | humidite/A_separateur_appoint.yaml, humidite/B_separateur_appoint.yaml |
| `reservoir.pression_service`<br>Pression de service des réservoirs composites de Dormoy | 300 | bar | Réservoir d'air | hypothese | dormoy2024 (§3.3.2 (cas à 300 bar)) | **aucun** |
| `reservoir.coefficient_securite`<br>Coefficient de sécurité (rapport pression d'éclatement / pression de service) retenu pour un réservoir composite | 2.25 |  | Réservoir d'air | hypothese | dormoy2024 (non publié) | analyse/B_rapide.yaml, analyse/D.yaml ; code : rapports/scenarios_centre_urgence.py |
| `reservoir.fuite_par_jour`<br>Fraction de la masse d'air perdue par jour par fuites lentes pendant une attente | 0.5 | % | Réservoir d'air | hypothese | dormoy2024 (non publié (l'essai de 10 h ne montre pas de fuite)) | code : rapports/scenarios_transport.py |

### Générique (matériaux, air, eau, corrélations, hypothèses du projet)

| Paramètre | Valeur | Unité | Composant | Niveau | Source (localisation) | Utilisé par |
|---|---|---|---|---|---|---|
| `materiau.gravier_tola.conductivite`<br>Conductivité thermique des particules de gravier | 2.5 | W/mK | Matériaux | hypothese | robertson1988 (tableaux granite / gneiss) | code : caes/composants/isolation.py (préfixe), caes/materiaux.py (préfixe) |
| `centre_urgence.puissance_moyenne`<br>Puissance moyenne d'un centre d'urgence | 100 | kW | Installation entière ou grandeur sans composant | hypothese | dormoy2024 (plan v2 du projet (scénario 3)) | code : rapports/scenarios_centre_urgence.py, scenarios/exemples/generer_exemples.py |
| `centre_urgence.duree`<br>Autonomie visée d'un centre d'urgence | 72 | h | Installation entière ou grandeur sans composant | hypothese | dormoy2024 (plan v2 du projet (scénario 3)) | code : scenarios/exemples/generer_exemples.py |
| `centre_urgence.facteur_jour`<br>Multiplicateur de la demande de jour (6 h à 22 h) | 1.2 |  | Installation entière ou grandeur sans composant | hypothese | dormoy2024 (non publié) | code : scenarios/exemples/generer_exemples.py |
| `centre_urgence.facteur_nuit`<br>Multiplicateur de la demande de nuit (22 h à 6 h) | 0.6 |  | Installation entière ou grandeur sans composant | hypothese | dormoy2024 (non publié) | code : scenarios/exemples/generer_exemples.py |
| `meteo.amplitude_journaliere`<br>Demi-amplitude de la variation journalière de la température extérieure dans les profils d'exemple | 5 | K | Installation entière ou grandeur sans composant | hypothese | dormoy2024 (non publié) | code : scenarios/exemples/generer_exemples.py |

## 6. Paramètres orphelins

89 paramètres ne sont cités par aucun scénario ni aucun fichier de code. Ils ne sont pas supprimés : ils documentent une machine ou un cas d'article, et l'utilisateur décide de leur sort (`JOURNAL.md`, questions ouvertes). Raison probable, d'après la catégorie et les mentions dans `docs/`.

| Paramètre | Catégorie | Raison probable |
|---|---|---|
| `compresseur.marque_modele` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `compresseur.puissance_arbre` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `compresseur.nb_etages` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `compresseur.pression_max_conception` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `compresseur.vitesse_rotation` | equipement | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `compresseur.cylindree_piston1` | equipement | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `compresseur.debit_volumique_reel_115bar` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `compresseur.debit_volumique_reel_200bar` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `compresseur.debit_massique_sortie` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `compresseur.rapport_compression_etage4` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `secheur.perte_debit_fabricant` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.nb_320L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.nb_270L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.volume_unitaire_320L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.volume_unitaire_270L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.surface_interieure_320L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.surface_interieure_270L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.masse_320L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.masse_270L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.alu.epaisseur` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.alu.conductivite` | propriete_physique | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.alu.cp` | propriete_physique | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.alu.masse_volumique` | propriete_physique | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `reservoir.alu.masse_320L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.alu.masse_270L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.fibre.epaisseur` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.fibre.conductivite` | hypothese | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.fibre.cp` | hypothese | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.fibre.masse_volumique` | hypothese | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.fibre.masse_320L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `reservoir.fibre.masse_270L` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `detendeur.pression_sortie_min` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `detendeur.pression_sortie_max` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.plage_min` | cas_d_etude | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.plage_max` | cas_d_etude | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.debit_massique_-15C` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.debit_massique_25C` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.duree_charge_25C` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.energie_produite_prechauffe_-15C` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.energie_produite_prechauffe_25C` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.rte_prechauffe_-15C` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_Tamb.rte_prechauffe_25C` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_pmax.plage_min` | cas_d_etude | cité seulement dans la documentation (docs/registre.md) |
| `cas_pmax.plage_max` | cas_d_etude | cité seulement dans la documentation (docs/registre.md) |
| `cas_pmax.puissance_compresseur_300bar` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_pmax.optimum_prechauffe` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_pmax.optimum_sans_prechauffage` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_n.energie_produite_n1_sans` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_n.energie_produite_n1_avec` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_n.rte_n1_avec` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `cas_n.puissance_compresseur_n1` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage1.temperature_sortie` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage2.temperature_sortie` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage3.temperature_sortie` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage1.rapport_detente` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage2.rapport_detente` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage3.rapport_detente` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage2.debit_massique` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage1.puissance_mecanique` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage2.puissance_mecanique` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage3.puissance_mecanique` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage1.puissance_electrique` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage2.puissance_electrique` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage3.puissance_electrique` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `turbine.nb_etages_max` | cas_d_etude | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage1.puissance_chaleur_requise` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage2.puissance_chaleur_requise` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage3.puissance_chaleur_requise` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage1.energie_chaleur_requise` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage2.energie_chaleur_requise` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `turbine.etage3.energie_chaleur_requise` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `fig18.T_sortie_etage3_max` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `fig18.T_sortie_etages1a3_min` | resultat_publie | cité seulement dans la documentation (docs/registre.md) |
| `eau.cp_source` | propriete_physique | cité seulement dans la documentation (docs/composants/stockage_chaleur.md, docs/registre.md) |
| `zhangS.vanne.Cq` | propriete_physique | cité seulement dans la documentation (docs/registre.md) |
| `zhangS.turbine.T_entree` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `zhangS.turbine.pression_entree` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `zhangS.reservoir.pression_max` | equipement | cité seulement dans la documentation (docs/registre.md) |
| `wolfbudt.rte` | comparaison | cité seulement dans la documentation (docs/composants/stockage_chaleur.md, docs/formules.md, docs/registre.md) |
| `wolfbudt.demarrage` | comparaison | cité seulement dans la documentation (docs/registre.md) |
| `zhangZ.autodecharge_tes` | comparaison | cité seulement dans la documentation (docs/composants/attente.md, docs/registre.md) |
| `humidite.formulation` | propriete_physique | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `humidite.pression_max_validite` | propriete_physique | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `eau.enthalpie_fusion` | propriete_physique | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `reservoir.alu.limite_elastique` | propriete_physique | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `reservoir.pression_service` | hypothese | cité seulement dans la documentation (docs/formules.md, docs/registre.md) |
| `megapack.puissance` | comparaison | cité seulement dans la documentation (docs/registre.md) |
| `megapack.T_min` | comparaison | cité seulement dans la documentation (docs/registre.md) |
| `groupe_diesel.pci` | comparaison | cité seulement dans la documentation (docs/registre.md) |

