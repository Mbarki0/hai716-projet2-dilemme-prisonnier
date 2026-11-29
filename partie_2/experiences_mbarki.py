"""Protocole de comparaison pour le jeu du tee-shirt."""

from .mesures_mbarki import mesurer


def comparer_regles(simulate, regles, *, n_agents, graines, max_rounds, **options):
    """Compare les règles nommées sur les mêmes graines et paramètres."""
    graines = tuple(graines)
    return {
        nom: mesurer(
            simulate, regle, n_agents=n_agents, graines=graines,
            max_rounds=max_rounds, **options,
        )
        for nom, regle in regles.items()
    }


def comparer_memoires(simulate, regle, *, longueurs, n_agents, graines, max_rounds):
    """Fait varier seulement la longueur de mémoire pour une règle donnée."""
    graines = tuple(graines)
    return {
        longueur: mesurer(
            simulate, regle, n_agents=n_agents, graines=graines,
            max_rounds=max_rounds, memory_len=longueur,
        )
        for longueur in longueurs
    }


def calculer_gains_asymetriques(couleur_a, couleur_b, preference_a, preference_b):
    """Renvoie les gains individuels de deux partenaires aux préférences fixes."""
    if couleur_a != couleur_b:
        return 0, 0

    gain_a = 3 if couleur_a == preference_a else 2
    gain_b = 3 if couleur_b == preference_b else 2
    return gain_a, gain_b


def comparer_gains(simulate, regle, *, gains_asymetriques, n_agents, graines,
                   max_rounds, memory_len=None):
    """Compare les gains de base et les gains asymétriques via l'option payoffs."""
    graines = tuple(graines)
    memoire = {} if memory_len is None else {"memory_len": memory_len}
    return {
        nom: mesurer(
            simulate, regle, n_agents=n_agents, graines=graines,
            max_rounds=max_rounds, **memoire, **options,
        )
        for nom, options in (
            ("symetriques", {}),
            ("asymetriques", {"payoffs": gains_asymetriques}),
        )
    }
