"""Règles candidates utilisant la mémoire individuelle, de la plus ancienne à la plus récente."""


def copier_partenaire(memoire, couleur, rng):
    """Adopte la couleur observée lors de la dernière rencontre."""
    return memoire[-1][1] if len(memoire) else couleur


def tirage_pondere(memoire, couleur, rng):
    """Tire une couleur selon ses fréquences observées, avec maintien à égalité."""
    if not len(memoire):
        return couleur

    observations_identiques = sum(partenaire == couleur for _, partenaire, _ in memoire)
    if 2 * observations_identiques == len(memoire):
        return couleur

    # Tirer une rencontre uniformément revient à pondérer par les fréquences.
    indice = int(rng.random() * len(memoire))
    return memoire[indice][1]
