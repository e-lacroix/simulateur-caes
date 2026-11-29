# -*- coding: utf-8 -*-
"""Classement des paramètres du registre (phase 13) : catégorie,
installation, composant, équipement, et usages calculés.

Utilisé par ``generer_registre_phase0.py`` ; aucune valeur n'est
modifiée, aucun identifiant renommé. Les règles sont par préfixe
d'identifiant et par mots-clés, avec une table d'exceptions ; le
catalogue ``docs/registre.md`` et ses tests rendent le résultat
visible pour correction.
"""

from __future__ import annotations

import re
from pathlib import Path

CATEGORIES = ("equipement", "resultat_publie", "cas_d_etude",
              "comparaison", "propriete_physique", "hypothese")
COMPOSANTS_HORS_FABRIQUES = ("materiau", "air", "ambiance", "aucun")
TYPES_FABRIQUES = ("compresseur", "refroidisseur", "secheur",
                   "perte_debit", "reservoir_air", "stockage_chaleur",
                   "detente", "turbine", "attente")

JETONS_RESULTAT = {"energie", "rte", "puissance", "duree", "optimum",
                   "MAPE", "RMSE", "demarrage", "autodecharge"}
"""Jetons (entre points ou soulignés) qui désignent un résultat publié."""
MOTS_RESULTAT = ("debit_massique_", "T_sortie", "masse_min", "masse_max",
                 "T_min", "T_max", "nb_cycles", "fraction_", "masse_air",
                 "masse_eau", "p_sortie_", "p_entree_", "T_entree",
                 "chaleur_requise", "chaleur_sup130", "chaleur_totale")
"""Sous-chaînes qui désignent un résultat publié."""
SURCHARGES: dict[str, str] = {
    "tola.turbine.T_sortie_min": "cas_d_etude",
    "tola.compresseur.T_entree": "cas_d_etude",
    "zhangS.turbine.T_entree": "equipement",
    "shi.turbine.T_entree": "resultat_publie",
    "reservoir.alu.conductivite": "propriete_physique",
    "reservoir.alu.cp": "propriete_physique",
    "reservoir.alu.masse_volumique": "propriete_physique",
    "reservoir.alu.limite_elastique": "propriete_physique",
}
"""Catégorie forcée pour les identifiants que les règles classent mal."""


def _est_resultat(nom: str) -> bool:
    jetons = set(re.split(r"[._]", nom))
    return bool(jetons & JETONS_RESULTAT) or any(
        m in nom for m in MOTS_RESULTAT)

EQUIPEMENTS: dict[tuple[str, str], str] = {
    ("dormoy", "compresseur"): "Compresseur Sauer WP4351 Basic, 4 étages "
                               "à pistons (banc de Dormoy, ÉTS)",
    ("dormoy", "refroidisseur"): "Refroidisseurs intermédiaires air-air "
                                 "des 4 étages (banc de Dormoy)",
    ("dormoy", "secheur"): "Sécheur par adsorption (banc de Dormoy)",
    ("dormoy", "reservoir_air"): "20 bouteilles composites (8 × 320 L, "
                                 "12 × 270 L, aluminium + fibre de "
                                 "carbone, banc de Dormoy)",
    ("dormoy", "detente"): "Détendeur du banc de Dormoy (190 → 3 à "
                           "40 bar)",
    ("dormoy", "turbine"): "Turbine DEPRAG 3 étages (banc de Dormoy, "
                           "tableau 9)",
    ("dormoy", "stockage_chaleur"): "Cuves isolées du banc de Dormoy "
                                    "(calibration de l'isolant)",
    ("tola", "compresseur"): "Compresseurs CLP, CIP, CHP, CVHP "
                             "(centrale LTA-CAES de Tola, 10 MW)",
    ("tola", "turbine"): "Turbines TLP, TIP, THP (Tola)",
    ("tola", "refroidisseur"): "Échangeurs air / air et air / huile à "
                               "pincement (Tola, cas A et B)",
    ("tola", "stockage_chaleur"): "Cuves de gravier TES-LP, TES-IP, "
                                  "TES-HP (Tola, cas C)",
    ("tola", "reservoir_air"): "Caverne de Tola (6 500 m³)",
    ("shi", "compresseur"): "Compresseurs 1 à 4 (centrale A-CAES de "
                            "Shi, 100 MW)",
    ("shi", "turbine"): "Turbines 1 à 3 (Shi)",
    ("shi", "refroidisseur"): "Échangeurs à eau sous pression (Shi)",
    ("shi", "stockage_chaleur"): "Réservoirs d'eau chaude et froide sous "
                                 "pression (Shi)",
    ("shi", "reservoir_air"): "Réservoir d'air isochore de 118 000 m³ "
                              "(Shi)",
    ("zhangS", "turbine"): "Turbine de Zhang S. (point nominal)",
    ("zhangS", "reservoir_air"): "Caverne de Zhang S.",
    ("zhangS", "detente"): "Vannes ON/OFF et de réglage de Zhang S.",
}


