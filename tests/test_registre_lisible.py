"""Tests du registre lisible et du suivi des modèles (phase 13) :
colonnes obligatoires et valeurs admises, composant connu, usages
calculés, documents générés à jour, chaque modèle présent et complet,
description déclarative des paramètres cohérente avec les scénarios."""

import importlib.util
import sys
from pathlib import Path

import pytest

from caes.assembleur import charger_installation
from caes.composants import FABRIQUES
from caes.registre import CATEGORIES, COMPOSANTS_HORS_FABRIQUES, Registre

RACINE = Path(__file__).resolve().parent.parent


def _charger_module(chemin: Path, nom: str):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nom] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def registre() -> Registre:
    return Registre.charger()


# --- colonnes du registre ---------------------------------------------------
def test_colonnes_de_classement_remplies(registre: Registre) -> None:
    admis = set(FABRIQUES) | set(COMPOSANTS_HORS_FABRIQUES)
    for p in registre.parametres.values():
        assert p.categorie in CATEGORIES, p.id
        assert p.installation, p.id
        assert p.composant in admis, (p.id, p.composant)
        if p.categorie == "equipement" and p.composant in FABRIQUES:
            assert p.equipement, f"{p.id} : équipement vide"
    cats = {p.categorie for p in registre.parametres.values()}
    assert cats == set(CATEGORIES)


def test_usages_calcules_et_orphelins(registre: Registre) -> None:
    # un paramètre lu par les scénarios de base
    assert "A.yaml" in registre["reservoir.volume_total"].utilise_par
    # un paramètre lu par le code seulement (préfixe construit)
    assert "caes/" in registre["materiau.gravier_tola.porosite"].utilise_par
    # un orphelin connu (fiche technique non lue par les modèles)
    assert registre["compresseur.marque_modele"].orphelin
    orphelins = registre.orphelins()
    assert 0 < len(orphelins) < len(registre) // 3
    assert all(p.orphelin for p in orphelins)
    assert registre.par_categorie("equipement")


def test_categories_attendues_sur_des_exemples(registre: Registre) -> None:
    attendu = {
        "turbine.etage1.rendement_mecanique": ("equipement", "dormoy",
                                               "turbine"),
        "essai_charge.energie_consommee": ("resultat_publie", "dormoy",
                                           "aucun"),
        "cas_Tamb.plage_min": ("cas_d_etude", "dormoy", "aucun"),
        "megapack.energie": ("comparaison", "megapack", "aucun"),
        "lit.wakao.a": ("propriete_physique", "generique",
                        "stockage_chaleur"),
        "secheur.point_de_rosee_sortie": ("hypothese", "dormoy", "secheur"),
        "shi.turbine.rendement_isentropique": ("equipement", "shi",
                                               "turbine"),
        "tola.rte.cas_C": ("resultat_publie", "tola", "aucun"),
    }
    for id_, (cat, inst, comp) in attendu.items():
        p = registre[id_]
        assert (p.categorie, p.installation, p.composant) == (
            cat, inst, comp), id_


def test_generateur_refuse_une_categorie_inconnue() -> None:
    cl = _charger_module(RACINE / "data" / "registre" / "classification.py",
                         "classification")
    cat, inst, comp, equip = cl.classer(
        "turbine.etage1.rendement_mecanique", "fabricant",
        "dormoy2024supp", "%")
    assert (cat, inst, comp) == ("equipement", "dormoy", "turbine")
    assert "DEPRAG" in equip
    assert cl.classer("megapack.masse", "fabricant", "tesla2020",
                      "kg")[0] == "comparaison"
    assert all(c in cl.CATEGORIES for c in CATEGORIES)


# --- documents générés à jour ----------------------------------------------
def test_registre_md_a_jour() -> None:
    mod = _charger_module(RACINE / "docs" / "generer_registre_md.py",
                          "generer_registre_md")
    attendu = mod.generer()
    actuel = (RACINE / "docs" / "registre.md").read_text(encoding="utf-8")
    assert attendu == actuel, ("docs/registre.md n'est plus à jour : "
                               "python docs/generer_registre_md.py")
    assert "## 6. Paramètres orphelins" in actuel
    assert "Turbine DEPRAG 3 étages" in actuel


def test_suivi_modeles_a_jour_et_complet() -> None:
    mod = _charger_module(RACINE / "docs" / "generer_suivi_modeles.py",
                          "generer_suivi_modeles")
    attendu = mod.generer()
    actuel = (RACINE / "docs" / "suivi-modeles.md").read_text(
        encoding="utf-8")
    assert attendu == actuel, ("docs/suivi-modeles.md n'est plus à jour : "
                               "python docs/generer_suivi_modeles.py")
    scenarios = mod._scenarios_par_modele()
    tests = mod._tests_par_modele(scenarios)
    for t, cls in FABRIQUES.items():
        for m in cls.MODELES:
            assert f"### `{t}` / `{m}`" in actuel, f"{t}/{m} absent du suivi"
            assert mod._description(t, m, cls), f"{t}/{m} sans description"
            assert mod._fiches(t, m), f"{t}/{m} sans fiche de formule"
            assert mod._page_mentionne(t, m), (
                f"{t}/{m} absent de docs/composants/<type>.md")
            assert scenarios.get((t, m)), f"{t}/{m} sans scénario"
            assert tests.get((t, m)), f"{t}/{m} sans test"
    assert "## Ce qui manque" in actuel
    assert "validé sur mesure" in actuel


# --- description déclarative des paramètres --------------------------------
def test_specs_couvrent_les_scenarios(registre: Registre) -> None:
    """Aucun scénario du dépôt ne déclare une clé que le modèle ne lit
    pas (sinon la SPECS du composant est incomplète ou le scénario a une
    faute de frappe)."""
    dossier = RACINE / "scenarios"
    fichiers = [f for f in sorted(dossier.rglob("*.yaml"))
                if not f.relative_to(dossier).as_posix().startswith(
                    ("v1/", "analyse/"))]
    assert len(fichiers) > 40
    avis = []
    for f in fichiers:
        inst = charger_installation(f, registre)
        avis += [f"{f.name} : {a.message}" for a in inst.verifier()
                 if "inconnu pour le modèle" in a.message]
    assert not avis, avis


def test_specs_signalent_une_cle_inconnue(registre: Registre) -> None:
    from caes.composants import Refroidisseur

    r = Refroidisseur("r", {"modele": "pincement", "pincement": 10.0,
                            "efficacite": 0.8, "perte_de_charge": 0.0})
    avis = r.avis_parametres()
    assert len(avis) == 1 and "efficacite" in avis[0]
    specs = {s.nom for s in Refroidisseur.specs_du_modele("pincement")}
    assert "pincement" in specs and "efficacite" not in specs
    for cls in FABRIQUES.values():
        assert cls.SPECS, cls.TYPE
        for m in cls.MODELES:
            if m not in cls.REGLAGES_IDEAUX:
                assert cls.specs_du_modele(m), f"{cls.TYPE}/{m}"
