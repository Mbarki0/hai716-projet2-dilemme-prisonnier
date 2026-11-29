"""Moteur commun du jeu du tee-shirt (partie 2, sujet B).

Une seule population. À chaque tour, les agents sont répartis en paires.
Chaque agent voit la couleur actuelle de son partenaire, reçoit son gain et
retient la rencontre dans sa propre mémoire. Toutes les décisions sont
ensuite calculées à partir des couleurs de ce même tour, puis appliquées
ensemble (mise à jour simultanée).

Contrat partagé avec les modules de M'BARKI :

    simulate(rule, n_agents, seed, max_rounds, **options)
        -> ResultatSimulation (converged, rounds, winner, ...)

    rule(memoire, couleur_actuelle, rng) -> couleur suivante

    memoire : tuple de (ma_couleur, couleur_du_partenaire, mon_gain),
              de la rencontre la plus ancienne à la plus récente.

Une règle ne reçoit que sa mémoire, sa couleur et son générateur. Elle ne
voit jamais la mémoire d'un autre agent ni la proportion globale de rouge.
Seul le simulateur compte les couleurs, pour constater l'unanimité.
"""

from __future__ import annotations

import argparse
import random
from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Mapping, Sequence

ROUGE, BLEU = "rouge", "bleu"
COULEURS = (ROUGE, BLEU)

Rencontre = tuple[str, str, float]
Regle = Callable[[Sequence[Rencontre], str, random.Random], str]

# Le CM5 ne fixe pas la longueur de mémoire : choix de travail.
MEMOIRE_REFERENCE = 10

# Le CM5 dit seulement « on gagne si la couleur est la même ». Barème retenu
# par le binôme : +2 chacun si les couleurs sont assorties, -1 sinon.
# Un désaccord à 0 fige la récompense cumulée, et un désaccord à -2
# (l'opposé de l'accord) la rend identique à la majorité simple : voir
# recompense_cumulee.
GAIN_ACCORD, GAIN_DESACCORD = 2, -1
GAINS_BASE: dict[tuple[str, str], tuple[float, float]] = {
    (ROUGE, ROUGE): (GAIN_ACCORD, GAIN_ACCORD),
    (BLEU, BLEU): (GAIN_ACCORD, GAIN_ACCORD),
    (ROUGE, BLEU): (GAIN_DESACCORD, GAIN_DESACCORD),
    (BLEU, ROUGE): (GAIN_DESACCORD, GAIN_DESACCORD),
}


def autre(couleur: str) -> str:
    return BLEU if couleur == ROUGE else ROUGE


# --- Règles du cours --------------------------------------------------------

def majorite_simple(memoire: Sequence[Rencontre], couleur_actuelle: str,
                    rng: random.Random) -> str:
    """Adopte la couleur la plus fréquente chez les partenaires mémorisés.

    En cas d'égalité ou de mémoire vide, l'agent garde sa couleur.
    """
    rouges = sum(1 for _, partenaire, _ in memoire if partenaire == ROUGE)
    bleus = len(memoire) - rouges
    if rouges > bleus:
        return ROUGE
    if bleus > rouges:
        return BLEU
    return couleur_actuelle


def recompense_cumulee(memoire: Sequence[Rencontre], couleur_actuelle: str,
                       rng: random.Random) -> str:
    """Plus forte récompense cumulée (Shoham et Tennenholtz).

    L'agent additionne, sur sa mémoire, les gains qu'il a obtenus en portant
    chaque couleur. Il change seulement si l'autre couleur a rapporté
    strictement plus que la couleur actuelle. Sinon, il la garde.

    Deux propriétés dépendent du barème (accord a, désaccord d) :

    - si d >= 0, un agent qui n'a porté qu'une couleur a au moins 0 pour
      elle, et 0 pour l'autre, jamais portée : il ne change pas. Au départ,
      chacun n'a porté que sa couleur initiale, donc personne ne bouge ;
    - si d = -a, total(bleu) - total(rouge) vaut a fois
      (partenaires bleus - partenaires rouges) : la règle prend exactement
      les mêmes décisions que majorite_simple.

    Pour que les deux règles diffèrent, il faut donc d < 0 et d != -a.
    """
    totaux = {ROUGE: 0.0, BLEU: 0.0}
    for ma_couleur, _, gain in memoire:
        totaux[ma_couleur] += gain
    alternative = autre(couleur_actuelle)
    if totaux[alternative] > totaux[couleur_actuelle]:
        return alternative
    return couleur_actuelle


