"""Tests de la synthèse (phase 14) : elle se génère depuis les rapports
existants, chaque figure a sa fiche, ses fichiers et son CSV, chaque
constat cite des fichiers qui existent, les chiffres recopiés sont
contrôlés par chiffres_cles.yaml."""

import importlib.util
import re
import sys
from pathlib import Path

import pytest
import yaml

RACINE = Path(__file__).resolve().parent.parent
SYNTHESE = RACINE / "rapports" / "synthese"
RAPPORTS_REQUIS = [
    "rapports/validation/tableau_de_bord.csv",
    "rapports/phase5/tableau_1000_D.md", "rapports/phase7/variantes.md",
    "rapports/phase10/analyse.md", "rapports/phase10/evaluations.csv",
    "rapports/scenarios/dormoy_gravier.md",
    "rapports/scenarios/transport.md",
    "rapports/scenarios/centre_urgence.md",
    "rapports/scenarios/grande_echelle.md", "rapports/phase9/humidite.md",
]


def _module():
    chemin = RACINE / "rapports" / "synthese.py"
    spec = importlib.util.spec_from_file_location("synthese", chemin)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["synthese"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def synthese():
    manquants = [r for r in RAPPORTS_REQUIS if not (RACINE / r).exists()]
    if manquants:
        pytest.skip(f"rapports absents : {manquants} (generer_tout.py)")
    mod = _module()
    figs = mod.generer(simuler=False)
    return mod, figs


def test_synthese_se_genere(synthese) -> None:
    mod, figs = synthese
    assert 10 <= len(figs) <= 12
    for nom in ("README.md", "constats.md", "comparaisons.md", "figures.md",
                "ecarts-litterature.md", "limites.md",
                "annexes/A-registre.md", "annexes/B-validation.md",
                "annexes/C-formules.md", "annexes/D-reproductibilite.md",
                "comparaisons_architectures.csv",
                "comparaisons_modeles.csv", "comparaisons_litterature.csv",
                "comparaisons_technologies.csv"):
        assert (SYNTHESE / nom).exists(), nom


def test_chaque_figure_a_sa_fiche_ses_fichiers_et_son_csv(synthese) -> None:
    mod, figs = synthese
    texte = (SYNTHESE / "figures.md").read_text(encoding="utf-8")
    for f in figs:
        assert f"## " in texte and f"`{f.nom}`" in texte, f.nom
        for suffixe in (".csv", ".png", ".svg", "_affiche.png",
                        "_affiche.svg"):
            assert (SYNTHESE / "figures" / f"{f.nom}{suffixe}").exists(), (
                f.nom, suffixe)
        assert f.commande and f.donnees and f.limites and f.chiffre_cle
        for rubrique in ("Ce que la figure montre", "Comment la lire",
                         "Chiffre clé", "Données", "Commande", "Limites"):
            assert rubrique in texte
    assert "Figures écartées" in texte


def test_les_constats_citent_des_fichiers_existants(synthese) -> None:
    texte = (SYNTHESE / "constats.md").read_text(encoding="utf-8")
    assert texte.count("\n## ") == 9
    cites = set(re.findall(r"`((?:rapports|docs|data|scenarios)/[^`]+?)`",
                           texte))
    assert cites
    for c in cites:
        chemin = RACINE / c.split(" ")[0]
        assert chemin.exists(), c
    for rubrique in ("**Chiffres clés.**", "**Preuve.**", "**Confiance.**",
                     "**Ce qui pourrait le faire changer.**"):
        assert texte.count(rubrique) == 9, rubrique
    assert "non expliqué" in texte and "résultat négatif" in texte


def test_chiffres_cles_couvrent_les_constats(synthese) -> None:
    entrees = yaml.safe_load((RACINE / "docs" / "chiffres_cles.yaml")
                             .read_text(encoding="utf-8"))
    sur_constats = [e for e in entrees
                    if e["page"] == "rapports/synthese/constats.md"]
    assert len(sur_constats) >= 10
    spec = importlib.util.spec_from_file_location(
        "generer_tout_synth", RACINE / "generer_tout.py")
    gt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gt)
    verifs = [v for v in gt.verifier_chiffres()
              if v.page == "rapports/synthese/constats.md"]
    rates = [f"{v.description} : {v.erreur}" for v in verifs
             if not v.trouve]
    assert not rates, rates


def test_ecarts_et_limites_complets(synthese) -> None:
    ecarts = (SYNTHESE / "ecarts-litterature.md").read_text(
        encoding="utf-8")
    assert "non expliqué" in ecarts and "Incohérence" in ecarts
    import csv

    with open(RACINE / "rapports" / "validation" / "tableau_de_bord.csv",
              encoding="utf-8", newline="") as f:
        gros = [r for r in csv.DictReader(f)
                if abs(float(r["ecart_pct"])) >= 5]
    for r in gros:
        assert r["grandeur"] in ecarts, r["grandeur"]
    limites = (SYNTHESE / "limites.md").read_text(encoding="utf-8")
    for titre in ("## 1. Limites des données", "## 2. Limites des modèles",
                  "## 3. Hypothèses qui pèsent"):
        assert titre in limites
    assert "non balayé" in limites