def _installation(id_: str, source: str) -> str:
    tete = id_.split(".")[0]
    if tete in ("tola", "shi", "zhangS", "zhangZ", "wolfbudt", "megapack",
                "groupe_diesel"):
        return {"wolfbudt": "generique", "zhangZ": "generique"}.get(
            tete, tete)
    if tete in ("materiau", "air", "eau", "lit", "humidite", "isolation",
                "batterie", "caes", "centre_urgence", "meteo"):
        return "generique"
    if source.startswith("dormoy") or tete in (
            "compresseur", "refroidisseur", "secheur", "separateur",
            "reservoir", "detendeur", "turbine", "essai_charge",
            "essai_decharge", "dormoy_modele", "charge_55_190",
            "decharge_3etages", "fig18", "ambiance") or tete.startswith(
            "cas_"):
        return "dormoy"
    return "generique"


def _composant(id_: str) -> str:
    tete, *reste = id_.split(".")
    second = reste[0] if reste else ""
    direct = {
        "compresseur": "compresseur", "refroidisseur": "refroidisseur",
        "secheur": "secheur", "separateur": "secheur",
        "reservoir": "reservoir_air", "detendeur": "detente",
        "turbine": "turbine", "materiau": "materiau", "air": "air",
        "eau": "materiau", "lit": "stockage_chaleur",
        "isolation": "stockage_chaleur", "humidite": "air",
        "ambiance": "ambiance", "fig18": "compresseur",
    }
    if tete in direct:
        return direct[tete]
    if tete in ("tola", "shi", "zhangS"):
        if second.startswith("tes") or second in ("eau", "T_eau_froide",
                                                   "masse_eau"):
            return "stockage_chaleur"
        if second.startswith("compresseur") or second == "flugel_c":
            return "compresseur"
        if second.startswith("turbine") or second == "flugel":
            return "turbine"
        if second in ("cave", "reservoir", "masse_air"):
            return "reservoir_air"
        if second.startswith("pincement") or second in (
                "perte_charge_echangeur", "refroidisseur"):
            return "refroidisseur"
        if second == "huile":
            return "stockage_chaleur"
        if second == "vanne":
            return "detente"
        if second == "perte_charge_entree_reservoir":
            return "reservoir_air"
        if second in ("T_amb", "p_amb"):
            return "ambiance"
        return "aucun"
    if tete == "essai_decharge" and second in ("surface",
                                               "capacite_thermique_paroi",
                                               "volume",
                                               "temperature_paroi_initiale"):
        return "reservoir_air"
    if tete == "cas_base" and second == "turbine":
        return "turbine"
    return "aucun"


def _categorie(id_: str, niveau: str, source: str, unite: str) -> str:
    if id_ in SURCHARGES:
        return SURCHARGES[id_]
    tete, *reste = id_.split(".")
    nom = ".".join(reste)
    if tete in ("megapack", "groupe_diesel", "batterie", "caes",
                "wolfbudt", "zhangZ"):
        return "comparaison"
    if niveau == "hypothese":
        return "hypothese"
    if tete in ("materiau", "air", "eau", "lit", "humidite", "isolation"):
        return "propriete_physique"
    if tete == "detendeur" and reste and reste[0] == "cheayb":
        return "propriete_physique"
    if tete == "zhangS" and reste and reste[0] in ("flugel", "vanne"):
        return "propriete_physique"
    if tete == "dormoy_modele":
        return "resultat_publie"
    if tete in ("essai_charge", "essai_decharge"):
        return ("resultat_publie" if any(
            m in nom for m in ("energie", "duree", "puissance",
                               "debit_massique", "pression_arret"))
            else "cas_d_etude")
    if tete.startswith("cas_") or tete in ("fig18", "charge_55_190",
                                           "decharge_3etages"):
        if tete == "charge_55_190" and nom == "pression_min":
            return "cas_d_etude"
        return ("resultat_publie" if _est_resultat(nom)
                or unite in ("kWh", "kW", "min", "h")
                else "cas_d_etude")
    if tete == "turbine" and (nom in ("nb_etages_max", "rechauffage.source")):
        return "cas_d_etude"
    if source.startswith("dormoy") and niveau == "simulation_publiee":
        return "resultat_publie"
    if tete in ("tola", "shi", "zhangS"):
        if nom in ("T_amb", "p_amb") or nom.startswith((
                "debit_", "compresseur.debit", "tes.debit", "tes.T_entree",
                "tes.duree", "tes.T_sortie_min", "puissance_decharge",
                "duree_decharge", "duree_charge", "compresseur.T_sortie")):
            return "cas_d_etude"
        if _est_resultat(nom):
            return "resultat_publie"
        return "equipement"
    return "equipement"