REGLES_COURS: dict[str, Regle] = {
    "majorite_simple": majorite_simple,
    "recompense_cumulee": recompense_cumulee,
}


# --- Simulation -------------------------------------------------------------

@dataclass
class ResultatSimulation:
    """Résultat d'une simulation.

    `rounds` est le tour du premier accord (0 si la population est unanime
    au départ). Sans accord, `converged` vaut False, `winner` vaut None et
    `rounds` vaut le nombre de tours joués.
    """

    converged: bool
    rounds: int
    winner: str | None
    couleurs_finales: list[str]
    rouges_par_tour: list[int]          # indice 0 : départ
    gains_totaux: list[float]           # gain cumulé de chaque agent
    tetus: frozenset[int] = frozenset()
    # Premier tour où tous les agents non têtus portent la même couleur.
    # Sans têtus, identique à `rounds` en cas d'accord.
    accord_libres: int | None = None
    couleur_libres: str | None = None
    unanime_a_la_fin: bool = False
    # Nombre d'agents sans partenaire à chaque tour (toujours 0 sans voisinage).
    inactifs_par_tour: list[int] = field(default_factory=list)


def _calculateur_gains(payoffs):
    """Ramène `payoffs` à une fonction (i, j, couleur_i, couleur_j) -> gains.

    - None : GAINS_BASE ;
    - un dictionnaire {(couleur_i, couleur_j): (gain_i, gain_j)} ;
    - une fonction (i, j, couleur_i, couleur_j) -> (gain_i, gain_j), où i et
      j sont les identifiants stables des agents. C'est la forme à utiliser
      pour des préférences individuelles (gains asymétriques).
    """
    if payoffs is None:
        payoffs = GAINS_BASE
    if isinstance(payoffs, Mapping):
        table = payoffs
        return lambda i, j, ci, cj: table[(ci, cj)]
    if callable(payoffs):
        return payoffs
    raise TypeError("payoffs doit être None, un dictionnaire ou une fonction")


def preparer_gains_asymetriques(preferences: Sequence[str], calculer_gains):
    """Lie une préférence à chaque identifiant d'agent, pour `payoffs`.

    `preferences[i]` est la couleur préférée de l'agent i.
    `calculer_gains(couleur_a, couleur_b, preference_a, preference_b)`
    renvoie les deux gains. Le résultat se passe à simulate(..., payoffs=...).
    """
    prefs = tuple(preferences)
    inconnues = set(prefs) - set(COULEURS)
    if inconnues:
        raise ValueError(f"préférence inconnue : {inconnues}")

    def gains(i, j, couleur_i, couleur_j):
        if i >= len(prefs) or j >= len(prefs):
            raise ValueError("il faut une préférence par agent")
        return calculer_gains(couleur_i, couleur_j, prefs[i], prefs[j])

    return gains


def _ids_tetus(tetus, n_agents: int) -> dict[int, str]:
    """{ROUGE: k, BLEU: k'} -> les k premiers agents têtus rouges, les k'
    suivants têtus bleus. Les appariements étant aléatoires, la position des
    têtus dans la numérotation n'a pas d'effet en mode mélangé."""
    if not tetus:
        return {}
    inconnues = set(tetus) - set(COULEURS)
    if inconnues:
        raise ValueError(f"couleur de têtus inconnue : {inconnues}")
    ids: dict[int, str] = {}
    for couleur in COULEURS:
        k = tetus.get(couleur, 0)
        if k < 0:
            raise ValueError("le nombre de têtus doit être positif")
        for _ in range(k):
            ids[len(ids)] = couleur
    if len(ids) > n_agents:
        raise ValueError("plus de têtus que d'agents")
    return ids


