# -*- coding: utf-8 -*-
"""Catalogue lisible du registre (phase 13), généré depuis
``data/registre/parametres.csv`` et ``references.csv`` :

    python docs/generer_registre_md.py      # → docs/registre.md

1. schéma de la chaîne et glossaire ; 2. résumé chiffré ; 3. entrées des
modèles par installation → équipement → paramètre ; 4. valeurs de
comparaison (résultats publiés) avec le lien vers le tableau de bord ;
5. cas d'étude, points de comparaison, propriétés physiques, hypothèses ;
6. paramètres orphelins avec la raison probable. Sans dépendance externe ;
déterministe (un test vérifie que le fichier est à jour).
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "data" / "registre"))

from caes.registre import Parametre, Registre  # noqa: E402
from classification import mentions_docs  # noqa: E402

SORTIE = RACINE / "docs" / "registre.md"
TABLEAU_DE_BORD = RACINE / "rapports" / "validation" / "tableau_de_bord.csv"

LIBELLES = {
    "equipement": "Entrées des modèles (caractéristiques des machines)",
    "resultat_publie": "Valeurs de comparaison (résultats publiés)",
    "cas_d_etude": "Cas d'étude (réglages d'un essai ou d'un cas d'article)",
    "comparaison": "Points de comparaison (batteries, diesel, coûts)",
    "propriete_physique": "Propriétés physiques et coefficients de "
                          "corrélation",
    "hypothese": "Hypothèses du projet",
}
INSTALLATIONS = {
    "dormoy": "Banc d'essai de Dormoy et al. 2024 (ÉTS / Hydro-Québec, "
              "190 bar, 45 kW)",
    "tola": "Centrale LTA-CAES de Tola et al. 2022 (10 MW, simulation)",
    "shi": "Centrale A-CAES de Shi et al. 2024 (100 MW, prépublication)",
    "zhangS": "Système de Zhang S. et al. 2025 (vanne ON/OFF, tampon)",
    "generique": "Générique (matériaux, air, eau, corrélations, hypothèses "
                 "du projet)",
    "megapack": "Tesla Megapack (fiche 2020)",
    "groupe_diesel": "Génératrice Cat D100 GC (fiche 2020)",
}
COMPOSANTS = {
    "compresseur": "Compresseur", "refroidisseur": "Refroidisseurs",
    "secheur": "Sécheur", "perte_debit": "Perte de débit",
    "reservoir_air": "Réservoir d'air", "stockage_chaleur":
    "Stockage de chaleur", "detente": "Détendeur", "turbine": "Turbine",
    "attente": "Attente", "materiau": "Matériaux", "air": "Air et eau "
    "(propriétés)", "ambiance": "Ambiance", "aucun": "Installation entière "
    "ou grandeur sans composant",
}

SCHEMA = """```text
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
machine ou par étage (question ouverte dans `JOURNAL.md`)."""

GLOSSAIRE = [
    ("compresseur", "machine qui pousse l'air dans un volume de plus en "
     "plus petit pour en monter la pression ; l'air chauffe en même "
     "temps (comme une pompe à vélo)."),
    ("étage", "une des compressions (ou détentes) successives : on ne "
     "passe pas de 1 à 190 bar d'un coup, mais en quatre fois, avec un "
     "refroidissement entre chaque."),
    ("turbine", "machine qui laisse l'air se détendre à travers des "
     "aubes et récupère l'énergie sur un arbre ; l'air en sort froid."),
    ("détendeur", "vanne qui abaisse la pression du réservoir (190 bar) "
     "à celle que la turbine accepte (40 bar) sans produire de travail : "
     "l'énergie correspondante est perdue."),
    ("refroidisseur", "échangeur qui retire à l'air la chaleur de "
     "compression ; dans ce projet, cette chaleur peut être gardée dans "
     "une cuve pour réchauffer l'air avant la turbine."),
    ("sécheur", "appareil qui enlève la vapeur d'eau de l'air comprimé ; "
     "celui de Dormoy rejette 19 % de l'air pour se régénérer."),
    ("rendement isentropique", "rapport entre le travail idéal (sans "
     "frottement ni échange de chaleur) et le travail réel d'une machine ; "
     "0,86 veut dire 14 % de pertes internes."),
    ("rendement polytropique", "même idée, mais défini étage par étage "
     "infinitésimal : il ne dépend pas du rapport de pression, ce qui le "
     "rend plus commode pour comparer des machines."),
    ("rendement mécanique", "part du travail qui traverse les paliers et "
     "les engrenages sans se perdre en frottement."),
    ("rendement électrique", "part de l'énergie qui traverse le moteur ou "
     "la génératrice sans se perdre en chaleur."),
    ("point nominal", "les conditions (pression, température, débit) pour "
     "lesquelles une machine a été conçue et où son rendement est garanti "
     "par le fabricant ; ailleurs, il baisse."),
    ("niveau de preuve", "d'où vient un chiffre : `mesure` (relevé sur une "
     "vraie machine), `fabricant` (fiche technique), `calibration` (ajusté "
     "pour reproduire une mesure), `simulation_publiee` (sorti d'un "
     "modèle d'un article), `calcul_personnel` (dérivé par nous d'autres "
     "chiffres), `hypothese` (choisi faute de donnée)."),
    ("entrée et valeur de comparaison", "une **entrée** est un chiffre que "
     "le simulateur lit pour calculer (un rendement, un volume) ; une "
     "**valeur de comparaison** est un chiffre publié que le simulateur "
     "doit retrouver (une énergie, une durée) : elle ne sert jamais au "
     "calcul."),
]


def _valeur(p: Parametre) -> str:
    if p.valeur is None:
        return f"{p.valeur_min:g} à {p.valeur_max:g}"
    if isinstance(p.valeur, str):
        return p.valeur
    v = f"{p.valeur:g}"
    if p.valeur_min is not None:
        v += f" ({p.valeur_min:g} à {p.valeur_max:g})"
    return v


def _unite(p: Parametre) -> str:
    return "" if p.unite in ("-", "texte") else p.unite


def _usages_courts(p: Parametre) -> str:
    if not p.utilise_par:
        return "**aucun**"
    texte = p.utilise_par
    if len(texte) > 110:
        n_sc = texte.count(".yaml")
        n_py = texte.count(".py")
        return f"{n_sc} scénario(s), {n_py} fichier(s) de code"
    return texte.replace("scénarios : ", "").replace("code : ", "code : ")


def _lignes_validation() -> dict[str, list[dict[str, str]]]:
    """Lignes du tableau de bord par identifiant du registre cité dans
    la colonne « grandeur » ou par valeur de référence."""
    if not TABLEAU_DE_BORD.exists():
        return {}
    with open(TABLEAU_DE_BORD, encoding="utf-8", newline="") as f:
        return {"__toutes__": list(csv.DictReader(f))}


def _lien_tableau(p: Parametre, lignes: list[dict[str, str]]) -> str:
    """Ligne du tableau de bord dont la valeur de référence est celle du
    paramètre (même unité d'affichage) : lien textuel."""
    if p.valeur is None or isinstance(p.valeur, str):
        return ""
    for lg in lignes:
        try:
            ref = float(lg["reference"])
        except ValueError:
            continue
        candidats = {float(p.valeur)}
        if p.unite in ("%", "-"):
            candidats |= {float(p.valeur) * 100, float(p.valeur) / 100}
        if p.unite == "MWh":
            candidats.add(float(p.valeur) * 1000)
        if any(abs(ref - c) <= 1e-6 * max(1.0, abs(ref)) for c in candidats):
            return (f"tableau de bord : « {lg['grandeur']} » → "
                    f"{lg['verdict']} ({float(lg['ecart_pct']):+.1f} %)")
    return ""


def section_entrees(reg: Registre, L: list[str]) -> None:
    L.append("## 3. Entrées des modèles : les machines décrites\n")
    L.append("Ce sont les chiffres que le simulateur **lit** ; ils sont "
             "regroupés par installation, puis par équipement. La colonne "
             "« utilisé par » dit quels scénarios (`registre:<id>`) ou "
             "quels fichiers de code citent le paramètre ; « aucun » "
             "signale un orphelin (section 6).\n")
    par_inst: dict[str, dict[str, list[Parametre]]] = defaultdict(
        lambda: defaultdict(list))
    for p in reg.par_categorie("equipement"):
        cle = p.equipement or f"({COMPOSANTS.get(p.composant, p.composant)}"
        if not p.equipement:
            cle += ", sans équipement désigné)"
        par_inst[p.installation][cle].append(p)
    for inst in sorted(par_inst, key=lambda k: list(INSTALLATIONS).index(k)
                       if k in INSTALLATIONS else 99):
        L.append(f"### {INSTALLATIONS.get(inst, inst)}\n")
        for equip, params in par_inst[inst].items():
            L.append(f"#### {equip}\n")
            L.append("| Paramètre | Valeur | Unité | Conditions | Niveau | "
                     "Source (localisation) | Utilisé par |")
            L.append("|---|---|---|---|---|---|---|")
            for p in params:
                L.append(f"| `{p.id}`<br>{p.nom} | {_valeur(p)} | "
                         f"{_unite(p)} | {p.conditions} | {p.niveau_preuve} "
                         f"| {p.source_id} ({p.localisation}) | "
                         f"{_usages_courts(p)} |")
            L.append("")


def section_simple(reg: Registre, categorie: str, L: list[str],
                   numero: str, lignes_tb: list[dict[str, str]],
                   intro: str) -> None:
    params = reg.par_categorie(categorie)
    L.append(f"## {numero}. {LIBELLES[categorie]}\n")
    L.append(intro + "\n")
    par_inst: dict[str, list[Parametre]] = defaultdict(list)
    for p in params:
        par_inst[p.installation].append(p)
    for inst in sorted(par_inst, key=lambda k: list(INSTALLATIONS).index(k)
                       if k in INSTALLATIONS else 99):
        L.append(f"### {INSTALLATIONS.get(inst, inst)}\n")
        avec_lien = categorie == "resultat_publie"
        L.append("| Paramètre | Valeur | Unité | Composant | Niveau | "
                 "Source (localisation) | "
                 + ("Tableau de bord |" if avec_lien else "Utilisé par |"))
        L.append("|---|---|---|---|---|---|---|")
        for p in par_inst[inst]:
            der = (_lien_tableau(p, lignes_tb) or "–") if avec_lien \
                else _usages_courts(p)
            L.append(f"| `{p.id}`<br>{p.nom} | {_valeur(p)} | {_unite(p)} "
                     f"| {COMPOSANTS.get(p.composant, p.composant)} | "
                     f"{p.niveau_preuve} | {p.source_id} ({p.localisation}) "
                     f"| {der} |")
        L.append("")


def section_orphelins(reg: Registre, L: list[str]) -> None:
    orph = reg.orphelins()
    docs = mentions_docs([p.id for p in orph], RACINE)
    L.append("## 6. Paramètres orphelins\n")
    L.append(f"{len(orph)} paramètres ne sont cités par aucun scénario ni "
             f"aucun fichier de code. Ils ne sont pas supprimés : ils "
             f"documentent une machine ou un cas d'article, et "
             f"l'utilisateur décide de leur sort (`JOURNAL.md`, questions "
             f"ouvertes). Raison probable, d'après la catégorie et les "
             f"mentions dans `docs/`.\n")
    L.append("| Paramètre | Catégorie | Raison probable |")
    L.append("|---|---|---|")
    for p in orph:
        if docs[p.id]:
            raison = "cité seulement dans la documentation (" + ", ".join(
                docs[p.id][:3]) + ")"
        elif p.categorie == "resultat_publie":
            raison = ("cas d'article non reproduit par le tableau de bord "
                      "(analyse paramétrique de Dormoy ou chiffre non "
                      "comparé)")
        elif p.categorie == "cas_d_etude":
            raison = "réglage d'un cas d'article non reproduit"
        elif p.categorie == "equipement":
            raison = ("caractéristique descriptive de la machine (fiche "
                      "technique) que les modèles ne lisent pas")
        elif p.categorie == "comparaison":
            raison = "point de comparaison non repris par un rapport"
        elif p.categorie == "propriete_physique":
            raison = ("propriété non lue par les modèles actuels (ou "
                      "intégrée dans CoolProp)")
        else:
            raison = "hypothèse déclarée pour mémoire"
        L.append(f"| `{p.id}` | {p.categorie} | {raison} |")
    L.append("")


def generer() -> str:
    reg = Registre.charger()
    lignes_tb = _lignes_validation().get("__toutes__", [])
    params = list(reg.parametres.values())
    L = ["# Le registre scientifique, lisible\n",
         "*Généré par `python docs/generer_registre_md.py` depuis "
         "`data/registre/parametres.csv` et `references.csv` (ne pas "
         "éditer à la main). Chaque chiffre du simulateur est ici avec sa "
         "source, son unité, son niveau de preuve, sa catégorie et ceux "
         "qui s'en servent. Le suivi des modèles qui lisent ces entrées "
         "est dans `suivi-modeles.md`.*\n",
         "## 1. La chaîne et les mots\n", SCHEMA, "",
         "### Glossaire\n"]
    for mot, texte in GLOSSAIRE:
        L.append(f"- **{mot}** : {texte}")
    L.append("")
    # --- résumé -----------------------------------------------------------
    L.append("## 2. Résumé chiffré\n")
    c_cat = Counter(p.categorie for p in params)
    c_inst = Counter(p.installation for p in params)
    c_comp = Counter(p.composant for p in params)
    c_niv = Counter(p.niveau_preuve for p in params)
    n_orph = len(reg.orphelins())
    L.append(f"{len(params)} paramètres, {len(reg.references)} références, "
             f"{n_orph} orphelins.\n")
    L.append("| Catégorie | Nombre | Ce que c'est |")
    L.append("|---|---|---|")
    for cat in LIBELLES:
        L.append(f"| `{cat}` | {c_cat.get(cat, 0)} | {LIBELLES[cat]} |")
    L.append("\n| Installation | Nombre |\n|---|---|")
    for inst, n in sorted(c_inst.items(), key=lambda x: -x[1]):
        L.append(f"| {INSTALLATIONS.get(inst, inst)} | {n} |")
    L.append("\n| Composant | Nombre |\n|---|---|")
    for comp, n in sorted(c_comp.items(), key=lambda x: -x[1]):
        L.append(f"| {COMPOSANTS.get(comp, comp)} (`{comp}`) | {n} |")
    L.append("\n| Niveau de preuve | Nombre |\n|---|---|")
    for niv, n in sorted(c_niv.items(), key=lambda x: -x[1]):
        L.append(f"| `{niv}` | {n} |")
    L.append("")
    section_entrees(reg, L)
    section_simple(reg, "resultat_publie", L, "4", lignes_tb,
                   "Ces chiffres sont **publiés par les articles** et "
                   "servent à vérifier le simulateur : ils ne sont jamais "
                   "lus pour calculer. Quand le tableau de bord de "
                   "validation (`rapports/validation/tableau_de_bord.md`) "
                   "compare l'un d'eux, la dernière colonne donne le "
                   "verdict.")
    section_simple(reg, "cas_d_etude", L, "5a", lignes_tb,
                   "Réglages d'un essai mesuré ou d'un cas simulé par un "
                   "article (pressions initiales, durées, plages d'une "
                   "analyse paramétrique) : utiles pour reproduire le cas, "
                   "pas des caractéristiques de machine.")
    section_simple(reg, "comparaison", L, "5b", lignes_tb,
                   "Solutions concurrentes et coûts, utilisés par les "
                   "scénarios d'exemple (centre d'urgence).")
    section_simple(reg, "propriete_physique", L, "5c", lignes_tb,
                   "Propriétés de matériaux, de l'air et de l'eau, et "
                   "coefficients de corrélations publiées (Wakao, Ergun, "
                   "Cheayb, Flügel).")
    section_simple(reg, "hypothese", L, "5d", lignes_tb,
                   "Chiffres choisis par le projet faute de donnée publiée, "
                   "avec la raison dans les notes du registre : à "
                   "remplacer dès qu'une source existe.")
    section_orphelins(reg, L)
    return "\n".join(L) + "\n"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    texte = generer()
    SORTIE.write_text(texte, encoding="utf-8")
    print(f"écrit : {SORTIE} ({len(texte.splitlines())} lignes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
