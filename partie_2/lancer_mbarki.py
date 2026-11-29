"""Lance les comparaisons avec un adaptateur pour le moteur commun."""

import argparse
from importlib import import_module

from .experiences_mbarki import (
    calculer_gains_asymetriques,
    comparer_gains,
    comparer_memoires,
    comparer_regles,
)
from .regles_mbarki import copier_partenaire, tirage_pondere


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experience", choices=("base", "regles", "memoire", "gains"))
    parser.add_argument("--moteur", required=True, help="module Python de l'adaptateur")
    parser.add_argument("--agents", type=int, default=20)
    parser.add_argument("--essais", type=int, default=200)
    parser.add_argument("--graine-debut", type=int, default=0)
    parser.add_argument("--tours", type=int, default=500)
    args = parser.parse_args(argv)

    if args.agents < 2 or args.agents % 2:
        parser.error("--agents doit être un entier pair supérieur ou égal à 2.")
    if args.essais < 1 or args.tours < 1 or args.graine_debut < 0:
        parser.error("Il faut au moins un essai, un tour et une graine de début positive ou nulle.")

    try:
        moteur = import_module(args.moteur)
    except ModuleNotFoundError as exc:
        parser.error(f"Module introuvable : {exc.name}. Vérifier le moteur et ses dépendances.")

    graines = range(args.graine_debut, args.graine_debut + args.essais)
    conditions = {"n_agents": args.agents, "graines": graines, "max_rounds": args.tours}
    if args.experience in ("base", "regles"):
        regles = {
            "Majorité simple": moteur.majorite_simple,
            "Récompense cumulée": moteur.recompense_cumulee,
        }
        if args.experience == "regles":
            regles["Copie du dernier partenaire"] = copier_partenaire
            regles["Tirage pondéré"] = tirage_pondere
        bilans = comparer_regles(moteur.simulate, regles, **conditions)
    elif args.experience == "memoire":
        bilans = comparer_memoires(
            moteur.simulate, moteur.recompense_cumulee, longueurs=(5, 10, 30), **conditions,
        )
        bilans = {f"{longueur} rencontres": bilan for longueur, bilan in bilans.items()}
    else:
        moitie = args.agents // 2
        preferences = ("rouge",) * moitie + ("bleu",) * moitie
        gains = moteur.preparer_gains_asymetriques(preferences, calculer_gains_asymetriques)
        bilans = comparer_gains(
            moteur.simulate, moteur.recompense_cumulee, gains_asymetriques=gains, **conditions,
        )

    print(
        f"{args.experience} | {args.agents} agents | graines {graines.start} à {graines.stop - 1}"
        f" | {args.tours} tours maximum"
    )
    for nom, bilan in bilans.items():
        duree = "aucune" if bilan.moyenne_tours is None else f"{bilan.moyenne_tours:.2f} tours"
        print(
            f"{nom} : {bilan.accords}/{bilan.essais} accords ({bilan.taux_accord:.1%})"
            f" | rouge {bilan.victoires_rouges} | bleu {bilan.victoires_bleues}"
            f" | durée moyenne des accords : {duree}"
        )


if __name__ == "__main__":
    main()
