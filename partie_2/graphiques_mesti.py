"""Graphiques et captures du journal de MESTI (nécessite matplotlib).

    python -B -m partie_2.graphiques_mesti

Écrit les images dans captures/partie_2/. Les captures des sorties sont faites
à partir des fichiers de resultats/partie_2/ : relancer d'abord lancer_mesti
(voir le README).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

from .lancer_mesti import CONDITIONS_TETUS, CONDITIONS_VOISINAGE, NOMS_REGLES, mesurer  # noqa: E402
from .moteur import REGLES_COURS, ROUGE, simulate  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "captures" / "partie_2"
RESULTATS = RACINE / "resultats" / "partie_2"

# Couleurs du jeu (rouge / bleu) et des deux règles.
C_ROUGE, C_BLEU = "#ec4647", "#257de0"
C_REGLES = {"majorite_simple": "#257de0", "recompense_cumulee": "#f47230"}
TEXTE, TEXTE_2, GRILLE = "#191919", "#666666", "#e5e5e5"

N, TOURS, GRAINES = 20, 500, range(200)

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRILLE, "axes.labelcolor": TEXTE_2,
    "xtick.color": TEXTE_2, "ytick.color": TEXTE_2, "axes.titlesize": 11,
    "axes.titlecolor": TEXTE, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRILLE, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False,
})


def trajectoires_etape1():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, (cle, regle) in zip(axes, REGLES_COURS.items()):
        for g in range(12):
            r = simulate(regle, N, g, TOURS)
            ax.plot(r.rouges_par_tour, lw=2, alpha=0.8,
                    color=C_ROUGE if r.winner == ROUGE else C_BLEU)
        ax.axhline(N / 2, color=TEXTE_2, lw=1, ls=":")
        ax.set_title(f"{NOMS_REGLES[cle]} (graines 0 à 11)")
        ax.set_xlabel("tour")
    axes[0].set_ylabel(f"agents en rouge (sur {N})")
    axes[1].plot([], [], color=C_ROUGE, lw=2, label="rouge l'emporte")
    axes[1].plot([], [], color=C_BLEU, lw=2, label="bleu l'emporte")
    axes[1].legend(loc="center right")
    fig.suptitle("Étape 1 : la couleur majoritaire au départ s'amplifie", color=TEXTE)
    fig.tight_layout()
    fig.savefig(SORTIE / "etape1_trajectoires.png", dpi=130)
    plt.close(fig)


def barres(ax, valeurs, etiquettes, titre, ylabel, pourcent=True):
    largeur = 0.38
    for k, (cle, vals) in enumerate(valeurs.items()):
        xs = [x + (k - 0.5) * (largeur + 0.02) for x in range(len(etiquettes))]
        ax.bar(xs, vals, width=largeur, color=C_REGLES[cle], label=NOMS_REGLES[cle])
        for x, v in zip(xs, vals):
            ax.text(x, v, f"{v:.3g}{' %' if pourcent else ''}".replace(".", ","), ha="center",
                    va="bottom", fontsize=8, color=TEXTE_2)
    ax.set_xticks(range(len(etiquettes)), etiquettes)
    ax.set_title(titre)
    ax.set_ylabel(ylabel)
    ax.grid(axis="x", visible=False)


def graphique_tetus():
    noms = list(CONDITIONS_TETUS)
    unanimite = {}
    for cle, regle in REGLES_COURS.items():
        unanimite[cle] = [
            100 * mesurer(regle, GRAINES, N, TOURS, tetus=t).accords / len(GRAINES)
            for t in CONDITIONS_TETUS.values()]
    fig, ax = plt.subplots(figsize=(9, 4))
    barres(ax, unanimite, [n.replace(" + ", "\n+ ") for n in noms],
           "Têtus : parties finies en unanimité (200 graines)", "% des parties")
    ax.set_ylim(0, 112)
    ax.legend(loc="center right")
    ax.text(4, 6, "unanimité\nimpossible", ha="center", fontsize=8, color=TEXTE_2)
    fig.tight_layout()
    fig.savefig(SORTIE / "etape3_tetus.png", dpi=130)
    plt.close(fig)


def graphique_voisinage():
    noms = list(CONDITIONS_VOISINAGE)
    taux, medianes = {}, {}
    for cle, regle in REGLES_COURS.items():
        bilans = [mesurer(regle, GRAINES, N, TOURS, voisinage=v)
                  for v in CONDITIONS_VOISINAGE.values()]
        taux[cle] = [100 * b.accords / b.essais for b in bilans]
        medianes[cle] = [sorted(b.durees)[len(b.durees) // 2] for b in bilans]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    barres(axes[0], taux, noms, "Accord avant 500 tours", "% des parties")
    axes[0].set_ylim(0, 112)
    barres(axes[1], medianes, noms, "Durée médiane des accords", "tours", pourcent=False)
    axes[1].legend(loc="upper left")
    fig.suptitle("Voisinage : moins de mélange, accord plus lent et moins sûr", color=TEXTE)
    fig.tight_layout()
    fig.savefig(SORTIE / "etape3_voisinage.png", dpi=130)
    plt.close(fig)


def espace_temps_anneau(graine: int = 0, tours: int = 300):
    """Couleur de chaque agent de l'anneau à chaque tour.

    Le moteur est rejouable : simuler jusqu'au tour t avec la même graine
    redonne exactement la même partie, coupée au tour t.
    """
    regle = REGLES_COURS["majorite_simple"]
    lignes = [[c == ROUGE for c in simulate(regle, N, graine, t, voisinage="anneau",
                                             jusqu_au_bout=True).couleurs_finales]
              for t in range(tours + 1)]
    accord = simulate(regle, N, graine, tours, voisinage="anneau").rounds
    fig, ax = plt.subplots(figsize=(5, 6))
    ax.imshow(lignes, aspect="auto", interpolation="nearest",
              cmap=ListedColormap([C_BLEU, C_ROUGE]))
    ax.grid(False)
    ax.set_xlabel("position de l'agent sur l'anneau")
    ax.set_ylabel("tour")
    ax.set_xticks(range(0, N, 2))
    ax.set_title(f"Anneau, majorité simple, graine {graine} : des blocs\n"
                 f"se forment, les frontières bougent, accord au tour {accord}")
    fig.tight_layout()
    fig.savefig(SORTIE / "etape3_anneau_espace_temps.png", dpi=130)
    plt.close(fig)


def capture_sortie(nom: str):
    texte = (RESULTATS / f"{nom}.txt").read_text(encoding="utf-8").rstrip()
    lignes = texte.splitlines()
    largeur = max(len(l) for l in lignes)
    fig = plt.figure(figsize=(0.075 * largeur + 0.4, 0.19 * len(lignes) + 0.4))
    fig.text(0.01, 0.98, texte, family="monospace", fontsize=8.5, va="top", color=TEXTE)
    fig.savefig(SORTIE / f"sortie_{nom}.png", dpi=130, facecolor="white",
                bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def main() -> None:
    SORTIE.mkdir(parents=True, exist_ok=True)
    trajectoires_etape1()
    graphique_tetus()
    graphique_voisinage()
    espace_temps_anneau()
    for nom in ("etape1_base", "etape3_tetus", "etape3_voisinage"):
        if (RESULTATS / f"{nom}.txt").exists():
            capture_sortie(nom)
    print(f"images écrites dans {SORTIE}")


if __name__ == "__main__":
    main()