def dimensions_grille(n_agents: int) -> tuple[int, int]:
    """Grille la plus carrée possible : 20 agents -> 4 x 5."""
    lignes = max(d for d in range(1, int(n_agents ** 0.5) + 1) if n_agents % d == 0)
    return lignes, n_agents // lignes


def voisins(n_agents: int, voisinage: str) -> list[list[int]]:
    """Liste des voisins de chaque agent.

    - "grille" : grille torique (les bords se rejoignent), 4 voisins
      (haut, bas, gauche, droite) ; 20 agents donnent une grille 4 x 5 ;
    - "anneau" : réseau en cercle, 2 voisins (gauche, droite).
    """
    if voisinage == "anneau":
        return [sorted({(i - 1) % n_agents, (i + 1) % n_agents} - {i})
                for i in range(n_agents)]
    if voisinage == "grille":
        lignes, colonnes = dimensions_grille(n_agents)
        resultat = []
        for i in range(n_agents):
            l, c = divmod(i, colonnes)
            autour = {((l - 1) % lignes) * colonnes + c,
                      ((l + 1) % lignes) * colonnes + c,
                      l * colonnes + (c - 1) % colonnes,
                      l * colonnes + (c + 1) % colonnes}
            resultat.append(sorted(autour - {i}))
        return resultat
    raise ValueError(f"voisinage inconnu : {voisinage!r}")


def _paires(n_agents: int, rng: random.Random, voisins_de=None):
    """Paires d'un tour.

    Sans voisinage : paires tirées au hasard dans toute la population.
    Avec voisinage (énoncé) : les agents sont pris dans un ordre aléatoire ;
    chacun encore seul est apparié à un voisin libre tiré au hasard. Un agent
    sans voisin libre ne joue pas ce tour.
    """
    ordre = list(range(n_agents))
    rng.shuffle(ordre)
    if voisins_de is None:
        return [(ordre[k], ordre[k + 1]) for k in range(0, n_agents, 2)]
    pris = [False] * n_agents
    paires = []
    for i in ordre:
        if pris[i]:
            continue
        libres = [v for v in voisins_de[i] if not pris[v]]
        if libres:
            j = rng.choice(libres)
            pris[i] = pris[j] = True
            paires.append((i, j))
    return paires


def _unanime(couleurs, ids) -> str | None:
    vues = {couleurs[i] for i in ids}
    return vues.pop() if len(vues) == 1 else None


