# -*- coding: utf-8 -*-
"""Suivi des modèles (phase 13) : pour chaque type de composant de
``FABRIQUES`` et chaque modèle de sa liste ``MODELES``, une fiche lue
automatiquement dans le code, le registre, les scénarios, les tests et
le tableau de bord de validation.

    python docs/generer_suivi_modeles.py      # → docs/suivi-modeles.md

Rubriques : ce que fait le modèle (docstring), fichier et fiches de
formule (renvois ``#Fxx`` du code), paramètres demandés (``SPECS`` du
composant), machines du registre qui peuvent l'alimenter (colonnes
``composant`` et ``equipement``), scénarios qui l'utilisent (variantes à
part), tests qui le couvrent (recherche du nom du modèle ou d'un
scénario qui l'utilise), lignes de validation (tableau de bord, filtrées
par le composant que la ligne désigne), avertissements (textes passés à
``avertir()``), et l'**état** : le plus haut niveau atteint. Sans
dépendance externe ; déterministe (un test vérifie qu'il est à jour).
"""

from __future__ import annotations

import ast
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from caes.composants import FABRIQUES  # noqa: E402
from caes.composants.base import Composant  # noqa: E402
from caes.registre import Registre  # noqa: E402

SORTIE = RACINE / "docs" / "suivi-modeles.md"
TABLEAU_DE_BORD = RACINE / "rapports" / "validation" / "tableau_de_bord.csv"
ETATS = ("validé sur mesure", "validé sur simulation publiée",
         "testé, non validé", "non testé")
MOTS_COMPOSANT = {
    "compresseur": ("compresseur", "compression", "chaîne de charge",
                    "cycle"),
    "refroidisseur": ("refroidisseur", "pincement", "chaîne de charge",
                      "cycle"),
    "secheur": ("sécheur", "chaîne de charge (compresseur", "cycle"),
    "perte_debit": ("chaîne de charge (compresseur", "cycle"),
    "reservoir_air": ("réservoir", "caverne", "chaîne de charge", "cycle"),
    "stockage_chaleur": ("cuve", "lit de gravier", "stockage d'eau",
                         "réchauffage", "cycle"),
    "detente": ("détendeur", "pression glissante", "chaîne de décharge",
                "décharge à", "cycle"),
    "turbine": ("turbine", "chaîne de décharge", "décharge à", "cycle"),
    "attente": ("cycle",),
}
"""Mots de la colonne « composant » du tableau de bord qui désignent un
type : une ligne de validation n'est attribuée à un modèle que si elle
désigne son type."""


# --- lecture du code ---------------------------------------------------------
def _module_source(type_: str) -> tuple[Path, str]:
    chemin = RACINE / "caes" / "composants" / type_ / "__init__.py"
    if not chemin.exists():   # perte_debit vit dans secheur/
        chemin = RACINE / "caes" / "composants" / "secheur" / "__init__.py"
    return chemin, chemin.read_text(encoding="utf-8")


def _fichier_modele(type_: str, modele: str) -> Path | None:
    dossier = RACINE / "caes" / "composants" / type_
    cand = dossier / f"{modele}.py"
    if cand.exists():
        return cand
    for f in sorted(dossier.glob("*.py")):
        if f.name != "__init__.py" and modele in f.read_text(
                encoding="utf-8")[:3000]:
            return f
    return None


def _description(type_: str, modele: str, cls: type[Composant]) -> str:
    """Puce ``* ``modele`` : …`` de la docstring du paquet, sinon la
    docstring du fichier du modèle, sinon celle de la classe."""
    chemin, texte = _module_source(type_)
    doc = ast.get_docstring(ast.parse(texte)) or ""
    m = re.search(rf"^\* ``{re.escape(modele)}``(.*?)(?=^\* ``|\Z)", doc,
                  re.S | re.M)
    if m:
        phrase = " ".join(m.group(1).split())
        phrase = phrase.lstrip(" :")
        return phrase
    f = _fichier_modele(type_, modele)
    if f is not None:
        d = ast.get_docstring(ast.parse(f.read_text(encoding="utf-8")))
        if d:
            return " ".join(d.split("\n\n")[0].split())
    d = (cls.__doc__ or "").strip().split("\n\n")[0]
    return " ".join(d.split())


