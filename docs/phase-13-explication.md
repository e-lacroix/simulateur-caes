# Phase 13 : lire le registre et le suivi des modèles

*Explication en langage simple (niveau secondaire 5). Phase 13 du simulateur, novembre 2026. Les deux documents sont `docs/registre.md` et `docs/suivi-modeles.md`, générés par `python docs/generer_registre_md.py` et `python docs/generer_suivi_modeles.py` (ou `python generer_tout.py --etapes registre_md,suivi_modeles`). Rien dans cette phase ne change un résultat : elle change la façon de les présenter.*

## La question

Le registre a grossi phase après phase : 377 lignes. Chacune a sa source et son niveau de preuve, mais un juge qui l'ouvre voit un long tableau où le rendement de la turbine DEPRAG côtoie l'énergie que Dormoy a mesurée, la masse d'un Megapack et une plage de température d'une analyse paramétrique. Rien ne dit lequel de ces chiffres **sert à calculer** et lequel sert à **vérifier**, ni quelle machine chaque chiffre décrit, ni qui l'utilise. Et de l'autre côté, la bibliothèque compte 28 modèles répartis dans 9 types de composants, sans page qui dise lesquels sont validés sur une mesure et lesquels n'ont jamais été comparés à rien.

La phase 13 ajoute cinq colonnes au registre et deux documents générés, sans renommer un seul identifiant ni changer une seule valeur.

## Les cinq colonnes

| Colonne | Ce qu'elle dit | Exemple |
|---|---|---|
| `categorie` | la nature du chiffre : `equipement` (caractéristique d'une machine, lue par un modèle), `resultat_publie` (chiffre à retrouver, jamais lu pour calculer), `cas_d_etude` (réglage d'un essai), `comparaison` (batterie, diesel, coûts), `propriete_physique` (matériau, air, coefficient de corrélation), `hypothese` | `essai_charge.energie_consommee` est un `resultat_publie` : 396 kWh mesurés, que le simulateur doit retrouver (il trouve 386) |
| `installation` | la machine ou la centrale décrite, pas l'article | `tola.tes_lp.volume` décrit l'installation `tola` |
| `composant` | le type de composant de la bibliothèque qui lit ce chiffre | `reservoir.K_global` → `reservoir_air` |
| `equipement` | la machine, en clair | « Turbine DEPRAG 3 étages (banc de Dormoy, tableau 9) » |
| `utilise_par` | **calculé** à chaque régénération : les scénarios qui citent `registre:<id>` et les fichiers de code qui citent l'identifiant ; vide = orphelin | `reservoir.volume_total` : 22 scénarios |

Les quatre premières viennent de règles (`data/registre/classification.py`) : le préfixe de l'identifiant, des mots-clés (« energie », « puissance », « rte » sont des résultats), le niveau de preuve, et une table d'exceptions. Les règles se trompent parfois ; le catalogue rend l'erreur visible et une ligne suffit à la corriger. La cinquième n'est jamais saisie : un programme la recalcule en lisant le dépôt, donc elle ne peut pas mentir.

## Un chiffre suivi de bout en bout : le rendement mécanique de l'étage 1 de la turbine

**D'où il vient.** `docs/registre.md`, section 3, installation « Banc d'essai de Dormoy », équipement « Turbine DEPRAG 3 étages » : `turbine.etage1.rendement_mecanique` = 53 %, unité `%`, conditions « conditions nominales », niveau `fabricant`, source `dormoy2024supp` (tableau 9). Donc : un chiffre du fabricant, pas une mesure du banc, valable au point nominal (40 bar, 130 °C, 0,321 kg/s) et nulle part ailleurs.

**Qui l'utilise.** La colonne « utilisé par » dit 22 scénarios : B, C, D, E, D_hiver, les décharges à 3 étages, les variantes et les scénarios d'humidité et d'exemple. Les scénarios A et `dormoy_decharge_base` ne sont pas dans la liste : leur turbine à un étage emprunte les chiffres de **l'étage 3**, et le fichier YAML le dit maintenant en commentaire.