def classer(id_: str, niveau: str, source: str,
            unite: str) -> tuple[str, str, str, str]:
    """(categorie, installation, composant, equipement) d'un paramètre."""
    categorie = _categorie(id_, niveau, source, unite)
    installation = _installation(id_, source)
    composant = _composant(id_)
    equipement = ""
    if categorie in ("equipement", "hypothese") and composant not in (
            "aucun", "ambiance", "materiau", "air"):
        equipement = EQUIPEMENTS.get(
            (installation, composant),
            f"{composant} de l'installation {installation} (équipement "
            f"non nommé : à compléter dans EQUIPEMENTS)")
    return categorie, installation, composant, equipement


# --- usages ------------------------------------------------------------------
_MOTIF_SCENARIO = re.compile(r"registre:([A-Za-z0-9_.\-]+)")


def usages(ids: list[str], racine: Path) -> dict[str, str]:
    """Pour chaque identifiant : scénarios (``registre:<id>``) et fichiers
    de code (``caes/``, ``validation/``, ``rapports/``, ``docs/*.py``,
    scripts de ``scenarios/``, racine) qui le citent entre guillemets ;
    les tests ne comptent pas comme usage. Chaîne « scénarios : a.yaml,
    b.yaml ; code : caes/x.py » ou vide (orphelin)."""
    par_id: dict[str, set[str]] = {i: set() for i in ids}
    code: dict[str, set[str]] = {i: set() for i in ids}
    dossier_sc = racine / "scenarios"
    for f in sorted(dossier_sc.rglob("*.yaml")):
        rel = f.relative_to(dossier_sc).as_posix()
        if rel.startswith("v1/"):
            continue
        texte = f.read_text(encoding="utf-8")
        for m in _MOTIF_SCENARIO.finditer(texte):
            cle = m.group(1).split("#", 1)[0]
            if cle in par_id:
                par_id[cle].add(rel)
    fichiers: list[Path] = []
    for d in ("caes", "validation", "rapports", "docs", "scenarios"):
        fichiers += sorted((racine / d).rglob("*.py"))
    fichiers += sorted(racine.glob("*.py"))
    ensemble = set(ids)
    motif_code = re.compile(r"[\"']([A-Za-z0-9_]+(?:\.[A-Za-z0-9_\-]+)+)"
                            r"[\"']")
    for f in fichiers:
        if "__pycache__" in f.parts:
            continue
        rel = f.relative_to(racine).as_posix()
        texte = f.read_text(encoding="utf-8", errors="replace")
        for m in motif_code.finditer(texte):
            if m.group(1) in ensemble:
                code[m.group(1)].add(rel)
        # préfixes construits : reg.si(pre + "masse_volumique"),
        # f"shi.compresseur.puissance_{i}", f"turbine.etage{i}.x"
        for m in re.finditer(r"[\"']([a-z_]+\.)[\"']", texte):
            pre = m.group(1)
            for i in ensemble:
                if i.startswith(pre):
                    code[i].add(rel + " (préfixe)")
        for m in re.finditer(
                r"f[\"']([A-Za-z_]+(?:\.[A-Za-z0-9_]+)*[._])\{", texte):
            pre = m.group(1)
            for i in ensemble:
                if i.startswith(pre):
                    code[i].add(rel + " (préfixe)")
    out: dict[str, str] = {}
    for i in ids:
        parts = []
        if par_id[i]:
            parts.append("scénarios : " + ", ".join(sorted(par_id[i])))
        if code[i]:
            parts.append("code : " + ", ".join(sorted(code[i])))
        out[i] = " ; ".join(parts)
    return out


def mentions_docs(ids: list[str], racine: Path) -> dict[str, list[str]]:
    """Fichiers Markdown de ``docs/`` et des fiches d'études qui citent
    l'identifiant (raison probable d'un orphelin : cité seulement dans la
    documentation)."""
    out: dict[str, list[str]] = {i: [] for i in ids}
    ensemble = set(ids)
    for f in sorted((racine / "docs").rglob("*.md")):
        rel = f.relative_to(racine).as_posix()
        texte = f.read_text(encoding="utf-8", errors="replace")
        for i in ensemble:
            if i in texte:
                out[i].append(rel)
    return out