def simulate(rule: Regle, n_agents: int, seed: int, max_rounds: int, *,
             memory_len: int | None = MEMOIRE_REFERENCE,
             payoffs=None,
             tetus: Mapping[str, int] | None = None,
             voisinage: str | None = None,
             jusqu_au_bout: bool = False) -> ResultatSimulation:
    """Simule une population de `n_agents` jusqu'à l'unanimité ou `max_rounds`.

    Options :
      memory_len   : nombre de rencontres retenues (None : mémoire illimitée).
      payoffs      : barème, voir _calculateur_gains.
      tetus        : {ROUGE: k, BLEU: k'}, agents qui ne changent jamais.
      voisinage    : None (paires tirées dans toute la population), "grille"
                     ou "anneau" (voir voisins et _paires).
      jusqu_au_bout: continue après le premier accord jusqu'à max_rounds pour
                     étudier sa stabilité (voir unanime_a_la_fin).

    Aléa : trois sources indépendantes dérivées de `seed`, pour les couleurs
    initiales, les appariements et les décisions de chaque agent. Deux règles
    lancées avec la même graine ont donc les mêmes couleurs de départ et la
    même suite d'appariements.
    """
    if n_agents < 2 or n_agents % 2:
        raise ValueError("il faut un nombre pair d'agents, au moins 2")
    if max_rounds < 0:
        raise ValueError("max_rounds doit être positif ou nul")
    if memory_len is not None and memory_len < 1:
        raise ValueError("memory_len doit valoir au moins 1, ou None")

    gains_de = _calculateur_gains(payoffs)
    tetus_ids = _ids_tetus(tetus, n_agents)
    libres = [i for i in range(n_agents) if i not in tetus_ids]
    tous = range(n_agents)
    voisins_de = None if voisinage is None else voisins(n_agents, voisinage)

    rng_init = random.Random(f"{seed}/couleurs")
    rng_paires = random.Random(f"{seed}/paires")
    rngs = [random.Random(f"{seed}/agent/{i}") for i in tous]

    # Tirage pour tous les agents, têtus compris : ajouter des têtus ne
    # change pas les couleurs de départ des autres.
    couleurs = [rng_init.choice(COULEURS) for _ in tous]
    for i, couleur in tetus_ids.items():
        couleurs[i] = couleur
    memoires = [deque(maxlen=memory_len) for _ in tous]
    gains_totaux = [0.0] * n_agents
    rouges_par_tour = [couleurs.count(ROUGE)]
    inactifs_par_tour: list[int] = []

    premier_accord: int | None = None
    gagnant: str | None = None
    accord_libres: int | None = None
    couleur_libres: str | None = None

    def constater(t: int) -> None:
        nonlocal premier_accord, gagnant, accord_libres, couleur_libres
        if premier_accord is None:
            gagnant = _unanime(couleurs, tous)
            if gagnant is not None:
                premier_accord = t
        if accord_libres is None and libres:
            couleur_libres = _unanime(couleurs, libres)
            if couleur_libres is not None:
                accord_libres = t

    constater(0)
    t = 0
    while t < max_rounds and (premier_accord is None or jusqu_au_bout):
        t += 1
        # 1. Rencontres : gains et mémoires, à partir des couleurs du tour.
        actifs = [False] * n_agents
        for i, j in _paires(n_agents, rng_paires, voisins_de):
            actifs[i] = actifs[j] = True
            ci, cj = couleurs[i], couleurs[j]
            gi, gj = gains_de(i, j, ci, cj)
            memoires[i].append((ci, cj, gi))
            memoires[j].append((cj, ci, gj))
            gains_totaux[i] += gi
            gains_totaux[j] += gj
        inactifs_par_tour.append(n_agents - sum(actifs))
        # 2. Décisions simultanées, appliquées ensemble. Un agent qui n'a
        # pas joué n'a rien observé de nouveau : il garde sa couleur.
        nouvelles = list(couleurs)
        for i in libres:
            if not actifs[i]:
                continue
            choix = rule(tuple(memoires[i]), couleurs[i], rngs[i])
            if choix not in COULEURS:
                raise ValueError(f"couleur invalide renvoyée par la règle : {choix!r}")
            nouvelles[i] = choix
        couleurs = nouvelles
        rouges_par_tour.append(couleurs.count(ROUGE))
        constater(t)

    converged = premier_accord is not None
    return ResultatSimulation(
        converged=converged,
        rounds=premier_accord if converged else t,
        winner=gagnant if converged else None,
        couleurs_finales=couleurs,
        rouges_par_tour=rouges_par_tour,
        gains_totaux=gains_totaux,
        tetus=frozenset(tetus_ids),
        accord_libres=accord_libres,
        couleur_libres=couleur_libres if accord_libres is not None else None,
        unanime_a_la_fin=_unanime(couleurs, tous) is not None,
        inactifs_par_tour=inactifs_par_tour,
    )


# --- Vérification rapide en ligne de commande -------------------------------

def main() -> None:
    p = argparse.ArgumentParser(
        description="Essais rapides du moteur avec les deux règles du cours")
    p.add_argument("--agents", type=int, default=4)
    p.add_argument("--essais", type=int, default=3, help="graines 0 à N-1")
    p.add_argument("--tours", type=int, default=10)
    p.add_argument("--memoire", type=int, default=MEMOIRE_REFERENCE)
    args = p.parse_args()

    for nom, regle in REGLES_COURS.items():
        print(f"== {nom}")
        for graine in range(args.essais):
            r = simulate(regle, args.agents, graine, args.tours,
                         memory_len=args.memoire)
            etat = (f"accord {r.winner} au tour {r.rounds}" if r.converged
                    else f"pas d'accord en {r.rounds} tours")
            print(f"  graine {graine} : {etat} ; rouges par tour {r.rouges_par_tour}")


if __name__ == "__main__":
    main()