**Ce qu'il vaut ailleurs.** Dans la même section, les autres turbines du registre : Tola donne un rendement polytropique de 0,86 pour ses trois turbines de 10 MW (simulation publiée), Shi un rendement isentropique de 0,90 (prépublication), Zhang S. 0,88 au point nominal. Ce ne sont pas les mêmes rendements (mécanique chez DEPRAG, polytropique ou isentropique ailleurs : voir le glossaire en tête du catalogue), ni les mêmes tailles. Le 53 % de la DEPRAG n'est pas « mauvais » : c'est le rendement mécanique d'une petite turbine à air de 60 kW, qui s'ajoute à son rendement de détente (indice polytropique 1,27) et à celui de la génératrice (90 %).

**Qui le lit dans le code.** `docs/suivi-modeles.md`, fiche `turbine` / `polytropique_deprag` : le paramètre `etages.rendement_mecanique` est obligatoire pour ce modèle (F17), le modèle est « validé sur simulation publiée » (ses onze lignes du tableau de bord, étages 1 à 3 de la DEPRAG, décharge et cycle à 3 étages, viennent de chiffres de fabricant ou de simulations de Dormoy, pas de mesures : il n'y avait pas de turbine sur le banc), couvert par dix fichiers de tests, utilisé par 21 scénarios.

En cinq minutes, on sait ce que vaut le chiffre, d'où il vient, ce qu'il n'est pas, et ce qui en dépend.

## Lire le suivi des modèles

Le tableau en tête de `docs/suivi-modeles.md` donne, pour chaque modèle, son **état** : le plus haut niveau atteint.

| État | Sens | Combien |
|---|---|---|
| validé sur mesure | au moins une ligne du tableau de bord comparée à une **mesure** réelle est reproduite ou expliquée | 8 |
| validé sur simulation publiée | idem, mais contre une simulation d'article ou une fiche de fabricant | 12 |
| testé, non validé | des tests vérifient ses bilans et ses cas limites, mais aucune donnée publiée ne le compare | 8 |
| non testé | rien | 0 |

Exemple de lecture : « Quels modèles de détendeur existent, et lequel est validé sur des mesures ? » Quatre lignes `detente` : `isenthalpique` et `cheayb` sont validés sur mesure (la durée de l'essai de décharge de Dormoy, à −1,9 %), `pression_glissante` sur simulation publiée (Shi, Tola), `isotherme` est un réglage idéal, jamais validé parce qu'il n'est pas physique. La liste « Ce qui manque » dit ensuite ce qui n'a encore aucune ligne de validation : le séparateur d'eau, l'huile à deux réservoirs, la formule de Flügel, les pertes pendant l'attente. C'est la liste des données à trouver.

Un piège évité : les modèles marqués « réglage idéal » (`aucun`, `sans_pertes`, `source_externe`, `huile_ideale`, `isotherme`) ne sont pas des machines. Les compter comme validés parce qu'ils apparaissent dans un scénario validé serait une erreur ; le tableau le signale.

## Ce que chaque composant déclare maintenant

Chaque composant porte la liste de ses paramètres par modèle (`SPECS`) : nom, unité, obligatoire ou non, sous-bloc. Le suivi s'en sert pour écrire les tableaux « paramètres demandés » sans recopier le code. Et `python -m caes verifier` s'en sert aussi : une clé que le modèle ne lit pas (`efficacite` sur un refroidisseur à `pincement`, une faute de frappe) donne un avertissement au lieu d'être ignorée en silence. Un test vérifie qu'aucun scénario du dépôt n'en a.

## Les orphelins

89 paramètres ne sont cités par aucun scénario ni aucun fichier de code. Le catalogue les liste avec la raison probable : des caractéristiques de fiche technique que les modèles ne lisent pas (vitesse de rotation du compresseur, masse de chaque couche des bouteilles), des résultats d'analyses paramétriques de Dormoy que le tableau de bord ne reproduit pas (cas à −15 °C, à 300 bar, à indice 1), des propriétés citées seulement dans la documentation. Ils ne sont pas supprimés : c'est à l'utilisateur de décider, et la liste est là pour ça.

## À retenir

1. Un chiffre du registre est maintenant une entrée, une valeur de comparaison, un réglage de cas, un point de comparaison, une propriété ou une hypothèse : on ne mélange plus ce qu'on lit et ce qu'on doit retrouver.
2. « Utilisé par » est calculé, jamais écrit à la main : un chiffre orphelin se voit.
3. Chaque modèle a un état lu dans le dépôt lui-même ; huit sont validés sur des mesures, douze sur des simulations publiées, huit seulement testés, et la liste de ce qui manque est le programme de travail.