def _fiches(type_: str, modele: str) -> list[str]:
    chemin, texte = _module_source(type_)
    fiches = set(re.findall(r"#F(\d\d)", texte))
    f = _fichier_modele(type_, modele)
    if f is not None:
        fiches |= set(re.findall(r"#F(\d\d)",
                                 f.read_text(encoding="utf-8")))
    # restreindre aux fiches citées dans la puce du modèle quand elle en
    # cite ; sinon toutes celles du module
    desc = _description(type_, modele, FABRIQUES[type_])
    propres = set(re.findall(r"#?F(\d\d)", desc))
    return sorted(propres or fiches)


def _avertissements(type_: str) -> list[str]:
    """Textes (parties constantes) passés à ``avertir()`` dans le module
    du type et ses fichiers de modèles."""
    textes: list[str] = []
    dossier = RACINE / "caes" / "composants" / type_
    fichiers = [dossier / "__init__.py"] if dossier.exists() else []
    if not dossier.exists():   # perte_debit
        fichiers = [RACINE / "caes" / "composants" / "secheur"
                    / "__init__.py"]
    fichiers += [f for f in sorted(dossier.glob("*.py"))
                 if f.name != "__init__.py"] if dossier.exists() else []
    for f in fichiers:
        arbre = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(arbre):
            if (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "avertir" and node.args):
                textes.append(_texte_constant(node.args[0]))
    uniques = []
    for t in textes:
        t = " ".join(t.split())
        if t and t not in uniques:
            uniques.append(t)
    return uniques


def _texte_constant(node: ast.AST) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(str(v.value))
            else:
                parts.append("…")
        return "".join(parts)
    if isinstance(node, ast.BinOp):
        return _texte_constant(node.left) + _texte_constant(node.right)
    if isinstance(node, ast.Name):
        return f"<{node.id}>"
    return ""


# --- scénarios, tests, validation --------------------------------------------
def _scenarios_par_modele() -> dict[tuple[str, str], list[str]]:
    out: dict[tuple[str, str], list[str]] = defaultdict(list)
    dossier = RACINE / "scenarios"
    for f in sorted(dossier.rglob("*.yaml")):
        rel = f.relative_to(dossier).as_posix()
        if rel.startswith(("v1/", "analyse/")):
            continue
        brut = yaml.safe_load(f.read_text(encoding="utf-8"))
        if not isinstance(brut, dict):
            continue
        for bloc in (brut.get("composants") or {}).values():
            if not isinstance(bloc, dict) or "type" not in bloc:
                continue
            t = str(bloc["type"])
            if t not in FABRIQUES:
                continue
            m = str(bloc.get("modele", FABRIQUES[t].MODELES[0]))
            if rel not in out[(t, m)]:
                out[(t, m)].append(rel)
    return out


def _tests_par_modele(scenarios: dict[tuple[str, str], list[str]]
                      ) -> dict[tuple[str, str], list[str]]:
    """Fichiers de tests qui citent le modèle entre guillemets, ou qui
    citent un scénario qui l'utilise."""
    fichiers = {f: f.read_text(encoding="utf-8")
                for f in sorted((RACINE / "tests").glob("test_*.py"))}
    out: dict[tuple[str, str], list[str]] = defaultdict(list)
    tous = [(t, m) for t, cls in FABRIQUES.items() for m in cls.MODELES]
    for (t, m) in tous:
        scs = scenarios.get((t, m), [])
        noms_sc = [Path(s).name for s in scs]
        for f, texte in fichiers.items():
            cite = (re.search(rf"[\"']{re.escape(m)}[\"']", texte)
                    is not None)
            if not cite:
                cite = any(n in texte for n in noms_sc)
            if not cite and m == FABRIQUES[t].MODELES[0]:
                # modèle par défaut : un test qui construit le type sans
                # préciser le modèle l'utilise
                cite = re.search(rf"[\"']{re.escape(t)}[\"']", texte) \
                    is not None
            if cite:
                out[(t, m)].append(f.name)
    for t, cls in FABRIQUES.items():
        for m in cls.MODELES:
            out.setdefault((t, m), [])
    return out


