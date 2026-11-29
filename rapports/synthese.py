# -*- coding: utf-8 -*-
"""Synthèse des résultats (phase 14) : constats chiffrés, comparaisons,
figures finales, écarts avec la littérature, limites et annexes, à partir
des rapports déjà générés par ``generer_tout.py``.

    python rapports/synthese.py [--sans-simulation] [--procs N]

Sorties dans ``rapports/synthese/`` : ``README.md``, ``constats.md``,
``comparaisons.md`` (+ CSV), ``figures.md`` et ``figures/`` (PNG 300 dpi
et SVG en version annexe et affiche, CSV des données), ``ecarts-
litterature.md``, ``limites.md``, ``annexes/``. Cahier de laboratoire :
tableaux, listes, chiffres avec leur preuve ; aucune phrase rédigée à la
place de l'auteur.

Une seule simulation nouvelle : l'effet de la température ambiante sur
D (six températures, ≈ 3 min en parallèle) ; ``--sans-simulation``
réutilise ``figures/effet_temperature.csv`` s'il existe.
"""

from __future__ import annotations

import argparse
import csv
import importlib.metadata
import importlib.util
import math
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from caes.analyse.lot import simuler_lot  # noqa: E402
from caes.analyse.masse import masse_reservoir_paroi_mince  # noqa: E402
from caes.analyse.pareto import tri_non_domine  # noqa: E402
from caes.graphiques import (  # noqa: E402
    COULEURS,
    ENCRE,
    ENCRE_2,
    GRILLE,
    SURFACE,
    nouvelle_figure,
    style_axes,
)
from caes.registre import Registre  # noqa: E402

RAPPORTS = RACINE / "rapports"
SORTIE = RAPPORTS / "synthese"
FIGURES = SORTIE / "figures"
ANNEXES = SORTIE / "annexes"
TB_CSV = RAPPORTS / "validation" / "tableau_de_bord.csv"
TB_MD = RAPPORTS / "validation" / "tableau_de_bord.md"
TEMPERATURES_C = (-20, -10, 0, 10, 20, 30)
CLE_TONNE = "Électricité livrée par tonne d'air (kWh/t)"


# --- lecture des rapports --------------------------------------------------
def lire_tableaux(chemin: Path) -> list[list[list[str]]]:
    """Tous les tableaux Markdown d'un fichier : liste de tableaux, chacun
    une liste de lignes (cellules), sans la ligne de séparation."""
    tableaux: list[list[list[str]]] = []
    courant: list[list[str]] = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("|"):
            cellules = [c.strip() for c in ligne.strip().strip("|")
                        .split("|")]
            if all(set(c) <= set("-: ") for c in cellules):
                continue
            courant.append(cellules)
        elif courant:
            tableaux.append(courant)
            courant = []
    if courant:
        tableaux.append(courant)
    return tableaux


def nombre(texte: str) -> float:
    """Premier nombre d'une cellule (« 17.1 % », « 3 947 », « -74 »)."""
    t = texte.replace(" ", "").replace("−", "-").replace("**", "")
    t = re.sub(r"(?<=\d) (?=\d{3}\b)", "", t)
    m = re.search(r"-?\d+(?:[.,]\d+)?", t)
    if m is None:
        return float("nan")
    return float(m.group(0).replace(",", "."))


def lire_tableau_de_bord() -> list[dict[str, str]]:
    with open(TB_CSV, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _fr(x: float, nd: int = 1) -> str:
    """Nombre en écriture française (virgule), sans séparateur de
    milliers, signe « - » (celui du vérificateur de chiffres)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return f"{x:.{nd}f}".replace(".", ",")


# --- figures ---------------------------------------------------------------
@dataclass
class Figure:
    nom: str
    titre: str
    titre_affiche: str
    montre: str
    lecture: str
    chiffre_cle: str
    donnees: str
    commande: str
    limites: str
    source: str
    fichiers: list[str] = field(default_factory=list)


def _sauver(fig: plt.Figure, nom: str, affiche: bool) -> list[str]:
    suffixe = "_affiche" if affiche else ""
    out = []
    for ext in ("png", "svg"):
        chemin = FIGURES / f"{nom}{suffixe}.{ext}"
        fig.savefig(chemin, dpi=300 if ext == "png" else None,
                    facecolor=SURFACE)
        out.append(chemin.name)
    plt.close(fig)
    return out


def produire_figure(
    fig_spec: Figure, tracer: Callable[[plt.Axes, bool], None],
    donnees: pd.DataFrame,
) -> Figure:
    """Deux versions (annexe et affiche) et le CSV des données."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    donnees.to_csv(FIGURES / f"{fig_spec.nom}.csv", index=False,
                   encoding="utf-8")
    fig_spec.fichiers = [f"{fig_spec.nom}.csv"]
    for affiche in (False, True):
        if affiche:
            rc = {"font.size": 15, "axes.titlesize": 18,
                  "axes.labelsize": 15, "xtick.labelsize": 13,
                  "ytick.labelsize": 13, "legend.fontsize": 13}
        else:
            rc = {}
        with plt.rc_context(rc):
            fig, ax = nouvelle_figure(10.0 if affiche else 8.0,
                                      6.0 if affiche else 4.6)
            tracer(ax, affiche)
            style_axes(ax, fig_spec.titre_affiche if affiche
                       else fig_spec.titre, ax.get_xlabel(),
                       ax.get_ylabel())
            if affiche:
                ax.set_title(fig_spec.titre_affiche, loc="left",
                             color=ENCRE, fontsize=18)
                ax.tick_params(labelsize=13)
                ax.xaxis.label.set_fontsize(15)
                ax.yaxis.label.set_fontsize(15)
            fig.text(0.01, 0.005, f"Source : {fig_spec.source}",
                     fontsize=9 if affiche else 7, color=ENCRE_2)
            fig.tight_layout(rect=(0, 0.03, 1, 1))
            fig_spec.fichiers += _sauver(fig, fig_spec.nom, affiche)
    return fig_spec


def _barres_etiquetees(ax: plt.Axes, x: np.ndarray, y: list[float],
                       largeur: float, couleur: str, fmt: str = "{:.1f}",
                       decalage: float = 0.0, label: str | None = None,
                       taille: int = 8) -> None:
    ax.bar(x + decalage, y, width=largeur, color=couleur, label=label)
    for xi, yi in zip(x + decalage, y):
        ax.text(xi, yi, fmt.format(yi), ha="center",
                va="bottom" if yi >= 0 else "top", fontsize=taille,
                color=ENCRE_2)


# --- figure 1 : validation contre les mesures de Dormoy --------------------
def figure_validation(tb: list[dict[str, str]]) -> Figure:
    lignes = [r for r in tb if r["nature"] == "mesure"]
    noms = ["énergie\nde charge\n(kWh)", "durée\nde charge\n(h)",
            "puissance\nmoyenne\n(kW)", "durée de\ndécharge\n(min)",
            "idem,\ndétendeur\nde Cheayb"]
    ref = [float(r["reference"]) for r in lignes]
    sim = [float(r["simule"]) for r in lignes]
    ecarts = [float(r["ecart_pct"]) for r in lignes]
    don = pd.DataFrame({"grandeur": [r["grandeur"] for r in lignes],
                        "mesure": ref, "simule": sim, "unite":
                        [r["unite"] for r in lignes], "ecart_pct": ecarts})

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        x = np.arange(len(lignes))
        # échelle relative : simulé / mesuré, en %
        rel = [s / r * 100 for s, r in zip(sim, ref)]
        ax.bar(x, [100] * len(x), width=0.38, color=GRILLE,
               label="mesure (= 100 %)")
        ax.bar(x + 0.4, rel, width=0.38, color=COULEURS[0],
               label="simulateur")
        for xi, (s, r, e) in enumerate(zip(sim, ref, ecarts)):
            ax.text(xi, 101, f"{r:g}", ha="center", va="bottom",
                    fontsize=11 if affiche else 8, color=ENCRE_2)
            ax.text(xi + 0.4, s / r * 100 + 1, f"{s:.1f} ({e:+.1f} %)",
                    ha="center", va="bottom",
                    fontsize=11 if affiche else 8, color=ENCRE)
        ax.set_xticks(x + 0.2)
        ax.set_xticklabels(noms, fontsize=11 if affiche else 8)
        ax.set_ylim(0, 135)
        ax.set_ylabel("simulé / mesuré (%)")
        ax.legend(frameon=False, loc="upper left", ncol=2)

    f = Figure(
        "validation_mesures",
        "Les cinq mesures de Dormoy et ce que donne le simulateur",
        "Mesures de Dormoy : écart de −2,5 à +0,2 %",
        "Les cinq grandeurs mesurées sur le banc de Dormoy (charge "
        "1 → 190 bar, décharge 190 → 50 bar) et la valeur simulée.",
        "Chaque paire de barres : la mesure (100 %) et le simulateur en "
        "pourcentage de la mesure ; les nombres sont les valeurs réelles "
        "et l'écart.",
        f"écart maximal {max(abs(e) for e in ecarts):.1f} % (énergie de "
        f"charge : {ecarts[0]:+.1f} %)",
        "rapports/validation/tableau_de_bord.csv (lignes « mesure »)",
        "python validation/tableau_de_bord.py puis python "
        "rapports/synthese.py",
        "Cinq mesures seulement, un seul banc, sans turbine ; la "
        "température de l'air aspiré (52 °C) est une hypothèse déduite "
        "du débit mesuré (phase 1).",
        "Dormoy et al. 2024 (§ 3.1) ; tableau de bord de validation",
    )
    return produire_figure(f, tracer, don)


