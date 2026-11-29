"""Mesures comparatives à partir de l'interface simulate du jeu."""

from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class Bilan:
    essais: int
    victoires_rouges: int
    victoires_bleues: int
    moyenne_tours: float | None

    @property
    def accords(self) -> int:
        return self.victoires_rouges + self.victoires_bleues

    @property
    def taux_accord(self) -> float:
        return self.accords / self.essais


def mesurer(simulate, rule, *, n_agents, graines, max_rounds, **options) -> Bilan:
    """Relance une règle sur les graines fournies avec les mêmes paramètres."""
    victoires = {"rouge": 0, "bleu": 0}
    durees = []
    essais = 0

    for graine in graines:
        resultat = simulate(rule, n_agents, graine, max_rounds, **options)
        essais += 1
        if resultat.converged:
            if resultat.rounds is None or resultat.winner not in victoires:
                raise ValueError("Un accord doit avoir un tour et une couleur gagnante.")
            victoires[resultat.winner] += 1
            durees.append(resultat.rounds)

    if essais == 0:
        raise ValueError("Il faut au moins une graine pour mesurer une règle.")

    return Bilan(
        essais=essais,
        victoires_rouges=victoires["rouge"],
        victoires_bleues=victoires["bleu"],
        moyenne_tours=mean(durees) if durees else None,
    )
