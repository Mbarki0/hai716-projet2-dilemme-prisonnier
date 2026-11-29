"""Expériences de MESTI : jeu de base (étape 1), têtus et voisinage (étape 3).

    python -B -m partie_2.lancer_mesti base
    python -B -m partie_2.lancer_mesti tetus
    python -B -m partie_2.lancer_mesti voisinage

Par défaut : 20 agents, graines 0 à 199, 500 tours au maximum, mémoire de
10 rencontres, barème +2 / -1. Les deux règles du cours sont lancées sur les
mêmes graines, donc sur les mêmes couleurs de départ et les mêmes tirages de
paires.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from statistics import mean, median

from .moteur import (BLEU, MEMOIRE_REFERENCE, ROUGE, REGLES_COURS,
                     dimensions_grille, simulate)

NOMS_REGLES = {
    "majorite_simple": "Majorité simple",
    "recompense_cumulee": "Récompense cumulée",
}

# Têtus : une petite part de la population (5 %, 10 %, 20 % de 20 agents),
# tous rouges, puis le cas de têtus opposés.
CONDITIONS_TETUS = {
    "aucun têtu": None,
    "1 têtu rouge": {ROUGE: 1},
    "2 têtus rouges": {ROUGE: 2},
    "4 têtus rouges": {ROUGE: 4},
    "2 rouges + 2 bleus": {ROUGE: 2, BLEU: 2},
}

CONDITIONS_VOISINAGE = {
    "mélange (base)": None,
    "grille torique": "grille",
    "anneau": "anneau",
}


@dataclass
class Bilan:
    essais: int
    rouges: int
    bleus: int
    durees: list[int]
    accords_libres: int
    libres_rouges: int
    durees_libres: list[int]
    inactifs_moyens: float
    majorite_initiale_gagne: int
    accords_sans_egalite: int

    @property
    def accords(self) -> int:
        return self.rouges + self.bleus


def mesurer(regle, graines, n_agents, max_rounds, **options) -> Bilan:
    resultats = [simulate(regle, n_agents, g, max_rounds, **options) for g in graines]
    accords = [r for r in resultats if r.converged]
    libres = [r for r in resultats if r.accord_libres is not None]
    inactifs = [x for r in resultats for x in r.inactifs_par_tour]

    # Étape 1 : la couleur gagnante est-elle celle qui était majoritaire au
    # départ ? Les départs à égalité (10 contre 10) sont mis à part.
    sans_egalite = [r for r in accords if 2 * r.rouges_par_tour[0] != n_agents]
    majorite_gagne = sum(
        (r.rouges_par_tour[0] * 2 > n_agents) == (r.winner == ROUGE)
        for r in sans_egalite)

    return Bilan(
        essais=len(resultats),
        rouges=sum(r.winner == ROUGE for r in accords),
        bleus=sum(r.winner == BLEU for r in accords),
        durees=[r.rounds for r in accords],
        accords_libres=len(libres),
        libres_rouges=sum(r.couleur_libres == ROUGE for r in libres),
        durees_libres=[r.accord_libres for r in libres],
        inactifs_moyens=mean(inactifs) if inactifs else 0.0,
        majorite_initiale_gagne=majorite_gagne,
        accords_sans_egalite=len(sans_egalite),
    )


def _duree(durees: list[int]) -> str:
    if not durees:
        return "aucune"
    return f"moyenne {mean(durees):.1f}, médiane {median(durees):g}, max {max(durees)}"


def ligne_accords(nom: str, b: Bilan) -> str:
    return (f"{nom} : {b.accords}/{b.essais} accords ({b.accords / b.essais:.1%})"
            f" | rouge {b.rouges} | bleu {b.bleus} | durée : {_duree(b.durees)}")


def lancer_base(args, graines) -> list[str]:
    lignes = []
    for cle, regle in REGLES_COURS.items():
        b = mesurer(regle, graines, args.agents, args.tours, memory_len=args.memoire)
        lignes.append(ligne_accords(NOMS_REGLES[cle], b))
        lignes.append(
            f"    couleur majoritaire au départ gagnante : "
            f"{b.majorite_initiale_gagne}/{b.accords_sans_egalite} accords"
            f" (départs à égalité exclus : {b.accords - b.accords_sans_egalite})")
        # Accord durable : on prolonge chaque partie jusqu'à max_rounds.
        prolonges = [simulate(regle, args.agents, g, args.tours,
                              memory_len=args.memoire, jusqu_au_bout=True)
                     for g in graines]
        durables = sum(r.converged and r.unanime_a_la_fin for r in prolonges)
        lignes.append(f"    accord toujours présent au tour {args.tours} : "
                      f"{durables}/{sum(r.converged for r in prolonges)} accords")
    return lignes


def lancer_tetus(args, graines) -> list[str]:
    lignes = []
    for cle, regle in REGLES_COURS.items():
        lignes.append(f"--- {NOMS_REGLES[cle]}")
        for nom, tetus in CONDITIONS_TETUS.items():
            b = mesurer(regle, graines, args.agents, args.tours,
                        memory_len=args.memoire, tetus=tetus)
            lignes.append(ligne_accords(nom, b))
            if tetus:
                lignes.append(
                    f"    accord des non-têtus : {b.accords_libres}/{b.essais}"
                    f" | rouge {b.libres_rouges}"
                    f" | bleu {b.accords_libres - b.libres_rouges}"
                    f" | durée : {_duree(b.durees_libres)}")
    return lignes


def lancer_voisinage(args, graines) -> list[str]:
    lignes = [f"grille : {'x'.join(map(str, dimensions_grille(args.agents)))}, "
              f"bords reliés (tore), 4 voisins ; anneau : 2 voisins"]
    for cle, regle in REGLES_COURS.items():
        lignes.append(f"--- {NOMS_REGLES[cle]}")
        for nom, voisinage in CONDITIONS_VOISINAGE.items():
            b = mesurer(regle, graines, args.agents, args.tours,
                        memory_len=args.memoire, voisinage=voisinage)
            lignes.append(ligne_accords(nom, b))
            lignes.append(f"    agents sans partenaire par tour : {b.inactifs_moyens:.2f}"
                          f" sur {args.agents}")
    return lignes


EXPERIENCES = {"base": lancer_base, "tetus": lancer_tetus, "voisinage": lancer_voisinage}


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("experience", choices=sorted(EXPERIENCES))
    p.add_argument("--agents", type=int, default=20)
    p.add_argument("--essais", type=int, default=200)
    p.add_argument("--graine-debut", type=int, default=0)
    p.add_argument("--tours", type=int, default=500)
    p.add_argument("--memoire", type=int, default=MEMOIRE_REFERENCE)
    args = p.parse_args(argv)
    if args.agents < 4 or args.agents % 2:
        p.error("--agents doit être pair et au moins égal à 4")
    if args.essais < 1 or args.tours < 1 or args.memoire < 1 or args.graine_debut < 0:
        p.error("essais, tours et mémoire doivent valoir au moins 1, la graine au moins 0")

    graines = range(args.graine_debut, args.graine_debut + args.essais)
    print(f"{args.experience} | {args.agents} agents | graines {graines.start} à "
          f"{graines.stop - 1} | {args.tours} tours maximum | mémoire {args.memoire}")
    for ligne in EXPERIENCES[args.experience](args, graines):
        print(ligne)


if __name__ == "__main__":
    main()