# --- figure 2 : écarts du tableau de bord ----------------------------------
def figure_ecarts(tb: list[dict[str, str]]) -> Figure:
    don = pd.DataFrame({
        "jeu": [r["jeu"].split(",")[0] for r in tb],
        "grandeur": [r["grandeur"] for r in tb],
        "nature": [r["nature"] for r in tb],
        "ecart_pct": [float(r["ecart_pct"]) for r in tb],
        "verdict": [r["verdict"] for r in tb]})
    couleur = {"reproduit": COULEURS[2], "écart expliqué": COULEURS[3],
               "non expliqué": COULEURS[1]}

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        y = np.arange(len(don))[::-1]
        ax.barh(y, don["ecart_pct"], color=[couleur[v] for v in
                                            don["verdict"]], height=0.75)
        ax.axvline(0, color=ENCRE_2, linewidth=1)
        for s in (-5, 5):
            ax.axvline(s, color=ENCRE_2, linewidth=0.8,
                       linestyle=(0, (4, 3)))
        ax.set_yticks([])
        bornes = {}
        for i, j in enumerate(don["jeu"]):
            bornes.setdefault(j, [i, i])[1] = i
        for j, (a, b) in bornes.items():
            ax.text(don["ecart_pct"].min() - 1, y[(a + b) // 2], j,
                    ha="right", va="center", fontsize=11 if affiche else 8,
                    color=ENCRE_2)
        from matplotlib.patches import Patch

        poignees = [Patch(color=c, label=f"{v} "
                          f"({int((don['verdict'] == v).sum())})")
                    for v, c in couleur.items()]
        ax.set_xlabel("écart simulé − publié (%)")
        ax.set_xlim(don["ecart_pct"].min() - 30, don["ecart_pct"].max() + 5)
        ax.legend(handles=poignees, frameon=False, loc="lower right")
        ax.set_ylabel("51 grandeurs, par jeu de données")

    n_rep = int((don["verdict"] == "reproduit").sum())
    n_exp = int((don["verdict"] == "écart expliqué").sum())
    n_non = int((don["verdict"] == "non expliqué").sum())
    f = Figure(
        "ecarts_tableau_de_bord",
        "Les 51 grandeurs du tableau de bord : écart et verdict",
        f"{n_rep} reproduites, {n_exp} expliquées, {n_non} non expliquée",
        "L'écart entre la valeur publiée et la valeur simulée pour chaque "
        "grandeur comparée (Dormoy, Tola, Shi).",
        "Barre vers la droite : le simulateur donne plus que la "
        "publication ; pointillés à ± 5 % ; la couleur est le verdict.",
        f"{n_rep} reproduites (< 5 %), {n_exp} écarts expliqués, "
        f"{n_non} non expliqué (cas de base de Dormoy, −15 %)",
        "rapports/validation/tableau_de_bord.csv",
        "python validation/tableau_de_bord.py puis python "
        "rapports/synthese.py",
        "Cinq lignes seulement sont des mesures ; les autres sont des "
        "croisements avec des simulations publiées ou des fiches de "
        "fabricant.",
        "tableau de bord de validation (phase 8)",
    )
    return produire_figure(f, tracer, don)


# --- figure 3 : cascade 1000 unités de D -----------------------------------
def figure_cascade_D() -> Figure:
    tab = lire_tableaux(RAPPORTS / "phase5" / "tableau_1000_D.md")[0]
    lignes = tab[1:]
    postes = [
        ("moteur et mécanique", ["moteur et mécanique"]),
        ("chaleur rejetée par les refroidisseurs",
         [f"refroidisseur {i} (chaleur rejetée)" for i in range(1, 5)]),
        ("air non refoulé (rendement volumétrique)",
         ["air rejeté (rendement volumétrique)"]),
        ("air purgé par le sécheur", ["air rejeté (sécheur)"]),
        ("compression, réservoir, parois, cuves en charge", []),
        ("détendeur (laminage 190 → 40 bar)", ["détendeur (laminage)"]),
        ("turbines et génératrices",
         [f"turbine étage {i} (irréversibilité)" for i in (1, 2, 3)]
         + [f"génératrice étage {i}" for i in (1, 2, 3)]
         + ["chute de pression avant l'étage 2",
            "chute de pression avant l'étage 3"]),
        ("cuves (restitution gravier → air)",
         [f"cuve {i} (restitution gravier → air)" for i in (1, 2, 3)]),
        ("coussin d'air restant (pas une perte)",
         ["Exergie restant dans les réservoirs (coussin)"]),
    ]
    valeurs: dict[str, float] = {}
    for lg in lignes:
        etape = lg[1].replace("**", "")
        try:
            valeurs[etape] = float(lg[2]) if lg[2] else 0.0
        except ValueError:
            valeurs[etape] = 0.0
    rendu = nombre(next(lg[3] for lg in lignes
                        if "Électricité rendue" in lg[1]))
    total_pertes = sum(v for k, v in valeurs.items()
                       if not k.startswith("Exergie") or "coussin" in k)
    # ce qui n'est pas listé explicitement
    pertes = []
    listes = {n for _, noms in postes for n in noms}
    for nom, noms in postes:
        if noms:
            pertes.append((nom, sum(valeurs.get(n, 0.0) for n in noms)))
        else:
            autres = sum(v for k, v in valeurs.items()
                         if k not in listes and not k.startswith("Exergie")
                         and "Électricité" not in k and "coussin" not in k)
            pertes.append((nom, autres))
    # ajustement : le coussin initial (apport) rend la somme ≠ 1000 ;
    # on montre les postes tels quels et l'électricité rendue
    don = pd.DataFrame({"poste": [p for p, _ in pertes] + ["électricité "
                                                            "rendue"],
                        "unites": [v for _, v in pertes] + [rendu]})

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        y = np.arange(len(don))[::-1]
        coul = [COULEURS[1]] * (len(don) - 2) + [GRILLE, COULEURS[2]]
        ax.barh(y, don["unites"], color=coul, height=0.7)
        for yi, v in zip(y, don["unites"]):
            ax.text(v + 3, yi, f"{v:.0f}", va="center",
                    fontsize=12 if affiche else 9, color=ENCRE)
        ax.set_yticks(y)
        ax.set_yticklabels(don["poste"], fontsize=11 if affiche else 8)
        ax.set_xlabel("unités d'exergie sur 1000 à la charge")
        ax.set_xlim(0, don["unites"].max() * 1.15)

    f = Figure(
        "cascade_1000_D",
        "Où va l'énergie utile dans D (1000 unités à la charge)",
        f"1000 unités entrent, {rendu:.0f} reviennent",
        "Répartition de l'exergie (énergie utile) perdue à chaque étape "
        "d'un cycle de l'architecture D, de 1000 unités d'électricité "
        f"tirées du réseau à {rendu:.0f} rendues.",
        "Les barres orange sont des pertes par poste (regroupées depuis "
        "les 37 étapes du tableau), la grise un stock qui reste pour le "
        "cycle suivant, la verte l'électricité rendue.",
        f"moteur et mécanique {pertes[0][1]:.0f}, refroidisseurs "
        f"{pertes[1][1]:.0f}, détendeur {pertes[5][1]:.0f}, turbines "
        f"{pertes[6][1]:.0f}, rendu {rendu:.0f}",
        "rapports/phase5/tableau_1000_D.md (37 étapes, F21 à F24)",
        "python rapports/phase5_architectures.py puis python "
        "rapports/synthese.py",
        "Exergie, pas énergie : la chaleur des refroidisseurs vaut 689 "
        "unités d'énergie mais 156 d'exergie ; le coussin initial de "
        "l'air (133) s'ajoute aux 1000 unités, d'où une somme des postes "
        "différente de 1000.",
        "tableau « 1000 unités » de l'architecture D (phase 5)",
    )
    return produire_figure(f, tracer, don)


# --- figure 4 : rendements A à E -------------------------------------------
def figure_rendements() -> tuple[Figure, pd.DataFrame]:
    tab = lire_tableaux(RAPPORTS / "scenarios" / "dormoy_gravier.md")[0]
    lignes = [lg for lg in tab[1:] if lg[0].startswith("**")]
    don = pd.DataFrame({
        "cas": [lg[0].replace("**", "") for lg in lignes],
        "architecture": [lg[1] for lg in lignes],
        "electricite_consommee_kwh": [nombre(lg[3]) for lg in lignes],
        "electricite_livree_kwh": [nombre(lg[4]) for lg in lignes],
        "chaleur_cuves_kwh": [nombre(lg[5]) for lg in lignes],
        "chaleur_externe_kwh": [nombre(lg[6]) for lg in lignes],
        "rte_sans_chaleur_pct": [nombre(lg[7]) for lg in lignes],
        "rte_avec_chaleur_pct": [nombre(lg[8]) for lg in lignes],
        "T_rejet_min_degC": [nombre(lg[10]) for lg in lignes],
    })

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        x = np.arange(len(don))
        _barres_etiquetees(ax, x, list(don["rte_sans_chaleur_pct"]), 0.38,
                           COULEURS[0], "{:.1f}", -0.2,
                           "sans chaleur externe (électricité seule)",
                           11 if affiche else 8)
        _barres_etiquetees(ax, x, list(don["rte_avec_chaleur_pct"]), 0.38,
                           COULEURS[1], "{:.1f}", 0.2,
                           "avec la chaleur externe au dénominateur",
                           11 if affiche else 8)
        ax.set_xticks(x)
        ax.set_xticklabels(don["cas"], fontsize=11 if affiche else 9)
        ax.set_ylabel("rendement aller-retour (%)")
        ax.set_ylim(0, don["rte_sans_chaleur_pct"].max() * 1.25)
        ax.legend(frameon=False, loc="upper left")

    d = don.set_index("cas")
    f = Figure(
        "rendements_A_E",
        "Rendement aller-retour des architectures A à E, deux définitions",
        "Garder la chaleur de compression dans du gravier : 4,3 % → 17 %",
        "Le rendement aller-retour des cinq architectures du banc de "
        "Dormoy au régime stable, avec et sans la chaleur externe au "
        "dénominateur, plus D par −20 °C.",
        "Deux barres par cas : si elles sont égales, aucune chaleur n'est "
        "achetée ; B en achète (chaudière), D et E la récupèrent dans le "
        "gravier.",
        f"A {_fr(d.loc['A', 'rte_sans_chaleur_pct'])} % ; B "
        f"{_fr(d.loc['B', 'rte_sans_chaleur_pct'])} % sans, "
        f"{_fr(d.loc['B', 'rte_avec_chaleur_pct'])} % avec ; D "
        f"{_fr(d.loc['D', 'rte_sans_chaleur_pct'])} % ; D hiver "
        f"{_fr(d.loc['D hiver', 'rte_sans_chaleur_pct'])} %",
        "rapports/scenarios/dormoy_gravier.md (tableau des résultats)",
        "python rapports/scenarios_dormoy_gravier.py puis python "
        "rapports/synthese.py",
        "C est une hypothèse comptable (réserve d'huile parfaite) ; la "
        "turbine de A emprunte l'étage 3 de la DEPRAG ; D hiver gagne en "
        "rendement mais rejette l'air à "
        f"{d.loc['D hiver', 'T_rejet_min_degC']:.0f} °C (cuves sous la "
        "cible).",
        "scénario d'exemple « Dormoy avec gravier » (phase 11)",
    )
    return produire_figure(f, tracer, don), don


# --- figure 5 : chaleur restante pendant le transport ----------------------
def figure_transport() -> tuple[Figure, pd.DataFrame]:
    tabs = lire_tableaux(RAPPORTS / "scenarios" / "transport.md")
    t1 = tabs[0][1:]
    don = pd.DataFrame({
        "isolant_cm": [nombre(lg[0]) for lg in t1],
        "duree_j": [nombre(lg[1]) for lg in t1],
        "chaleur_apres_charge_kwh": [nombre(lg[2]) for lg in t1],
        "chaleur_restante_kwh": [nombre(lg[4]) for lg in t1],
        "part_restante_pct": [nombre(lg[5]) for lg in t1],
        "electricite_livree_kwh": [nombre(lg[6]) for lg in t1],
        "rte_pct": [nombre(lg[7]) for lg in t1],
    })

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        for k, e in enumerate(sorted(don["isolant_cm"].unique())):
            d = don[don["isolant_cm"] == e]
            ax.plot(d["duree_j"], d["part_restante_pct"], marker="o",
                    linewidth=2.5 if affiche else 2, color=COULEURS[k % 4])
            ax.annotate(f"{e:.0f} cm de laine", (d["duree_j"].iloc[-1],
                                                 d["part_restante_pct"]
                                                 .iloc[-1]),
                        xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=12 if affiche else 9,
                        color=ENCRE_2)
        ax.set_xlabel("durée du transport (jours)")
        ax.set_ylabel("chaleur restante dans les cuves (%)")
        ax.set_xlim(0, 70)
        ax.set_ylim(0, 100)

    d20 = don[don["isolant_cm"] == 20].set_index("duree_j")
    f = Figure(
        "chaleur_restante_transport",
        "Chaleur restante dans les cuves selon la durée et l'isolant",
        "La chaleur part en trois semaines ; l'air comprimé reste",
        "Part de la chaleur des cuves (au-dessus de l'ambiant) encore "
        "présente après 7 à 56 jours de transport à 20 °C, pour trois "
        "épaisseurs de laine minérale.",
        "Une courbe par épaisseur ; décroissance exponentielle, constante "
        "de temps τ = C/(U·A) calculée à la main dans le rapport.",
        f"20 cm : {_fr(d20.loc[14, 'part_restante_pct'], 0)} % à 14 jours, "
        f"{_fr(d20.loc[28, 'part_restante_pct'], 0)} % à 28, "
        f"{_fr(d20.loc[56, 'part_restante_pct'], 0)} % à 56 ; électricité "
        f"{_fr(d20.loc[56, 'electricite_livree_kwh'])} kWh à 56 jours "
        f"contre {_fr(d20.loc[7, 'electricite_livree_kwh'])} à 7",
        "rapports/scenarios/transport.md (tableau 1)",
        "python rapports/scenarios_transport.py puis python "
        "rapports/synthese.py",
        "Conductivité de la laine à 20 °C ; isolant plan ; pertes pendant "
        "la charge non retranchées ; fuites d'air nulles ici (balayées à "
        "part : 0,5 %/j coûtent 19 % de l'électricité à 28 jours).",
        "scénario d'exemple « transport » (phase 11)",
    )
    return produire_figure(f, tracer, don), don


# --- figure 6 : effet de la température ambiante (simulation nouvelle) -----
def donnees_temperature(simuler: bool, procs: int) -> pd.DataFrame:
    chemin = FIGURES / "effet_temperature.csv"
    if not simuler and chemin.exists():
        return pd.read_csv(chemin)
    lot = [[f"ambiance.T_amb={T}degC", "simulation.nombre_max=2"]
           for T in TEMPERATURES_C]
    res = simuler_lot(RACINE / "scenarios" / "D_hiver.yaml", lot, procs)
    lignes = []
    for T, r in zip(TEMPERATURES_C, res):
        if not r.valide:
            raise SystemExit(f"D à {T} °C : {r.erreur}")
        lignes.append({
            "T_amb_degC": T,
            "electricite_consommee_kwh":
                r.rendements["energie_consommee_kwh"],
            "electricite_livree_kwh": r.rendements["energie_produite_kwh"],
            "rte_pct": r.rendements["rte_sans_chaleur"] * 100,
            "T_rejet_min_degC": r.decharge["T_rejet_min_degC"],
            "givre_total_kg": r.decharge.get("givre_total_kg", 0.0),
        })
    return pd.DataFrame(lignes)


def figure_temperature(don: pd.DataFrame) -> Figure:
    def tracer(ax: plt.Axes, affiche: bool) -> None:
        ax.plot(don["T_amb_degC"], don["rte_pct"], marker="o",
                linewidth=2.5, color=COULEURS[0])
        for T, r, tr in zip(don["T_amb_degC"], don["rte_pct"],
                            don["T_rejet_min_degC"]):
            ax.annotate(f"{r:.1f} %\nrejet {tr:.0f} °C", (T, r),
                        xytext=(0, 10), textcoords="offset points",
                        ha="center", fontsize=11 if affiche else 8,
                        color=ENCRE_2)
        ax.set_xlabel("température extérieure (°C), air aspiré à cette "
                      "température")
        ax.set_ylabel("rendement aller-retour de D (%)")
        ax.set_ylim(don["rte_pct"].min() - 1.5, don["rte_pct"].max() + 2.5)

    d = don.set_index("T_amb_degC")
    f = Figure(
        "effet_temperature",
        "Effet de la température extérieure sur D (air aspiré dehors)",
        "L'hiver améliore le rendement, mais refroidit l'air rejeté",
        "Rendement aller-retour de D (deux cycles) pour six températures "
        "extérieures, l'air aspiré à la température extérieure ; "
        "température minimale de l'air rejeté par la turbine en "
        "étiquette.",
        "Le rendement monte quand il fait froid (air plus dense, "
        "compression moins chère) ; l'air rejeté descend sous 0 °C "
        "parce que les cuves n'atteignent plus les cibles de réchauffage.",
        f"{_fr(d.loc[-20, 'rte_pct'])} % à −20 °C contre "
        f"{_fr(d.loc[20, 'rte_pct'])} % à 20 °C ; air rejeté "
        f"{d.loc[-20, 'T_rejet_min_degC']:.0f} °C à −20 °C",
        "rapports/synthese/figures/effet_temperature.csv (simulé par "
        "synthese.py depuis scenarios/D_hiver.yaml, --modifier "
        "ambiance.T_amb)",
        "python rapports/synthese.py (sans --sans-simulation)",
        "Deux cycles seulement (pas le régime stable, 4 cycles) ; air "
        "aspiré à la température extérieure (pas de conteneur) ; "
        "humidité relative 50 % partout.",
        "scénario D_hiver, six températures (synthèse, phase 14)",
    )
    return produire_figure(f, tracer, don)


# --- figures 7 et 8 : tornade et Sobol -------------------------------------
def _tableau_analyse(titre_section: str, sous_titre: str
                     ) -> list[list[str]]:
    texte = (RAPPORTS / "phase10" / "analyse.md").read_text(encoding="utf-8")
    debut = texte.index(titre_section)
    bloc = texte[debut:]
    bloc = bloc[bloc.index(sous_titre):]
    fin = bloc.find("\n### ", 5)
    bloc = bloc[:fin] if fin > 0 else bloc
    tmp = SORTIE / "_tmp.md"
    tmp.write_text(bloc, encoding="utf-8")
    tab = lire_tableaux(tmp)[0]
    tmp.unlink()
    return tab


def figure_tornade() -> tuple[Figure, pd.DataFrame]:
    tab = _tableau_analyse("## 3. Sensibilité",
                           "### Rendement aller-retour")
    lignes = tab[1:]
    don = pd.DataFrame({
        "parametre": [lg[1] for lg in lignes],
        "rte_borne_basse_pct": [nombre(lg[2]) * 100 for lg in lignes],
        "rte_borne_haute_pct": [nombre(lg[3]) * 100 for lg in lignes],
        "balancement_pct": [nombre(lg[4]) * 100 for lg in lignes],
        "balancement_relatif_pct": [nombre(lg[5]) for lg in lignes],
    })
    nominal = next(nombre(lg[1]) for t in lire_tableaux(
        RAPPORTS / "phase10" / "analyse.md") for lg in t
        if lg[0].startswith("Rendement aller-retour (sans")) * 100

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        d = don.iloc[::-1]
        y = np.arange(len(d))
        ax.barh(y, d["rte_borne_haute_pct"] - nominal, left=nominal,
                color=COULEURS[0], height=0.6, label="borne haute")
        ax.barh(y, d["rte_borne_basse_pct"] - nominal, left=nominal,
                color=COULEURS[1], height=0.6, label="borne basse")
        ax.axvline(nominal, color=ENCRE_2, linewidth=1)
        ax.set_yticks(y)
        ax.set_yticklabels(d["parametre"], fontsize=11 if affiche else 8)
        ax.set_xlabel("rendement aller-retour de D (%)")
        ax.legend(frameon=False, loc="lower right")

    f = Figure(
        "tornade",
        "Un paramètre à la fois : ce qui fait bouger le rendement de D",
        "Trois réglages comptent : compresseur, hiver, pression",
        "Rendement de D isolée quand chaque paramètre est mis à sa borne "
        "basse puis haute, les autres restant au nominal (17,2 %).",
        "Plus la barre est longue, plus le paramètre pèse ; la couleur "
        "dit quelle borne donne le rendement le plus haut.",
        "rendement mécanique du compresseur ± 1,2 point, température "
        "ambiante 1,9 point d'étendue, pression maximale 1,6 point",
        "rapports/phase10/analyse.md (section 3, rendement)",
        "python -m caes analyser scenarios/analyse/D.yaml --sortie "
        "rapports/phase10 puis python rapports/synthese.py",
        "Ignore les interactions (voir Sobol) ; les plages « choix de "
        "l'analyse » (pression, cuves, isolant, climat) ne viennent pas "
        "d'une publication.",
        "analyse de sensibilité de la phase 10 (D isolée, dix paramètres)",
    )
    return produire_figure(f, tracer, don), don


def figure_sobol() -> tuple[Figure, pd.DataFrame]:
    tab = _tableau_analyse("## 4. Sensibilité globale",
                           "### Rendement aller-retour")
    lignes = tab[1:]
    ics = [re.findall(r"-?\d+\.\d+", lg[4]) for lg in lignes]
    don = pd.DataFrame({
        "parametre": [lg[1] for lg in lignes],
        "S1": [nombre(lg[2]) for lg in lignes],
        "ST": [nombre(lg[3]) for lg in lignes],
        "ST_ic_bas": [float(ic[0]) if len(ic) == 2 else float("nan")
                      for ic in ics],
        "ST_ic_haut": [float(ic[1]) if len(ic) == 2 else float("nan")
                       for ic in ics],
    })

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        d = don.iloc[::-1]
        y = np.arange(len(d))
        ax.barh(y + 0.18, d["ST"], height=0.34, color=COULEURS[0],
                label="indice total S_T (avec interactions)")
        ax.barh(y - 0.18, d["S1"].clip(lower=0), height=0.34,
                color=COULEURS[2], label="premier ordre S_1 (seul)")
        err = np.vstack([(d["ST"] - d["ST_ic_bas"]).fillna(0),
                         (d["ST_ic_haut"] - d["ST"]).fillna(0)])
        ax.errorbar(d["ST"], y + 0.18, xerr=np.abs(err), fmt="none",
                    ecolor=ENCRE_2, capsize=2, linewidth=1)
        ax.set_yticks(y)
        ax.set_yticklabels(d["parametre"], fontsize=11 if affiche else 8)
        ax.set_xlabel("part de la variance du rendement (0 à 1)")
        ax.set_xlim(0, 0.75)
        ax.legend(frameon=False, loc="lower right")

    f = Figure(
        "sobol",
        "Indices de Sobol du rendement de D (dix paramètres ensemble)",
        "Le volume des cuves compte, mais seulement en combinaison",
        "Part de la variance du rendement due à chaque paramètre seul "
        "(S_1) et avec ses interactions (S_T), 384 simulations, intervalle "
        "de confiance à 95 % par bootstrap.",
        "Un S_T grand avec un S_1 petit : le paramètre n'agit qu'en "
        "combinaison avec d'autres (le volume des cuves avec la "
        "pression et l'attente).",
        f"S_T : rendement mécanique {_fr(don.iloc[0]['ST'], 2)}, volume "
        f"des cuves {_fr(don.iloc[1]['ST'], 2)}, pression maximale "
        f"{_fr(don.iloc[2]['ST'], 2)}",
        "rapports/phase10/analyse.md (section 4, rendement)",
        "python -m caes analyser scenarios/analyse/D.yaml --sortie "
        "rapports/phase10 puis python rapports/synthese.py",
        "n = 32 échantillons de base : indices bruités (intervalles "
        "larges, un indice ressort au-dessus de 1 sur l'électricité "
        "livrée) ; l'humidité a un indice nul par construction (bilan sur "
        "l'air sec).",
        "analyse de sensibilité de la phase 10",
    )
    return produire_figure(f, tracer, don), don


# --- figure 9 : front de Pareto --------------------------------------------
def figure_pareto() -> tuple[Figure, pd.DataFrame]:
    ev = pd.read_csv(RAPPORTS / "phase10" / "evaluations.csv")
    pts = ev[(ev["etape"] == "pareto")
             & ev["energie_produite_kwh"].notna()].copy()
    F = np.column_stack([-pts["energie_produite_kwh"].to_numpy(),
                         pts["masse_totale_kg"].to_numpy()])
    front = tri_non_domine(F)[0]
    pts["front"] = False
    pts.iloc[front, pts.columns.get_loc("front")] = True
    nominal = ev[ev["etape"] == "nominal"].iloc[0]
    don = pts[["p_max", "volume_cuves", "epaisseur_isolant",
               "energie_produite_kwh", "masse_totale_kg", "front"]].copy()
    don["p_max_bar"] = don["p_max"] / 1e5
    don = don.drop(columns="p_max")
    fr = don[don["front"]].sort_values("energie_produite_kwh")

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        ax.scatter(don["energie_produite_kwh"], don["masse_totale_kg"],
                   s=14, color=ENCRE_2, alpha=0.35, label="208 évaluations")
        ax.plot(fr["energie_produite_kwh"], fr["masse_totale_kg"],
                color=COULEURS[1], linewidth=2, marker="o", ms=5,
                label="front de Pareto")
        ax.scatter([nominal["energie_produite_kwh"]],
                   [nominal["masse_totale_kg"]], marker="s", s=80,
                   color=COULEURS[2], zorder=5, label="D de départ")
        ax.set_xlabel("électricité livrée par cycle (kWh) ↑")
        ax.set_ylabel("masse des bouteilles et du gravier (kg) ↓")
        ax.legend(frameon=False, loc="upper left")

    f = Figure(
        "pareto",
        "Électricité livrée contre masse : le front de Pareto de D",
        "Plus d'électricité par kilogramme : plus de pression, moins "
        "de gravier",
        "Chaque point est une configuration de D (pression maximale, "
        "volume des cuves, isolant) évaluée par NSGA-II ; les points "
        "orange sont les compromis que rien ne domine.",
        "Un point sous le front est dominé : une autre configuration "
        "livre autant avec moins de masse. Le D de départ (vert) est "
        "dominé.",
        f"front de {fr['energie_produite_kwh'].min():.1f} kWh / "
        f"{fr['masse_totale_kg'].min():.0f} kg à "
        f"{fr['energie_produite_kwh'].max():.1f} kWh / "
        f"{fr['masse_totale_kg'].max():.0f} kg ; D de départ "
        f"{nominal['energie_produite_kwh']:.1f} kWh / "
        f"{nominal['masse_totale_kg']:.0f} kg",
        "rapports/phase10/evaluations.csv (étape pareto) ; front "
        "recalculé par tri non dominé",
        "python -m caes analyser scenarios/analyse/D.yaml --sortie "
        "rapports/phase10 puis python rapports/synthese.py",
        "Masse = bouteilles (paroi mince calibrée) + gravier ; la "
        "pression bute sur sa borne (250 bar) ; à cuves réduites l'air "
        "rejeté descend à −38 °C (givre) : un troisième objectif "
        "manque.",
        "front de Pareto de la phase 10 (16 × 12, graine 1)",
    )
    return produire_figure(f, tracer, don), don


# --- figure 10 : incertitude du modèle contre celle des paramètres ---------
def figure_incertitudes() -> tuple[Figure, pd.DataFrame]:
    tabs = lire_tableaux(RAPPORTS / "phase7" / "variantes.md")
    charge = tabs[0][1:]
    decharge = tabs[1][1:]
    ref_c = nombre(charge[0][2])
    ref_d = nombre(decharge[0][2])
    # modèles physiques seulement (sans les bornes isotherme / sans sécheur
    # / adiabatique, qui changent l'installation, pas le modèle)
    exclus = ("isotherme", "sans sécheur", "adiabatique", "Flügel")
    c_vals = [nombre(lg[2]) for lg in charge[1:]
              if not any(e in lg[1] for e in exclus)]
    d_vals = [nombre(lg[2]) for lg in decharge[1:]
              if not any(e in lg[1] for e in exclus)]
    inc = lire_tableaux(RAPPORTS / "phase10" / "analyse.md")
    # tableau des intervalles : cherche la ligne « Électricité consommée »
    conso = prod = None
    for tab in inc:
        for lg in tab:
            if lg[0].startswith("Électricité consommée") and len(lg) >= 9:
                conso = (nombre(lg[3]), nombre(lg[5]))
            if lg[0].startswith("Électricité produite") and len(lg) >= 9:
                prod = (nombre(lg[3]), nombre(lg[5]))
    assert conso and prod
    don = pd.DataFrame([
        {"grandeur": "électricité de charge (kWh)",
         "source": "choix du modèle (phase 7, compresseur, refroidisseur)",
         "bas": min(c_vals), "haut": max(c_vals), "reference": ref_c},
        {"grandeur": "électricité de charge (kWh)",
         "source": "plages du registre (phase 10, 5–95 %)",
         "bas": conso[0], "haut": conso[1], "reference": ref_c},
        {"grandeur": "électricité livrée (kWh)",
         "source": "choix du modèle (phase 7, turbine, détente)",
         "bas": min(d_vals), "haut": max(d_vals), "reference": ref_d},
        {"grandeur": "électricité livrée (kWh)",
         "source": "plages du registre (phase 10, 5–95 %)",
         "bas": prod[0], "haut": prod[1], "reference": ref_d},
    ])
    don["etendue_relative_pct"] = ((don["haut"] - don["bas"])
                                   / don["reference"] * 100)

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        x = np.arange(2)
        mod = don[don["source"].str.startswith("choix")]
        par = don[don["source"].str.startswith("plages")]
        _barres_etiquetees(ax, x, list(mod["etendue_relative_pct"]), 0.38,
                           COULEURS[1], "{:.0f} %", -0.2,
                           "changer de modèle (phase 7)",
                           12 if affiche else 9)
        _barres_etiquetees(ax, x, list(par["etendue_relative_pct"]), 0.38,
                           COULEURS[0], "{:.0f} %", 0.2,
                           "fourchettes des données (phase 10)",
                           12 if affiche else 9)
        ax.set_xticks(x)
        ax.set_xticklabels(["électricité de charge",
                            "électricité livrée"],
                           fontsize=12 if affiche else 9)
        ax.set_ylabel("étendue du résultat (% de la référence)")
        ax.set_ylim(0, don["etendue_relative_pct"].max() * 1.3)
        ax.legend(frameon=False, loc="upper right")

    f = Figure(
        "incertitude_modele_parametres",
        "Incertitude due au modèle et incertitude due aux données",
        "Changer de modèle pèse plus que l'incertitude des données",
        "Étendue de l'électricité de charge et de l'électricité livrée "
        "quand on change le modèle d'un composant (compresseur, "
        "refroidisseur, turbine, détente ; phase 7) et quand on tire les "
        "données du registre dans leurs plages (phase 10).",
        "Les barres orange viennent des rendements génériques de Tola et "
        "de Shi appliqués au banc de Dormoy ; les bleues des fourchettes "
        "publiées.",
        f"charge : modèles {don.iloc[0]['etendue_relative_pct']:.0f} % "
        f"contre données {don.iloc[1]['etendue_relative_pct']:.0f} % ; "
        f"livrée : modèles {don.iloc[2]['etendue_relative_pct']:.0f} % "
        f"contre données {don.iloc[3]['etendue_relative_pct']:.0f} %",
        "rapports/phase7/variantes.md (tableaux 1 et 2) ; "
        "rapports/phase10/analyse.md (section 5)",
        "python rapports/phase7_variantes.py, python -m caes analyser "
        "..., puis python rapports/synthese.py",
        "Les bornes (isotherme, sans sécheur, adiabatique, Flügel) sont "
        "exclues : elles changent l'installation, pas seulement le "
        "modèle ; les deux incertitudes ne portent pas sur la même "
        "configuration (charge 1 → 190 bar contre D isolée).",
        "variantes de la phase 7 et incertitudes de la phase 10",
    )
    return produire_figure(f, tracer, don), don


# --- figure 11 : CAES, batterie, diesel ------------------------------------
def figure_technologies() -> tuple[Figure, pd.DataFrame, pd.DataFrame]:
    tabs = lire_tableaux(RAPPORTS / "scenarios" / "centre_urgence.md")
    comp = tabs[2][1:]
    via = tabs[3][1:]
    don = pd.DataFrame({
        "solution": [lg[0] for lg in comp],
        "unites": [lg[1] for lg in comp],
        "energie_disponible_MWh": [nombre(lg[2]) for lg in comp],
        "masse_t": [nombre(lg[3]) for lg in comp],
        "volume_m3": [nombre(lg[4]) for lg in comp],
        "consommable": [lg[5] for lg in comp],
        "cout_source": [lg[6] for lg in comp],
        "source": [lg[7] for lg in comp],
    })
    viab = pd.DataFrame({"indicateur": [lg[0] for lg in via],
                         "module_D": [nombre(lg[1]) for lg in via],
                         "megapack": [nombre(lg[2]) for lg in via],
                         "rapport": [nombre(lg[3]) for lg in via]})
    noms = ["air comprimé\n(192 modules D)", "batteries\n(3 Megapack)",
            "diesel\n(2 génératrices\n+ carburant)"]

    def tracer(ax: plt.Axes, affiche: bool) -> None:
        x = np.arange(3)
        _barres_etiquetees(ax, x, list(don["masse_t"]), 0.6, COULEURS[0],
                           "{:.0f} t", 0.0, None, 12 if affiche else 9)
        ax.set_xticks(x)
        ax.set_xticklabels(noms, fontsize=12 if affiche else 9)
        ax.set_ylabel("masse pour 7,2 MWh sur 72 h (tonnes)")
        ax.set_ylim(0, don["masse_t"].max() * 1.2)

    f = Figure(
        "comparaison_technologies",
        "Tenir un centre d'urgence 72 h : masse de trois solutions",
        "Résultat négatif : dix fois plus lourd que des batteries",
        "Masse nécessaire pour fournir 7,2 MWh sur 72 h (120 kW le jour, "
        "60 kW la nuit) avec des modules d'air comprimé D, des batteries "
        "en conteneur ou des génératrices diesel avec leur carburant.",
        "Une barre par solution ; la masse de l'air comprimé compte les "
        "bouteilles et le gravier seulement (compresseurs et turbines "
        "exclus : le vrai chiffre est plus lourd).",
        f"{don.iloc[0]['masse_t']:.0f} t d'air comprimé contre "
        f"{don.iloc[1]['masse_t']:.0f} t de batteries et "
        f"{don.iloc[2]['masse_t']:.1f} t de diesel ; "
        f"électricité par tonne × {viab.iloc[0]['rapport']:.0f} à gagner",
        "rapports/scenarios/centre_urgence.md (tableaux 3 et 4)",
        "python rapports/scenarios_centre_urgence.py puis python "
        "rapports/synthese.py",
        "Fiche Megapack de 2020 et fiche D100 GC de 2020 ; coûts en "
        "fourchettes (NREL 2023 pour 2030, Bazdar via Dormoy) ; profil "
        "de demande hypothétique.",
        "scénario d'exemple « centre d'urgence » (phase 11)",
    )
    return produire_figure(f, tracer, don), don, viab


# --- documents -------------------------------------------------------------
def ecrire_figures_md(figs: list[Figure]) -> None:
    L = ["# Figures finales\n",
         "*Générées par `python rapports/synthese.py` dans "
         "`rapports/synthese/figures/`. Chaque figure existe en version "
         "annexe (`<nom>.png` à 300 dpi, `<nom>.svg`) et affiche "
         "(`<nom>_affiche.*`, polices agrandies, titre court, lisible à "
         "1,5 m) ; ses données sont dans `<nom>.csv`. Les PNG et SVG ne "
         "sont pas suivis par git ; les CSV et cette page le sont. Style "
         "commun `caes/graphiques.py`. Pas de légende rédigée : ce que la "
         "figure montre, comment la lire, le chiffre clé, les données, la "
         "commande, les limites.*\n",
         "| # | Fichier | Titre (annexe) | Question |",
         "|---|---|---|---|"]
    questions = ["1", "1", "2", "3", "4", "5", "6", "6", "7", "6", "8"]
    for i, (f, q) in enumerate(zip(figs, questions), 1):
        L.append(f"| {i} | `{f.nom}` | {f.titre} | {q} |")
    L.append("")
    L.append("## Figures écartées, et pourquoi\n")
    L.append("- Les cinq cascades « 1000 unités » de A à E "
             "(`rapports/phase5/cascade_*.png`) : redondantes avec la "
             "figure 3 et le tableau des architectures ; D suffit.\n"
             "- Le givre selon le climat (`rapports/phase9/fig_givre.png`) "
             ": l'information tient en une ligne du constat 5.\n"
             "- Le dimensionnement des cuves "
             "(`rapports/phase5/fig_dimensionnement.png`) : repris en "
             "chiffres dans le constat 3.\n"
             "- Les courbes de puissance d'un module et de la flotte "
             "(`rapports/scenarios/centre_urgence_*.png`) : utiles en "
             "annexe du rapport de scénario, pas pour l'affiche.\n"
             "- L'histogramme des incertitudes "
             "(`rapports/phase10/incertitudes.png`) : remplacé par la "
             "figure 10, qui met l'incertitude des données en face de "
             "celle des modèles.\n")
    for i, f in enumerate(figs, 1):
        L.append(f"## {i}. `{f.nom}`\n")
        L.append(f"**Ce que la figure montre.** {f.montre}\n")
        L.append(f"**Comment la lire.** {f.lecture}\n")
        L.append(f"**Chiffre clé.** {f.chiffre_cle}.\n")
        L.append(f"**Données.** {f.donnees} ; données tracées : "
                 f"`figures/{f.nom}.csv`.\n")
        L.append(f"**Commande.** `{f.commande}`.\n")
        L.append(f"**Limites.** {f.limites}\n")
        L.append(f"**Fichiers.** " + ", ".join(f"`{x}`" for x in f.fichiers)
                 + ".\n")
    (SORTIE / "figures.md").write_text("\n".join(L), encoding="utf-8")


def ecrire_constats(tb: list[dict[str, str]], rend: pd.DataFrame,
                    transport: pd.DataFrame, temp: pd.DataFrame,
                    sobol: pd.DataFrame, pareto: pd.DataFrame,
                    techno: pd.DataFrame, viab: pd.DataFrame,
                    incert: pd.DataFrame) -> None:
    mes = [r for r in tb if r["nature"] == "mesure"]
    verd = {v: sum(1 for r in tb if r["verdict"] == v)
            for v in ("reproduit", "écart expliqué", "non expliqué")}
    r = rend.set_index("cas")
    d20 = transport[transport["isolant_cm"] == 20].set_index("duree_j")
    t = temp.set_index("T_amb_degC")
    ge = lire_tableaux(RAPPORTS / "scenarios" / "grande_echelle.md")[0]
    ge_d = {lg[0]: (nombre(lg[1]), nombre(lg[2])) for lg in ge[1:]}
    hum = lire_tableaux(RAPPORTS / "phase9" / "humidite.md")[0]
    hum_d = {lg[0].strip("`"): nombre(lg[3]) for lg in hum[1:]}
    fr = pareto[pareto["front"]].sort_values("energie_produite_kwh")
    cas_base = next(x for x in tb if "cas de base" in x["grandeur"])
    e_A = _fr(r.loc["A", "electricite_livree_kwh"], 2)
    e_D = _fr(r.loc["D", "electricite_livree_kwh"], 2)
    e_7j = _fr(d20.loc[7, "electricite_livree_kwh"])
    rte_hiver = _fr(r.loc["D hiver", "rte_sans_chaleur_pct"])
    st = [_fr(x, 2) for x in sobol["ST"].iloc[:5]]
    ic0 = (_fr(sobol.iloc[0]["ST_ic_bas"], 2),
           _fr(sobol.iloc[0]["ST_ic_haut"], 2))
    v_m3 = (viab.iloc[1]["module_D"], viab.iloc[1]["megapack"])
    CLE_M3 = "Électricité livrée par m³ de réservoir (kWh/m³)"
    L = ["# Constats chiffrés\n",
         "*Généré par `python rapports/synthese.py`. Une fiche par "
         "question : chiffres clés, figure, preuve (fichier d'où vient le "
         "chiffre), niveau de confiance (validé sur mesure / validé sur "
         "simulation publiée / modèle non validé / dépend d'une "
         "hypothèse), ce qui pourrait le faire changer. Chaque chiffre "
         "recopié ici est contrôlé par `docs/chiffres_cles.yaml` "
         "(`python generer_tout.py --etapes verifier`). Toujours les deux "
         "rendements : sans chaleur externe (électricité seule) et avec "
         "(chaleur achetée au dénominateur). Les interprétations "
         "appartiennent à l'auteur.*\n"]

    def fiche(num: int, question: str, chiffres: list[str], figure: str,
              preuves: list[str], confiance: str, change: list[str]) -> None:
        L.append(f"## {num}. {question}\n")
        L.append("**Chiffres clés.**")
        L.extend(f"- {c}" for c in chiffres)
        L.append(f"\n**Figure.** {figure}\n")
        L.append("**Preuve.**")
        L.extend(f"- {p}" for p in preuves)
        L.append(f"\n**Confiance.** {confiance}\n")
        L.append("**Ce qui pourrait le faire changer.**")
        L.extend(f"- {c}" for c in change)
        L.append("")

    fiche(1, "Le simulateur reproduit-il le banc de Dormoy ?", [
        f"Charge 1 → 190 bar : {mes[0]['reference']} kWh mesurés, "
        f"{_fr(float(mes[0]['simule']))} simulés "
        f"({_fr(float(mes[0]['ecart_pct']))} %) ; durée "
        f"{mes[1]['reference']} h mesurées, "
        f"{_fr(float(mes[1]['simule']), 2)} "
        f"({_fr(float(mes[1]['ecart_pct']))} %) ; puissance "
        f"{mes[2]['reference']} kW, {_fr(float(mes[2]['simule']))} "
        f"({_fr(float(mes[2]['ecart_pct']))} %).",
        f"Décharge 190 → 50 bar (8 bouteilles, sans turbine) : "
        f"{mes[3]['reference']} min mesurées, "
        f"{_fr(float(mes[3]['simule']))} "
        f"({_fr(float(mes[3]['ecart_pct']))} %), même chiffre avec le "
        f"détendeur de Cheayb.",
        f"Tableau de bord : 51 grandeurs, {verd['reproduit']} reproduites "
        f"(< 5 %), {verd['écart expliqué']} écarts expliqués, "
        f"{verd['non expliqué']} non expliqué.",
        f"Cas de base de Dormoy (1 étage, sans réchauffage) : "
        f"{cas_base['reference']} kWh publiés, "
        f"{_fr(float(cas_base['simule']))} simulés "
        f"({_fr(float(cas_base['ecart_pct']))} %), **non expliqué**.",
    ], "`figures/validation_mesures` et `figures/ecarts_tableau_de_bord`",
        ["`rapports/validation/tableau_de_bord.csv` (colonnes reference, "
         "simule, ecart_pct, verdict) et `tableau_de_bord.md` (section "
         "« explications »)",
         "`rapports/phase1/validation_charge.md`, "
         "`rapports/phase2/validation_decharge.md`"],
        "validé sur mesure pour la chaîne de charge et le couple "
        "réservoir + détendeur ; validé sur simulation publiée ou fiche "
        "de fabricant pour la turbine (aucune turbine sur le banc) ; le "
        "cas de base reste non expliqué.",
        ["La température de l'air aspiré (52 °C) est déduite du débit "
         "mesuré : une mesure directe la confirmerait ou non.",
         "Les courbes de la figure 8 de Dormoy (rapports de pression) "
         "ne sont pas numérisées (`data/validation/dormoy/A_NUMERISER.md`).",
         "Le détail du calcul de turbine du cas de base n'est pas publié "
         "(courriel aux auteurs possible)."])

    tab1000 = lire_tableaux(RAPPORTS / "phase5" / "tableau_1000_D.md")[0]
    v1000 = {lg[1].replace("**", ""): lg for lg in tab1000[1:]}
    q_ref = sum(nombre(v1000[f"refroidisseur {i} (chaleur rejetée)"][2])
                for i in range(1, 5))
    q_turb = sum(nombre(v1000[f"turbine étage {i} (irréversibilité)"][2])
                 + nombre(v1000[f"génératrice étage {i}"][2])
                 for i in (1, 2, 3))
    q_cuves = sum(nombre(v1000[f"cuve {i} (restitution gravier → air)"][2])
                  for i in (1, 2, 3))
    fiche(2, "Où va l'énergie dans l'installation de Dormoy ?", [
        f"Architecture D, 1000 unités d'exergie tirées du réseau : "
        f"moteur et mécanique {nombre(v1000['moteur et mécanique'][2]):.0f}"
        f" ; refroidisseurs "
        f"{q_ref:.0f}"
        f" ; air non refoulé "
        f"{nombre(v1000['air rejeté (rendement volumétrique)'][2]):.0f} ; "
        f"sécheur {nombre(v1000['air rejeté (sécheur)'][2]):.0f} ; "
        f"stocké dans l'air "
        f"{nombre(v1000['Exergie stockée dans les réservoirs'][3]):.0f}.",
        f"Décharge : détendeur {nombre(v1000['détendeur (laminage)'][2]):.0f}"
        f" ; turbines et génératrices (trois étages) "
        f"{q_turb:.0f}"
        f" ; cuves (restitution) "
        f"{q_cuves:.0f}"
        f" ; **électricité rendue "
        f"{nombre(v1000['Électricité rendue au réseau'][3]):.0f}**.",
        "Cas de base (A, 1 étage, détendeur 190 → 3 bar) : le détendeur "
        "détruit 234 unités sur 329 stockées (68 %), la turbine n'en "
        "reçoit presque plus (`rapports/phase3/exergie.md`).",
        "La chaleur des refroidisseurs vaut 689 unités d'énergie mais 156 "
        "d'exergie (chaleur tiède) : c'est pourquoi la récupérer rapporte "
        "moins que son énergie ne le laisse croire.",
    ], "`figures/cascade_1000_D`",
        ["`rapports/phase5/tableau_1000_D.md` (37 étapes) et "
         "`rapports/phase5/architectures.md` (section 2)",
         "`rapports/phase3/exergie.md` (cas de base et 3 étages)"],
        "bilan d'exergie fermé à 0,2 % (résidus) sur des chaînes validées "
        "sur mesure (charge) ; la part du détendeur dépend de la "
        "consigne de 40 bar (fabricant).",
        ["La pression glissante (phase 7) supprime le poste détendeur ; "
         "avec Flügel, la turbine DEPRAG sort de son point nominal.",
         "Un rendement mécanique du compresseur différent (plage 69–74 %) "
         "déplace le premier poste."])

    fiche(3, "Que gagne-t-on à garder la chaleur de compression dans du "
             "gravier ?", [
        f"A (sans réchauffage) : {_fr(r.loc['A', 'rte_sans_chaleur_pct'])} % "
        f"; B (chaudière) : {_fr(r.loc['B', 'rte_sans_chaleur_pct'])} % sans "
        f"compter la chaleur, {_fr(r.loc['B', 'rte_avec_chaleur_pct'])} % "
        f"avec ({_fr(r.loc['B', 'chaleur_externe_kwh'])} kWh achetés) ; "
        f"C (réserve idéale) : {_fr(r.loc['C', 'rte_sans_chaleur_pct'])} % ; "
        f"D (gravier direct) : {_fr(r.loc['D', 'rte_sans_chaleur_pct'])} % ; "
        f"E (gravier + boucle d'air) : "
        f"{_fr(r.loc['E', 'rte_sans_chaleur_pct'])} %, sans chaleur "
        f"achetée.",
        f"Électricité livrée par cycle : A {e_A} kWh, "
        f"D {e_D} kWh ; chaleur rendue "
        f"à l'air par les cuves de D : "
        f"{_fr(r.loc['D', 'chaleur_cuves_kwh'])} kWh ; chaleur restante "
        f"dans les cuves après la décharge : 48 kWh (coussin non "
        "utilisé).",
        "Dimensionnement (phase 5) : au-dessous du volume de base (1,25 m³ "
        "de gravier, 2 406 kg), les turbines reçoivent de l'air trop froid "
        "(k = 0,5 : 16,8 %, k = 0,25 : 14,5 %) ; au-dessus, rien ne change "
        "(k = 2 : 17,2 %).",
        "Le passage de 16,8 % (B) à 17,1 % (D) n'est pas un gain de "
        "rendement : c'est le même rendement sans acheter de chaleur ; "
        "le gain réel est 16,8 → 13,9 % évité.",
    ], "`figures/rendements_A_E`",
        ["`rapports/scenarios/dormoy_gravier.md` (tableau des résultats, "
         "régime stable)", "`rapports/phase5/architectures.md` (sections "
         "1 et 3)"],
        "compresseur, refroidisseurs et réservoir validés sur mesure ; "
        "turbine validée sur fiche de fabricant ; lit de gravier vérifié "
        "contre la solution exacte de Schumann et croisé avec Tola (0,1 à "
        "4 %), pas encore validé sur une mesure (Cascetta, Barbour en "
        "attente).",
        ["Une mesure sur un lit de gravier (PDF de Cascetta 2018 ou "
         "Barbour 2015 à déposer).",
         "La corrélation d'échange de Tola, non publiée (Wakao utilisée).",
         "Le rendement de la turbine hors point nominal (données DEPRAG "
         "manquantes)."])

    fiche(4, "Combien de temps la chaleur se conserve-t-elle ?", [
        f"Sous 20 cm de laine minérale à 20 °C : "
        f"{_fr(d20.loc[7, 'part_restante_pct'], 0)} % de la chaleur des "
        f"cuves après 7 jours, {_fr(d20.loc[14, 'part_restante_pct'], 0)} % "
        f"après 14, {_fr(d20.loc[28, 'part_restante_pct'], 0)} % après 28, "
        f"{_fr(d20.loc[56, 'part_restante_pct'], 0)} % après 56.",
        f"Électricité livrée à l'arrivée : {e_7j} kWh "
        f"à 7 jours, {_fr(d20.loc[56, 'electricite_livree_kwh'])} kWh à 56 "
        f"jours, contre 40,6 kWh sans transport : l'air comprimé ne perd "
        f"rien, seul le réchauffage des turbines manque.",
        "Constante de temps calculée à la main : 26 jours pour une cuve de "
        "2 m³ sous 20 cm (fiche Dormoy : ≈ 23 jours) ; 18 jours pour la "
        "cuve 3 du banc (0,7 m³).",
        "Isolant 10 cm : 9 % de chaleur restante à 28 jours ; 40 cm : 48 %. "
        "Cuves quatre fois plus grosses : 39 % au lieu de 25 % à 28 jours.",
        "Fuites d'air : 0,5 %/j pendant 28 jours → 26,4 kWh livrés au lieu "
        "de 32,5 ; 2 %/j → 11,7 kWh.",
        "Chaudière d'appoint : 39,3 kWh livrés quelle que soit la durée, "
        "pour 1,6 kWh (7 j) à 40,3 kWh (56 j) de chaleur externe.",
    ], "`figures/chaleur_restante_transport`",
        ["`rapports/scenarios/transport.md` (tableaux 1 à 6)"],
        "modèle non validé sur mesure (pertes d'un isolant plan, F41, "
        "conductivité d'Ablaoui 2023 ; lit de gravier croisé avec Tola) ; "
        "le taux de fuite est une hypothèse.",
        ["Une mesure de refroidissement d'une cuve isolée réelle.",
         "La conductivité de la laine à la température de la cuve (0,047 "
         "W/m·K à 100 °C contre 0,036 à 20 °C).",
         "Une mesure d'étanchéité des bouteilles."])

    fiche(5, "Quel est l'effet de l'hiver québécois ?", [
        f"D avec l'air aspiré dehors : {_fr(t.loc[-20, 'rte_pct'])} % à "
        f"−20 °C, {_fr(t.loc[0, 'rte_pct'])} % à 0 °C, "
        f"{_fr(t.loc[20, 'rte_pct'])} % à 20 °C, "
        f"{_fr(t.loc[30, 'rte_pct'])} % à 30 °C (deux cycles).",
        f"Au régime stable : D hiver {rte_hiver} % "
        f"contre D {_fr(r.loc['D', 'rte_sans_chaleur_pct'])} %, mais air "
        f"rejeté à {r.loc['D hiver', 'T_rejet_min_degC']:.0f} °C (cuves sous "
        f"la cible) contre {r.loc['D', 'T_rejet_min_degC']:.0f} °C.",
        "Transport en hiver (profil autour de −20 °C, 20 cm) : même part "
        "de chaleur restante qu'à 20 °C (50 % à 14 jours), électricité "
        "32,3 kWh à 28 jours, air rejeté −100 °C, givre dans les "
        "refroidisseurs du compresseur.",
        "Eau et givre (phase 9) : avec des séparateurs seuls, le réservoir "
        "condense 0,04 kg d'eau par cycle à −20 °C et 1,0 kg à 30 °C ; le "
        "détendeur de B givre en hiver (5 à 12 g par décharge) ; le "
        "sécheur reste nécessaire dans les douze climats testés.",
    ], "`figures/effet_temperature`",
        ["`rapports/synthese/figures/effet_temperature.csv` (simulé par "
         "`synthese.py`)", "`rapports/scenarios/dormoy_gravier.md` (ligne "
         "D hiver)", "`rapports/scenarios/transport.md` (tableau 2)",
         "`rapports/phase9/humidite.md` (sections 2 et 3)"],
        "la chaîne de charge est validée sur mesure à 20 °C seulement ; "
        "aucune mesure par temps froid ; l'air humide est extrapolé "
        "au-delà de 10 MPa ; les profils météo sont des sinusoïdes "
        "hypothétiques.",
        ["Un essai de charge en hiver.",
         "Des normales climatiques à la place des profils sinusoïdaux.",
         "Le comportement des refroidisseurs quand leur condensat gèle."])

    fiche(6, "Quels paramètres comptent le plus ?", [
        f"Indices de Sobol du rendement de D isolée (384 simulations) : "
        f"rendement mécanique du compresseur S_T = {st[0]}"
        f" [{ic0[0]} ; {ic0[1]}], "
        f"volume des cuves {st[1]} (seul : "
        f"{_fr(sobol.iloc[1]['S1'], 2)}), pression maximale "
        f"{st[2]}, température ambiante "
        f"{st[3]}, isolant {st[4]}.",
        "Un paramètre à la fois : rendement mécanique ± 1,2 point de "
        "rendement, hiver + 1,5 point, pression 120 → 250 bar − 1,6 point "
        "mais électricité livrée 20 → 55 kWh.",
        f"Fourchettes du registre propagées : rendement 17,2 % ± 1,05 point "
        f"(5–95 %), électricité consommée "
        f"{incert.iloc[1]['bas']:.0f} à {incert.iloc[1]['haut']:.0f} kWh, "
        f"électricité livrée {incert.iloc[3]['bas']:.1f} à "
        f"{incert.iloc[3]['haut']:.1f} kWh ; la marge vient du rendement "
        "mécanique (Spearman +0,96).",
        "Humidité ambiante : indice nul par construction (bilan sur l'air "
        "sec) ; granulométrie du gravier et épaisseur d'isolant : "
        "presque rien sur le rendement.",
    ], "`figures/tornade` et `figures/sobol`",
        ["`rapports/phase10/analyse.md` (sections 3, 4, 5)",
         "`rapports/phase10/evaluations.csv`"],
        "méthode standard (Saltelli, scipy) sur un modèle validé en partie "
        "; n = 32 : intervalles larges ; les plages « choix de l'analyse "
        "» ne sont pas publiées.",
        ["Doubler n (double la durée, 50 min → 100 min).",
         "Une plage publiée pour la pression, les cuves et l'isolant.",
         "Inclure le givre ou l'eau dans les sorties (l'humidité "
         "compterait alors)."])

    fiche(7, "Quels compromis entre rendement, masse et volume ?", [
        f"Front de Pareto électricité livrée contre masse (bouteilles + "
        f"gravier) : de {fr['energie_produite_kwh'].min():.1f} kWh pour "
        f"{fr['masse_totale_kg'].min():.0f} kg à "
        f"{fr['energie_produite_kwh'].max():.1f} kWh pour "
        f"{fr['masse_totale_kg'].max():.0f} kg ; coude à 250 bar et cuves "
        f"× 0,5 (50,8 kWh, 2 907 kg).",
        "La configuration D de départ (40,5 kWh, 3 699 kg) est dominée : "
        "les mêmes 40 kWh s'obtiennent avec 2 519 kg (193 bar, cuves "
        "× 0,5, isolant 23 cm).",
        "La pression est à sa borne haute (250 bar) sur 47 % du front et "
        "les cuves à leur borne basse sur 39 % : la plage limite le front.",
        "Revers : à cuves × 0,5, l'air rejeté descend à −38 °C (givre) ; "
        "un objectif ou une contrainte manque.",
        "Rendement contre volume des cuves (phase 5) : k = 0,5 à 2 ne "
        "change le rendement que de 16,8 à 17,2 % ; k = 0,25 le fait "
        "tomber à 14,5 %.",
    ], "`figures/pareto`",
        ["`rapports/phase10/analyse.md` (section 6) et "
         "`evaluations.csv` (étape pareto)",
         "`rapports/phase5/architectures.md` (section 3)"],
        "front approché (16 × 12, graine 1, reproductible) ; masse par "
        "paroi mince calibrée sur les bouteilles de Dormoy (107 kg "
        "retrouvés à 3 %) ; coefficient de sécurité et pression de "
        "service en hypothèses.",
        ["Élargir la plage de pression (300 bar, service des bouteilles).",
         "Ajouter la contrainte « air rejeté > 0 °C ».",
         "Compter compresseur, turbine et échangeurs dans la masse."])

    fiche(8, "Est-ce compétitif ? (résultat négatif)", [
        f"Centre d'urgence, 7,2 MWh sur 72 h : {techno.iloc[0]['unites']} "
        f"d'air comprimé, {techno.iloc[0]['masse_t']:.0f} t, "
        f"{techno.iloc[0]['volume_m3']:.0f} m³ de bouteilles, "
        f"{techno.iloc[0]['consommable']} ; contre "
        f"{techno.iloc[1]['unites']} Megapack ({techno.iloc[1]['masse_t']:.0f}"
        f" t, {techno.iloc[1]['volume_m3']:.0f} m³) ou "
        f"{techno.iloc[2]['unites']} ({techno.iloc[2]['masse_t']:.1f} t, "
        f"{techno.iloc[2]['consommable']}).",
        f"Électricité livrée par tonne : {viab.iloc[0]['module_D']:.1f} kWh/t "
        f"(module D) contre {viab.iloc[0]['megapack']:.0f} (Megapack), "
        f"facteur {viab.iloc[0]['rapport']:.0f} ; par m³ : "
        f"{v_m3[0]:.1f} contre {v_m3[1]:.0f}, "
        f"facteur {viab.iloc[1]['rapport']:.0f} ; rendement 16,0 % contre "
        f"90 %.",
        f"Coûts d'après les sources : {techno.iloc[0]['cout_source']} ; "
        f"batteries {techno.iloc[1]['cout_source']}.",
        "Un module livre 39,3 kWh à 62 kW en 38 min ; 192 modules "
        "chargés d'avance demandent 47 MWh d'électricité.",
        "Les leviers connus (pression glissante, pression plus haute, "
        "cuves réduites, meilleur compresseur) ne donnent pas un facteur "
        "11 : l'air comprimé hors sol n'est pas une solution de secours "
        "transportable à cette échelle.",
    ], "`figures/comparaison_technologies`",
        ["`rapports/scenarios/centre_urgence.md` (tableaux 1 à 4)"],
        "modèle D validé en partie (charge sur mesure) ; fiches Megapack "
        "2020 et D100 GC 2020 (fabricant) ; coûts : NREL 2023 (projection "
        "2030, dollars de 2022) et Bazdar 2022 via Dormoy ; profil de "
        "demande hypothétique ; masse du module sans compresseur ni "
        "turbine.",
        ["Un profil de demande mesuré (données ouvertes de bâtiment).",
         "Des fiches de fabricant récentes (Megapack 2025 chiffrée).",
         "Le cas fixe de longue durée ou la caverne, où l'air comprimé a "
         "son intérêt (constat 9)."])

    fiche(9, "Qu'est-ce qui change à grande échelle ?", [
        f"Shi 2024 (100 MW, réservoir de 118 000 m³, 4 à 10 MPa) contre D "
        f"(5,86 m³, 190 bar) : rendement "
        f"{_fr(ge_d['Rendement aller-retour (%)'][0])} % contre "
        f"{_fr(ge_d['Rendement aller-retour (%)'][1])} % ; électricité par "
        f"m³ de réservoir "
        f"{_fr(ge_d[CLE_M3][0])} "
        f"contre {_fr(ge_d[CLE_M3][1])} kWh/m³ ; "
        f"par tonne d'air {_fr(ge_d[CLE_TONNE][0])} contre "
        f"{_fr(ge_d[CLE_TONNE][1])} kWh/t.",
        "Quatre choix de modèle expliquent l'écart, tous visibles dans "
        "le YAML : réservoir adiabatique (la chaleur de compression reste "
        "dans l'air) contre paroi qui refroidit ; pression glissante "
        "contre détendeur ; eau sous pression contre gravier ; 10 MPa "
        "contre 19 MPa.",
        "Tableau de bord sur Shi : compresseurs 1 à 3 à 0,1 %, turbines à "
        "3 %, rendement 65,0 % contre 67,64 % publié ; durées et masse à "
        "−6 à −9 % (expliqués) ; prépublication non révisée, aucune "
        "mesure.",
        f"Sécheur (phase 9) : à 190 bar, l'air humide est extrapolé ; avec "
        f"des séparateurs seuls B rend {_fr(hum_d['B_separateur.yaml'])} % "
        f"contre {_fr(hum_d['B_secheur_adsorption.yaml'])} % avec le "
        f"sécheur de Dormoy, mais condense 0,9 kg d'eau par cycle.",
    ], "aucune figure dédiée (tableau dans `comparaisons.md`)",
        ["`rapports/scenarios/grande_echelle.md`",
         "`rapports/validation/tableau_de_bord.csv` (jeu Shi)",
         "`rapports/phase9/humidite.md` (tableau 1)"],
        "croisement avec une simulation publiée non révisée ; aucune "
        "mesure à cette échelle.",
        ["Une mesure sur une centrale A-CAES (aucune publiée avec "
         "données ouvertes).",
         "Le modèle thermique de la caverne (Tola ne le décrit pas)."])
    (SORTIE / "constats.md").write_text("\n".join(L), encoding="utf-8")


def ecrire_comparaisons(tb: list[dict[str, str]], rend: pd.DataFrame,
                        techno: pd.DataFrame, viab: pd.DataFrame,
                        reg: Registre) -> None:
    L = ["# Comparaisons\n",
         "*Généré par `python rapports/synthese.py` ; les CSV "
         "correspondants sont à côté. Deux rendements partout.*\n"]
    # --- architectures -------------------------------------------------------
    V = reg.si("reservoir.volume_total")
    p_rel = (reg.si("essai_charge.pression_finale")
             - reg.si("ambiance.p_amb_essai"))
    m_res = masse_reservoir_paroi_mince(
        p_rel, V, reg.si("reservoir.diametre_interieur"),
        reg.si("reservoir.resistance_specifique_equivalente"),
        reg.si("reservoir.coefficient_securite")).masse_kg
    v_cuves = 0.35 + 0.2 + 0.7
    m_grav = (v_cuves * (1 - reg.si("materiau.gravier_tola.porosite"))
              * reg.si("materiau.gravier_tola.masse_volumique"))
    arch = rend.copy()
    arch["masse_reservoirs_kg"] = m_res
    arch["masse_gravier_kg"] = [m_grav if c.startswith(("D", "E")) else 0.0
                                for c in arch["cas"]]
    arch["masse_totale_kg"] = arch["masse_reservoirs_kg"] + arch[
        "masse_gravier_kg"]
    arch["volume_reservoirs_m3"] = V
    arch["volume_cuves_m3"] = [v_cuves if c.startswith(("D", "E")) else 0.0
                               for c in arch["cas"]]
    arch.to_csv(SORTIE / "comparaisons_architectures.csv", index=False,
                encoding="utf-8")
    L.append("## 1. Architectures A à E (régime stable, dernier cycle)\n")
    L.append("| Cas | Architecture | Électricité consommée (kWh) | "
             "Électricité livrée (kWh) | Chaleur des cuves → air (kWh) | "
             "Chaleur externe (kWh) | Rendement sans chaleur externe | "
             "Rendement avec chaleur externe | Masse bouteilles + gravier "
             "(kg) | Volume réservoir + cuves (m³) | Air rejeté min (°C) |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for _, a in arch.iterrows():
        L.append(f"| {a['cas']} | {a['architecture']} | "
                 f"{a['electricite_consommee_kwh']:.1f} | "
                 f"{a['electricite_livree_kwh']:.2f} | "
                 f"{a['chaleur_cuves_kwh']:.1f} | "
                 f"{a['chaleur_externe_kwh']:.1f} | "
                 f"{a['rte_sans_chaleur_pct']:.1f} % | "
                 f"{a['rte_avec_chaleur_pct']:.1f} % | "
                 f"{a['masse_totale_kg']:.0f} | "
                 f"{a['volume_reservoirs_m3'] + a['volume_cuves_m3']:.2f} | "
                 f"{a['T_rejet_min_degC']:.0f} |")
    L.append("\nMasse : bouteilles par paroi mince (F44, 190 bar, "
             f"{m_res:.0f} kg) et gravier des cuves ({m_grav:.0f} kg pour "
             "1,25 m³) ; compresseur, turbines, échangeurs non comptés. "
             "Avertissements par cas : `rapports/scenarios/dormoy_gravier.md`"
             ".\n")
    # --- choix de modèle -----------------------------------------------------
    tabs = lire_tableaux(RAPPORTS / "phase7" / "variantes.md")
    lignes = []
    for tab, etape, col_ref in ((tabs[0], "charge 1 → 190 bar", 2),
                                (tabs[1], "décharge 190 → 55 bar", 2)):
        ref = nombre(tab[1][col_ref])
        for lg in tab[1:]:
            val = nombre(lg[col_ref])
            lignes.append({"etape": etape, "scenario": lg[0].strip("`"),
                           "modele": lg[1], "electricite_kwh": val,
                           "ecart_pct": (val - ref) / ref * 100})
    tab3 = tabs[2]
    ref3 = nombre(tab3[1][5])
    for lg in tab3[1:]:
        lignes.append({"etape": "cycles (stockage de chaleur, attente)",
                       "scenario": lg[0].strip("`"), "modele": lg[1],
                       "electricite_kwh": nombre(lg[4]),
                       "ecart_pct": (nombre(lg[5]) - ref3)})
    mod = pd.DataFrame(lignes)
    mod.to_csv(SORTIE / "comparaisons_modeles.csv", index=False,
               encoding="utf-8")
    L.append("## 2. Choix de modèle : l'incertitude due au modèle\n")
    L.append("Chaque ligne change un seul composant par rapport à la "
             "référence de Dormoy (phase 7). Pour les cycles, l'écart est "
             "en points de rendement. À lire à côté de l'incertitude due "
             "aux données (phase 10 : ± 1,05 point de rendement, ± 15 kWh "
             "de charge).\n")
    L.append("| Étape | Scénario | Modèle changé | Électricité (kWh) | "
             "Écart à la référence |")
    L.append("|---|---|---|---|---|")
    for _, m in mod.iterrows():
        unite = " pt" if m["etape"].startswith("cycles") else " %"
        L.append(f"| {m['etape']} | `{m['scenario']}` | {m['modele']} | "
                 f"{m['electricite_kwh']:.1f} | {m['ecart_pct']:+.1f}"
                 f"{unite} |")
    L.append("")
    # --- littérature ---------------------------------------------------------
    groupes = [
        ("Le banc de Dormoy, mesures", lambda r: r["nature"] == "mesure"),
        ("Le banc de Dormoy, simulations et fiche DEPRAG",
         lambda r: r["jeu"].startswith("Dormoy") and r["nature"] != "mesure"),
        ("Cuves de gravier et centrale de Tola",
         lambda r: r["jeu"].startswith("Tola")),
        ("Centrale de 100 MW de Shi", lambda r: r["jeu"].startswith("Shi")),
    ]
    lit = []
    L.append("## 3. Nos chiffres face à la littérature\n")
    for titre, filtre in groupes:
        L.append(f"### {titre}\n")
        L.append("| Grandeur | Composant ou chaîne | Publié | Simulé | "
                 "Écart | Verdict | Explication |")
        L.append("|---|---|---|---|---|---|---|")
        for r in tb:
            if not filtre(r):
                continue
            cle = _cle_explication(r)
            L.append(f"| {r['grandeur']} | {r['composant']} | "
                     f"{r['reference']} {r['unite']} | "
                     f"{float(r['simule']):.4g} | "
                     f"{float(r['ecart_pct']):+.1f} % | {r['verdict']} | "
                     f"{cle or '–'} |")
            lit.append({"groupe": titre, **r, "explication": cle})
        L.append("")
    pd.DataFrame(lit).to_csv(SORTIE / "comparaisons_litterature.csv",
                             index=False, encoding="utf-8")
    L.append("Les paragraphes d'explication sont dans "
             "`rapports/validation/tableau_de_bord.md` (clé entre "
             "parenthèses) et repris dans `ecarts-litterature.md`.\n")
    # --- technologies --------------------------------------------------------
    L.append("## 4. Autres technologies (centre d'urgence, 7,2 MWh sur "
             "72 h)\n")
    L.append("| Solution | Unités | Énergie disponible (MWh) | Masse (t) | "
             "Volume ou emprise (m³) | Consommable | Coût d'après les "
             "sources | Source (année) |")
    L.append("|---|---|---|---|---|---|---|---|")
    for _, t in techno.iterrows():
        L.append(f"| {t['solution']} | {t['unites']} | "
                 f"{t['energie_disponible_MWh']:.1f} | {t['masse_t']:.1f} | "
                 f"{t['volume_m3']:.0f} | {t['consommable']} | "
                 f"{t['cout_source']} | {t['source']} |")
    L.append("\n| Indicateur | Module D | Megapack | Rapport |")
    L.append("|---|---|---|---|")
    for _, v in viab.iterrows():
        L.append(f"| {v['indicateur']} | {v['module_D']:.4g} | "
                 f"{v['megapack']:.4g} | × {v['rapport']:.3g} |")
    L.append("\nLimites des sources : fiche Megapack rev. 2.1 (2020, les "
             "fiches 2025 sont chiffrées) ; fiche Cat D100 GC (2020) ; "
             "coûts NREL 2023 en dollars de 2022 pour 2030 ; coût CAES = "
             "réservoirs seuls (Dormoy d'après Bazdar 2022) ; profil de "
             "demande hypothétique.\n")
    techno.to_csv(SORTIE / "comparaisons_technologies.csv", index=False,
                  encoding="utf-8")
    (SORTIE / "comparaisons.md").write_text("\n".join(L), encoding="utf-8")


def _cle_explication(r: dict[str, str]) -> str:
    g, c = r["grandeur"], r["composant"]
    if abs(float(r["ecart_pct"])) < 5 and r["verdict"] == "reproduit":
        return ""
    if "cas de base" in g:
        return "cas_base"
    if "3 étages" in c or "3 étages" in g:
        return "trois_etages"
    if "130 °C" in g:
        return "chaleur_sup130"
    if "CVHP" in c or "caverne" in c:
        return "tola_cave"
    if "turbines" in c and "Tola" in r["jeu"] or "cycle complet, cas C" in c:
        return "tola_turbines"
    if "lit de gravier" in c:
        return "tes_tola"
    if "compresseur 4" in c:
        return "shi_comp4"
    if "eau sous pression" in c:
        return "shi_eau"
    if "Shi" in r["jeu"]:
        return "shi_cycle"
    return ""


TRANCHER = {
    "cas_base": "le détail du calcul de turbine de Dormoy (travail aux "
                "conditions nominales ?) : courriel aux auteurs ; les "
                "courbes de la figure 8 à numériser.",
    "trois_etages": "le texte de Dormoy est incohérent (62 kW × 40 min = "
                    "41,3 kWh ≠ 16 % de 290 kWh) : demander la valeur "
                    "exacte ; une mesure avec turbine.",
    "chaleur_sup130": "les lois de variation des rapports des étages 3 et "
                      "4 en pression (non publiées) : numériser la figure "
                      "8.",
    "tola_cave": "le modèle thermique de la caverne de Tola (non décrit) : "
                 "demander aux auteurs ; sinon une plage 15–55 °C.",
    "tola_turbines": "la corrélation d'échange des cuves et la répartition "
                     "des rapports entre turbines (non publiées) ; les "
                     "courbes de température de sortie des cuves de Tola.",
    "tes_tola": "une mesure sur lit de roches (Cascetta 2018, Barbour "
                "2015 : PDF à déposer).",
    "shi_comp4": "la surpression réelle du compresseur 4 (figure 7 : 0,55 "
                 "MPa ; tableau 4 : 0,24) : version révisée de l'article.",
    "shi_eau": "la masse d'eau et sa température de départ exactes "
               "(prépublication).",
    "shi_cycle": "la température initiale du réservoir (2,78 °C, non "
                 "justifiée) et le rejet du quatrième refroidisseur : "
                 "version révisée de l'article.",
}


def ecrire_ecarts(tb: list[dict[str, str]]) -> None:
    tb_mod = _charger_module(RACINE / "validation" / "tableau_de_bord.py",
                             "tableau_de_bord_synthese")
    expl = tb_mod.EXPLICATIONS
    L = ["# Différences avec la littérature\n",
         "*Généré par `python rapports/synthese.py`. Trois parties : les "
         "écarts de plus de 5 % du tableau de bord avec leur cause et ce "
         "qui permettrait de trancher ; les erreurs et incohérences "
         "trouvées dans les publications, avec le calcul refaisable ; ce "
         "que nos résultats ajoutent aux études.*\n",
         "## 1. Écarts de plus de 5 %\n",
         "| Jeu | Grandeur | Publié | Simulé | Écart | Verdict | Cause "
         "(clé) | Ce qui permettrait de trancher |",
         "|---|---|---|---|---|---|---|---|"]
    gros = [r for r in tb if abs(float(r["ecart_pct"])) >= 5]
    for r in gros:
        cle = _cle_explication(r)
        L.append(f"| {r['jeu'].split(',')[0]} | {r['grandeur']} | "
                 f"{r['reference']} {r['unite']} | "
                 f"{float(r['simule']):.4g} | {float(r['ecart_pct']):+.1f} %"
                 f" | {r['verdict']} | {cle or '–'} | "
                 f"{TRANCHER.get(cle, '–')} |")
    L.append(f"\n{len(gros)} écarts de plus de 5 % sur 51 grandeurs. "
             "Causes (texte du tableau de bord, `validation/"
             "tableau_de_bord.py`, dictionnaire `EXPLICATIONS`) :\n")
    for cle, (texte, _ok) in expl.items():
        L.append(f"- **`{cle}`** : {texte}")
    L.append("")
    L.append("### Le cas de base de Dormoy : −15 %, non expliqué\n")
    L.append("Pistes examinées et écartées (phases 2, 3, 8 ; "
             "`JOURNAL.md`) :\n")
    L.append("- Température initiale de l'air et des parois (55 °C "
             "mesurés au début de l'essai) : l'écart ne dépend pas de "
             "T₀.\n- Modèle thermique du réservoir (K global contre paroi "
             "avec capacité) : même écart.\n- Refroidissement Joule-Thomson "
             "du détendeur (190 → 3 bar) et refroidissement de l'air dans "
             "le réservoir : ≈ 1,4 kWh chacun ; sans les deux, 15,8 kWh "
             "au lieu de 14,3 ; Dormoy modélise pourtant ces effets.\n"
             "- Rendements mécanique et électrique de l'étage 3 de la "
             "DEPRAG (tableau 9) : appliqués tels quels ; un calcul du "
             "travail aux conditions nominales plutôt qu'aux conditions "
             "réelles donnerait plus.\n- Aucun paramètre n'a été ajusté "
             "pour réduire l'écart (règle du projet) ; il est affiché "
             "dans le tableau de bord, le README et ici.\n")
    L.append("## 2. Erreurs et incohérences trouvées dans les "
             "publications\n")
    tabs = lire_tableaux(RACINE / "docs" / "limites-couvertes.md")
    inco = tabs[1]
    L.append("| Source | Incohérence (référence exacte) | Calcul "
             "refaisable | Ce que le simulateur retient |")
    L.append("|---|---|---|---|")
    calculs = {
        "Volume total": "8 × 0,32 + 12 × 0,27 = 5,80 m³ ; 8 × 0,32 + "
                        "12 × 0,275 = 5,86 m³",
        "Rapport de compression": "texte : 1,52–3,5 ; tableau 7 : "
                                  "1,63–3,50",
        "Débit volumique": "1,609 × 10⁻³ m³/tr × 1782 tr/min × 60 = "
                           "172,0 m³/h (article : 172,4)",
        "Rendement du cas de base": "16,93 / 396 = 4,3 % ; 16,93 / "
                                    "366,75 = 4,6 %",
        "Décharge à 3 étages": "62 kW × 40 min / 60 = 41,3 kWh ; 41,3 / "
                               "290 = 14,2 % ; 16 % × 290 = 46,4 kWh "
                               "demanderait 45 min à 62 kW",
        "L'optimum de pression": "recharge comptée depuis 1 bar : coût "
                                 "fixe de 1 à 18 bar ; depuis la pression "
                                 "d'arrêt, le rendement décroît avec p_max",
        "Les tableaux 7 et 9": "28,48 × 0,97 / (39,76 / 0,97) = 0,674",
        "Caverne non décrite": "m = p V / (R T) : 735 t à 10 MPa dans "
                               "6500 m³ ⇒ T ≈ 35 °C",
        "Figure 7": "7,55 − 7,00 = 0,55 MPa ; tableau 4 : 0,2 + 0,04 = "
                    "0,24 MPa",
        "Réservoir froid": "retour des réchauffeurs à ≈ 55 °C contre 30 °C "
                           "imposés (simulation de la phase 8)",
        "« Capacité CAES »": "1 493 à 1 965 kW sans définition "
                             "(compresseur ? turbine ?)",
    }
    for lg in inco[1:]:
        calc = next((c for k, c in calculs.items() if lg[1].startswith(k)
                     or k in lg[1]), "voir la note du registre")
        L.append(f"| {lg[0]} | {lg[1]} | {calc} | {lg[2]} |")
    L.append("")
    L.append("## 3. Ce que nos résultats ajoutent aux études\n")
    lim = tabs[0]
    L.append("| Étude | Limite reconnue ou relevée | Réponse du simulateur "
             "| État |")
    L.append("|---|---|---|---|")
    for lg in lim[1:]:
        L.append("| " + " | ".join(lg) + " |")
    L.append("\nEn plus, et absent des études lues : l'effet de l'hiver "
             "québécois sur toute la chaîne (constat 5), la conservation "
             "de la chaleur dans le temps avec isolant et fuites (constat "
             "4), l'eau et le givre de l'aspiration au rejet (phase 9), "
             "la comparaison des modèles sur un même banc (comparaisons, "
             "section 2), la propagation des incertitudes du registre "
             "(constat 6).\n")
    (SORTIE / "ecarts-litterature.md").write_text("\n".join(L),
                                                  encoding="utf-8")


def ecrire_limites(reg: Registre, sobol: pd.DataFrame) -> None:
    L = ["# Limites\n",
         "*Généré par `python rapports/synthese.py`. Trois listes : les "
         "données, les modèles (domaine de validité et avertissements "
         "rencontrés), les hypothèses qui pèsent, classées par leur "
         "influence sur le rendement (phase 10).*\n",
         "## 1. Limites des données\n",
         "- Un seul banc mesuré : Dormoy 2024, deux essais (charge 1 → 190 "
         "bar ; décharge 190 → 50 bar sans turbine), cinq grandeurs ; "
         "courbes brutes non partagées (figures à numériser, "
         "`data/validation/dormoy/A_NUMERISER.md`).",
         "- Aucune turbine mesurée : la DEPRAG n'est connue que par sa "
         "fiche (tableau 9, point nominal) ; rendement hors point nominal "
         "inconnu (Flügel avec des coefficients de grosses turbines).",
         "- Jeux en attente : Castellani 2018 (micro-CAES mesuré), "
         "Cascetta 2018 et Barbour 2015 (lits de roches mesurés) : PDF en "
         "accès libre refusés aux robots, à déposer ; Luo (validation de "
         "Zhang S. à 90 L) introuvable ; Venkataramani 2018 non "
         "accessible légalement.",
         "- Shi 2024 est une prépublication non révisée (SSRN) et ses "
         "chiffres ne sont pas tous cohérents (figure 7 contre tableau "
         "4) ; Tola 2022 ne publie ni sa corrélation d'échange ni son "
         "modèle de caverne.",
         "- Fiches de fabricant anciennes : Megapack rev. 2.1 (2020), Cat "
         "D100 GC (2020) ; coûts NREL en dollars de 2022 (projection "
         "2030) ; coût CAES = réservoirs seuls (Bazdar 2022 via Dormoy).",
         "- Les plages des analyses (pression, cuves, isolant, climat) "
         "sont des choix, pas des publications ; les profils météo et de "
         "demande sont des hypothèses.",
         f"- Registre : {len(reg)} paramètres, dont "
         f"{len(reg.par_niveau('hypothese'))} au niveau hypothèse et "
         f"{len(reg.par_niveau('calibration'))} calibrés ; "
         f"{len(reg.orphelins())} orphelins (`docs/registre.md`).",
         "",
         "## 2. Limites des modèles\n"]
    suivi = (RACINE / "docs" / "suivi-modeles.md").read_text(
        encoding="utf-8")
    bloc = suivi.split("## Tableau récapitulatif")[1].split(
        "## Ce qui manque")[0]
    L.append("État de chaque modèle (`docs/suivi-modeles.md`) :\n")
    L.append("| Composant | Modèle | État | Scénarios | Lignes de "
             "validation | Tests |")
    L.append("|---|---|---|---|---|---|")
    for ligne in bloc.splitlines():
        if ligne.startswith("| `"):
            c = [x.strip() for x in ligne.strip("|").split("|")]
            L.append(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {c[4]} | "
                     f"{c[5]} |")
    L.append("")
    manque = suivi.split("## Ce qui manque")[1].split("## Fiches")[0]
    L.append("Ce qui manque :" + manque.strip("\n") + "\n")
    L.append("Avertissements de domaine rencontrés pendant les balayages "
             "de la phase 10 (662 simulations de D isolée, "
             "`rapports/phase10/analyse.md` section 7) :\n")
    tabs = lire_tableaux(RAPPORTS / "phase10" / "analyse.md")
    av = next(t for t in tabs if t[0][0].startswith("Avertissement"))
    L.append("| Avertissement | Simulations | Part | Au nominal ? |")
    L.append("|---|---|---|---|")
    for lg in av[1:]:
        L.append(f"| {lg[0]} | {lg[1]} | {lg[2]} | {lg[3]} |")
    L.append("")
    L.append("Avertissements des scénarios d'exemple (par rapport) : "
             "`rapports/scenarios/dormoy_gravier.md` (givre à la turbine "
             "de A ; cuves de D en charge sous 0 °C : condensation et "
             "givre dans le lit), `rapports/scenarios/transport.md` "
             "(hiver : givre dans les refroidisseurs, condensation dans le "
             "réservoir), `rapports/phase7/variantes.md` (colonne "
             "« avertissements » : air humide au-delà de 10 MPa partout, "
             "Flügel loin du point nominal, adiabatique sur un petit "
             "réservoir).\n")
    L.append("Domaines de validité (F·· de `docs/formules.md`) : Wakao "
             "Re 15–8500 ; Cheayb 25–150 bar ; air humide 10 Pa–10 MPa "
             "(extrapolé à 19 MPa) ; isolant plan (25 % d'erreur sur U "
             "pour 20 cm sur 0,6 m, sens prudent) ; eau sous pression "
             "plafonnée à l'ébullition ; paroi mince t/r < 0,1 ; "
             "équilibre instantané de l'eau (pas de cinétique de "
             "givrage).\n")
    # --- hypothèses qui pèsent -----------------------------------------------
    L.append("## 3. Hypothèses qui pèsent (à mesurer en priorité)\n")
    L.append("Paramètres de niveau `hypothese` ou `calibration` du registre "
             "croisés avec la sensibilité du rendement de D isolée (indice "
             "total de Sobol, phase 10). « non balayé » : paramètre absent "
             "de l'analyse, influence inconnue.\n")
    st = {p: v for p, v in zip(sobol["parametre"], sobol["ST"])}
    corresp = {
        "compresseur.rendement_mecanique": "Rendement mécanique du "
                                           "compresseur (facteur)",
        "compresseur.loi_rendement_mecanique": "Rendement mécanique du "
                                               "compresseur (facteur)",
        "refroidisseur.efficacite_etage1": "Efficacité des refroidisseurs "
                                           "(facteur)",
        "refroidisseur.efficacite_etage2": "Efficacité des refroidisseurs "
                                           "(facteur)",
        "refroidisseur.efficacite_etage3": "Efficacité des refroidisseurs "
                                           "(facteur)",
        "refroidisseur.efficacite_etage4": "Efficacité des refroidisseurs "
                                           "(facteur)",
        "refroidisseur.loi_efficacite_etage4": "Efficacité des "
                                               "refroidisseurs (facteur)",
        "ambiance.T_amb_essai_charge": "Température ambiante",
        "ambiance.humidite_relative_essai": "Humidité relative ambiante",
        "materiau.gravier_tola.conductivite": "Diamètre des particules de "
                                              "gravier",
    }
    lignes = []
    for p in reg.par_niveau("hypothese") + reg.par_niveau("calibration"):
        nom_an = corresp.get(p.id)
        s = st.get(nom_an) if nom_an else None
        lignes.append((p, nom_an, s))
    lignes.sort(key=lambda x: (-(x[2] if x[2] is not None else -1)))
    L.append("| Paramètre | Niveau | Valeur | Paramètre d'analyse | S_T "
             "(rendement) | Effet connu ailleurs |")
    L.append("|---|---|---|---|---|---|")
    autres = {
        "secheur.point_de_rosee_sortie": "phase 9 : à −40 °C le sécheur "
                                         "protège partout ; purge 19 → 5 "
                                         "% : +2,9 points (B)",
        "secheur.appoint.efficacite": "phase 9 : B 19,7 % au lieu de "
                                      "16,8 %",
        "separateur.efficacite": "phase 9 : jamais suffisant seul",
        "reservoir.K_global": "phase 1 : calibré sur la charge (13,9 → "
                              "8,8 W/m²K)",
        "reservoir.h_conv_int": "phase 2 : nécessaire pour la durée de "
                                "l'essai de décharge (36 min sans)",
        "reservoir.h_conv_ext": "phase 2 : idem",
        "reservoir.fuite_par_jour": "phase 11 : 0,5 %/j → −19 % "
                                    "d'électricité à 28 jours",
        "reservoir.coefficient_securite": "phase 10 : masse ∝ S",
        "reservoir.pression_service": "phase 10 : calibration de la "
                                      "résistance spécifique",
        "reservoir.resistance_specifique_equivalente": "phase 10 : masse "
                                                       "des bouteilles "
                                                       "retrouvée à 3 %",
        "compresseur.loi_rapport_etage3": "phase 8 : chaleur > 130 °C "
                                          "−8 %",
        "essai_decharge.temperature_paroi_initiale": "phase 2 : reproduit "
                                                     "le tableau 5",
        "cas_base.temperature_initiale_decharge": "phase 2 : −15 % "
                                                  "indépendant de T₀",
        "centre_urgence.facteur_jour": "phase 11 : 192 modules (229 à "
                                       "demande constante)",
        "centre_urgence.facteur_nuit": "idem",
        "meteo.amplitude_journaliere": "phase 11 : pas d'effet visible "
                                       "sur la chaleur restante",
    }
    for p, nom_an, s in lignes:
        val = (f"{p.valeur:g} {p.unite}" if isinstance(p.valeur, float)
               else (str(p.valeur)[:40] if p.valeur is not None
                     else f"{p.valeur_min:g}–{p.valeur_max:g} {p.unite}"))
        L.append(f"| `{p.id}` | {p.niveau_preuve} | {val} | "
                 f"{nom_an or 'non balayé'} | "
                 f"{'–' if s is None else f'{s:.2f}'} | "
                 f"{autres.get(p.id, '–')} |")
    L.append("\nLecture : le rendement mécanique du compresseur "
             "(calibration 69–74 %, loi linéaire supposée) est l'hypothèse "
             "qui pèse le plus sur le rendement ; viennent ensuite la "
             "température ambiante de l'essai (hypothèse 20 °C) et les "
             "efficacités des refroidisseurs. Les hypothèses de la phase 9 "
             "(sécheur, séparateur) ne touchent pas le rendement mais "
             "décident de l'eau et du givre ; celles du centre d'urgence "
             "décident du nombre de modules.\n")
    (SORTIE / "limites.md").write_text("\n".join(L), encoding="utf-8")


def _charger_module(chemin: Path, nom: str):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nom] = mod
    spec.loader.exec_module(mod)
    return mod


def ecrire_annexes(reg: Registre) -> None:
    ANNEXES.mkdir(parents=True, exist_ok=True)
    # --- A : registre --------------------------------------------------------
    L = ["# Annexe A : registre scientifique\n",
         "*Généré par `python rapports/synthese.py`. Le catalogue complet "
         "(catégories, équipements, usages, orphelins) est "
         "`docs/registre.md` ; l'état de chaque modèle est "
         "`docs/suivi-modeles.md`. Ici : les références, puis les "
         "paramètres réellement lus par les scénarios d'exemple et de "
         "base, par composant.*\n",
         "## A.1 Références\n",
         "| Identifiant | Auteurs | Année | Titre | Type | Accès | DOI ou "
         "URL |", "|---|---|---|---|---|---|---|"]
    for ref in reg.references.values():
        L.append(f"| `{ref.id}` | {ref.auteurs} | {ref.annee} | "
                 f"{ref.titre} | {ref.type} | {ref.acces[:60]} | "
                 f"{ref.doi_ou_url} |")
    L.append("\n## A.2 Paramètres lus par les scénarios\n")
    L.append("Paramètres cités par au moins un scénario (`registre:<id>`), "
             "groupés par composant, avec le niveau de preuve et le nombre "
             "de scénarios qui les lisent.\n")
    par_comp: dict[str, list] = {}
    for p in reg.parametres.values():
        if "scénarios :" in p.utilise_par:
            par_comp.setdefault(p.composant, []).append(p)
    for comp in sorted(par_comp):
        L.append(f"### {comp}\n")
        L.append("| Paramètre | Valeur | Unité | Niveau | Source | "
                 "Scénarios |")
        L.append("|---|---|---|---|---|---|")
        for p in par_comp[comp]:
            n = p.utilise_par.split(";")[0].count(".yaml")
            val = (f"{p.valeur:g}" if isinstance(p.valeur, float)
                   else (str(p.valeur)[:30] if p.valeur is not None
                         else f"{p.valeur_min:g}–{p.valeur_max:g}"))
            L.append(f"| `{p.id}` | {val} | {p.unite} | {p.niveau_preuve} "
                     f"| {p.source_id} ({p.localisation[:40]}) | {n} |")
        L.append("")
    (ANNEXES / "A-registre.md").write_text("\n".join(L), encoding="utf-8")
    # --- B : validation ------------------------------------------------------
    texte = TB_MD.read_text(encoding="utf-8")
    (ANNEXES / "B-validation.md").write_text(
        "# Annexe B : tableau de bord de validation\n\n*Copie mise en page "
        "de `rapports/validation/tableau_de_bord.md` (régénéré par "
        "`python validation/tableau_de_bord.py`). Les figures citées sont "
        "dans `rapports/validation/`.*\n\n"
        + texte.split("\n", 1)[1].lstrip("\n"), encoding="utf-8")
    # --- C : formules --------------------------------------------------------
    form = (RACINE / "docs" / "formules.md").read_text(encoding="utf-8")
    fiches = re.split(r"^## (F\d\d) : ", form, flags=re.M)
    L = ["# Annexe C : fiches de formules utilisées\n",
         "*Généré par `python rapports/synthese.py` depuis "
         "`docs/formules.md` (le catalogue complet, avec les « en bref », "
         "les hypothèses et les exemples à la main). Numéro, nom, niveau, "
         "source : sans recopier les fiches.*\n",
         "| Fiche | Nom | Niveau | Source |", "|---|---|---|---|"]
    for i in range(1, len(fiches) - 1, 2):
        num, corps = fiches[i], fiches[i + 1]
        nom = corps.split("\n", 1)[0].strip()
        niv = re.search(r"\*\*Niveau\.\*\*\s*(.*)", corps)
        src = re.search(r"\*\*Source\.\*\*\s*(.*)", corps)
        L.append(f"| {num} | {nom} | "
                 f"{(niv.group(1) if niv else '–')[:120]} | "
                 f"{(src.group(1) if src else '–')[:120]} |")
    (ANNEXES / "C-formules.md").write_text("\n".join(L) + "\n",
                                           encoding="utf-8")
    # --- D : reproductibilité ------------------------------------------------
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                                cwd=RACINE, capture_output=True, text=True,
                                timeout=10).stdout.strip() or "inconnu"
    except (OSError, subprocess.SubprocessError):
        commit = "inconnu"
    version = re.search(r'^version = "([^"]+)"',
                        (RACINE / "pyproject.toml").read_text(
                            encoding="utf-8"), re.M)
    deps = []
    for nom in ("CoolProp", "numpy", "scipy", "pandas", "matplotlib",
                "PyYAML", "pytest"):
        try:
            deps.append(f"{nom} {importlib.metadata.version(nom)}")
        except importlib.metadata.PackageNotFoundError:
            deps.append(f"{nom} (non installé)")
    durees = "non disponible (lancer `python generer_tout.py`)"
    jl = RAPPORTS / "generer_tout_run.log"
    if jl.exists():
        m = re.search(r"\| Étape \| Durée \| État \|.*?\n\nTotal : [^\n]*",
                      jl.read_text(encoding="utf-8", errors="replace"),
                      re.S)
        if m:
            durees = m.group(0)
    gt = _charger_module(RACINE / "generer_tout.py", "generer_tout_synth")
    verifs = gt.verifier_chiffres()
    ok = sum(1 for v in verifs if v.trouve)
    L = ["# Annexe D : reproductibilité\n",
         "*Généré par `python rapports/synthese.py`.*\n",
         "| Élément | Valeur |", "|---|---|",
         f"| Dépôt | https://github.com/e-lacroix/simulateur-caes, commit "
         f"`{commit}` (fichiers modifiés depuis : voir `git status`) |",
         f"| Version du paquet (`pyproject.toml`) | "
         f"{version.group(1) if version else '?'} |",
         f"| Python | {sys.version.split()[0]} |",
         f"| Dépendances | {', '.join(deps)} |",
         "| Tout régénérer | `python generer_tout.py` (14 étapes + "
         "`synthese` ; `--liste`, `--sans-longs`) |",
         "| Tests | `python -m pytest -q` (voir `CLAUDE.md` pour le nombre "
         "attendu ; intégration continue dans "
         "`.github/workflows/tests.yml`) |",
         f"| Vérification des chiffres cités | {ok}/{len(verifs)} retrouvés "
         f"(`python generer_tout.py --etapes verifier`) |",
         "| Licence | GPL-3.0-or-later (`LICENSE`, `CITATION.cff`) |",
         "", "## Durées du dernier passage complet\n", durees, ""]
    (ANNEXES / "D-reproductibilite.md").write_text("\n".join(L),
                                                  encoding="utf-8")