def _validation_par_modele(scenarios: dict[tuple[str, str], list[str]]
                           ) -> dict[tuple[str, str], list[dict[str, str]]]:
    out: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    if not TABLEAU_DE_BORD.exists():
        return out
    with open(TABLEAU_DE_BORD, encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f))
    dossier = RACINE / "scenarios"
    for lg in lignes:
        noms = re.findall(r"([A-Za-z0-9_/]+\.yaml)", lg["scenario"])
        modeles_ligne: set[tuple[str, str]] = set()
        if "lit_gravier.py" in lg["scenario"]:
            # vérification du lit seul (phase 4), sans scénario YAML
            modeles_ligne.add(("stockage_chaleur", "gravier"))
        for n in noms:
            chemin = dossier / n
            if not chemin.exists():
                continue
            brut = yaml.safe_load(chemin.read_text(encoding="utf-8"))
            for bloc in (brut.get("composants") or {}).values():
                if isinstance(bloc, dict) and bloc.get("type") in FABRIQUES:
                    t = str(bloc["type"])
                    m = str(bloc.get("modele", FABRIQUES[t].MODELES[0]))
                    modeles_ligne.add((t, m))
        # --modifier composants.x.modele=y
        for m_mod in re.finditer(r"modele=([a-z_]+)", lg["scenario"]):
            for (t, _m) in list(modeles_ligne):
                if m_mod.group(1) in FABRIQUES[t].MODELES:
                    modeles_ligne.add((t, m_mod.group(1)))
        comp = lg["composant"].lower()
        for (t, m) in modeles_ligne:
            if any(mot in comp for mot in MOTS_COMPOSANT.get(t, ())):
                out[(t, m)].append(lg)
    return out


def _etat(tests: list[str], validation: list[dict[str, str]]) -> str:
    bons = [v for v in validation
            if v["verdict"] in ("reproduit", "écart expliqué")]
    if any(v["nature"] == "mesure" for v in bons):
        return ETATS[0]
    if any(v["nature"] in ("simulation publiée", "fabricant")
           for v in bons):
        return ETATS[1]
    if tests:
        return ETATS[2]
    return ETATS[3]


def _machines(reg: Registre, type_: str) -> list[str]:
    noms = []
    for p in reg.parametres.values():
        if p.composant == type_ and p.equipement and p.equipement not in noms:
            noms.append(p.equipement)
    return noms


def _page_mentionne(type_: str, modele: str) -> bool:
    page = RACINE / "docs" / "composants" / (
        "secheur.md" if type_ == "perte_debit" else f"{type_}.md")
    return page.exists() and f"`{modele}`" in page.read_text(
        encoding="utf-8")


# --- génération --------------------------------------------------------------
def generer() -> str:
    reg = Registre.charger()
    scenarios = _scenarios_par_modele()
    tests = _tests_par_modele(scenarios)
    validation = _validation_par_modele(scenarios)
    L = ["# Suivi des modèles de la bibliothèque\n",
         "*Généré par `python docs/generer_suivi_modeles.py` (ne pas "
         "éditer à la main) depuis le code (`caes/composants/`), le "
         "registre, les scénarios, les tests et le tableau de bord de "
         "validation. Pour chaque type de composant et chaque modèle : ce "
         "qu'il fait, ce qu'il demande, qui l'alimente, qui l'utilise, "
         "qui le teste, ce qui le valide, et son **état**, le plus haut "
         "niveau atteint parmi : validé sur mesure, validé sur simulation "
         "publiée, testé non validé, non testé. Le registre lisible est "
         "dans `registre.md`.*\n",
         "Les modèles marqués « réglage idéal » désactivent une fonction "
         "ou décrivent un cas parfait (`aucun`, `sans_pertes`, "
         "`source_externe`, `huile_ideale`, `isotherme`) : ce ne sont pas "
         "des équipements, et on ne les valide pas.\n",
         "## Tableau récapitulatif\n",
         "| Composant | Modèle | État | Scénarios (dont variantes) | "
         "Lignes de validation (reproduites) | Tests | Fiches |",
         "|---|---|---|---|---|---|---|"]
    fiches: list[str] = []
    manques: dict[str, list[str]] = defaultdict(list)
    for t, cls in FABRIQUES.items():
        for m in cls.MODELES:
            scs = scenarios.get((t, m), [])
            var = [s for s in scs if s.startswith("variantes/")]
            val = validation.get((t, m), [])
            reprod = [v for v in val if v["verdict"] == "reproduit"]
            tst = tests.get((t, m), [])
            etat = _etat(tst, val)
            ideal = m in cls.REGLAGES_IDEAUX
            fiches_f = _fiches(t, m)
            etat_txt = f"{etat}" + (" (réglage idéal)" if ideal else "")
            L.append(f"| `{t}` | `{m}` | {etat_txt} | {len(scs)} "
                     f"({len(var)}) | {len(val)} ({len(reprod)}) | "
                     f"{len(tst)} | " + ", ".join(f"F{x}" for x in fiches_f)
                     + " |")
            if not ideal and not val:
                manques["sans ligne de validation"].append(f"{t}/{m}")
            if not scs:
                manques["sans scénario"].append(f"{t}/{m}")
            if not fiches_f:
                manques["sans fiche de formule"].append(f"{t}/{m}")
            if not _page_mentionne(t, m):
                manques["sans mention dans docs/composants/<type>.md"
                        ].append(f"{t}/{m}")
            if not tst:
                manques["sans test"].append(f"{t}/{m}")
            fiches.append(_fiche(t, m, cls, reg, scs, tst, val, etat,
                                 ideal, fiches_f))
    L.append("")
    L.append("## Ce qui manque\n")
    if not manques:
        L.append("Rien : chaque modèle a un scénario, un test, une fiche "
                 "et une page.\n")
    for k, v in manques.items():
        L.append(f"- **{k}** : " + ", ".join(f"`{x}`" for x in v))
    L.append("")
    L.append("## Fiches par composant\n")
    L.extend(fiches)
    return "\n".join(L) + "\n"