def ecrire_readme(figs: list[Figure]) -> None:
    L = ["# Synthèse des résultats : quel fichier répond à quoi\n",
         "*Généré par `python rapports/synthese.py` (étape `synthese` de "
         "`generer_tout.py`). Matériel d'analyse pour l'auteur : constats "
         "avec preuves, comparaisons, figures finales, écarts avec la "
         "littérature, limites, annexes. Aucun texte de rapport, "
         "d'affiche ni de présentation n'est rédigé ici.*\n",
         "| Besoin | Fichier |", "|---|---|",
         "| Les réponses chiffrées aux neuf questions du projet, avec "
         "preuve, confiance et limites | `constats.md` |",
         "| Architectures A à E, choix de modèle, littérature, autres "
         "technologies | `comparaisons.md` et "
         "`comparaisons_*.csv` |",
         f"| Les {len(figs)} figures finales (annexe et affiche), leurs "
         "données et leur fiche | `figures.md`, `figures/` |",
         "| Écarts de plus de 5 %, cas de base non expliqué, erreurs des "
         "publications, apports | `ecarts-litterature.md` |",
         "| Limites des données, des modèles, hypothèses qui pèsent | "
         "`limites.md` |",
         "| Registre, validation, formules, reproductibilité | "
         "`annexes/A-registre.md`, `B-validation.md`, `C-formules.md`, "
         "`D-reproductibilite.md` |",
         "", "Formats retenus (choix sobres, aucune exigence "
         "d'Expo-sciences fournie) : annexes en Markdown lisible en A4 "
         "(pas d'outil PDF installé, aucune dépendance ajoutée) ; figures "
         "PNG 300 dpi et SVG, version affiche lisible à 1,5 m ; aide reçue "
         "déclarée dans `README.md`.\n"]
    (SORTIE / "README.md").write_text("\n".join(L), encoding="utf-8")


def generer(simuler: bool = True, procs: int | None = None) -> list[Figure]:
    t0 = time.perf_counter()
    SORTIE.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    reg = Registre.charger()
    tb = lire_tableau_de_bord()
    figs: list[Figure] = []
    figs.append(figure_validation(tb))
    figs.append(figure_ecarts(tb))
    figs.append(figure_cascade_D())
    f, rend = figure_rendements()
    figs.append(f)
    f, transport = figure_transport()
    figs.append(f)
    temp = donnees_temperature(simuler, procs or max(
        1, (os.cpu_count() or 2) - 2))
    figs.append(figure_temperature(temp))
    f, _tor = figure_tornade()
    figs.append(f)
    f, sobol = figure_sobol()
    figs.append(f)
    f, pareto = figure_pareto()
    figs.append(f)
    f, incert = figure_incertitudes()
    figs.append(f)
    f, techno, viab = figure_technologies()
    figs.append(f)
    ecrire_figures_md(figs)
    ecrire_constats(tb, rend, transport, temp, sobol, pareto, techno,
                    viab, incert)
    ecrire_comparaisons(tb, rend, techno, viab, reg)
    ecrire_ecarts(tb)
    ecrire_limites(reg, sobol)
    ecrire_annexes(reg)
    ecrire_readme(figs)
    print(f"synthèse écrite dans {SORTIE} ({len(figs)} figures, "
          f"{time.perf_counter() - t0:.0f} s)")
    return figs


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--sans-simulation", action="store_true",
                   help="réutilise figures/effet_temperature.csv")
    p.add_argument("--procs", type=int, default=None)
    args = p.parse_args(argv)
    generer(not args.sans_simulation, args.procs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