def _fiche(t: str, m: str, cls: type[Composant], reg: Registre,
           scs: list[str], tst: list[str], val: list[dict[str, str]],
           etat: str, ideal: bool, fiches_f: list[str]) -> str:
    L = [f"### `{t}` / `{m}`\n"]
    L.append(f"**État : {etat}**" + (" ; réglage idéal, pas un "
                                     "équipement." if ideal else ".") + "\n")
    L.append(f"**Ce que fait le modèle.** {_description(t, m, cls)}\n")
    chemin, _ = _module_source(t)
    f_mod = _fichier_modele(t, m)
    fichiers = f"`{chemin.relative_to(RACINE).as_posix()}`"
    if f_mod is not None:
        fichiers += f", `{f_mod.relative_to(RACINE).as_posix()}`"
    L.append(f"**Fichier et fiches.** {fichiers} ; fiches "
             + (", ".join(f"`formules.md#F{x}`" for x in fiches_f)
                or "aucune") + ".\n")
    specs = cls.specs_du_modele(m)
    if specs:
        L.append("**Paramètres demandés** (unité SI après résolution ; "
                 "`bloc.nom` pour un paramètre d'un sous-bloc) :\n")
        L.append("| Paramètre | Obligatoire | Unité | Description |")
        L.append("|---|---|---|---|")
        for s in specs:
            nom = f"{s.bloc}.{s.nom}" if s.bloc else s.nom
            L.append(f"| `{nom}` | {'oui' if s.obligatoire else 'non'} | "
                     f"{s.unite} | {s.description} |")
        L.append("")
    machines = _machines(reg, t)
    L.append("**Machines du registre qui peuvent l'alimenter.** "
             + ("; ".join(machines) if machines else
                "aucune (le type n'a pas de paramètre d'équipement au "
                "registre)") + "\n")
    L.append("**Scénarios qui l'utilisent.** "
             + (", ".join(f"`{s}`" for s in scs) if scs else "aucun") + "\n")
    L.append("**Tests qui le couvrent.** "
             + (", ".join(f"`{x}`" for x in tst) if tst else "aucun") + "\n")
    if val:
        L.append("**Validation (tableau de bord).**\n")
        L.append("| Jeu | Nature | Grandeur | Référence | Simulé | Écart | "
                 "Verdict |")
        L.append("|---|---|---|---|---|---|---|")
        for v in val:
            L.append(f"| {v['jeu'][:60]} | {v['nature']} | {v['grandeur']} "
                     f"| {v['reference']} | {float(v['simule']):.4g} "
                     f"{v['unite']} | {float(v['ecart_pct']):+.1f} % | "
                     f"{v['verdict']} |")
        L.append("")
    else:
        L.append("**Validation.** Aucune ligne du tableau de bord ne "
                 "désigne ce modèle.\n")
    avis = _avertissements(t)
    L.append("**Domaine de validité et avertissements du module** "
             "(textes de `avertir()`, parties variables en « … ») :\n")
    L.extend(f"- {a}" for a in avis)
    L.append("")
    return "\n".join(L)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    texte = generer()
    SORTIE.write_text(texte, encoding="utf-8")
    print(f"écrit : {SORTIE} ({len(texte.splitlines())} lignes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
