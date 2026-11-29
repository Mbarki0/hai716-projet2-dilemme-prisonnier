# HAI716 — Projet 2

Tournoi du dilemme du prisonnier itéré.

## Auteurs

Mohammed M'BARKI — journal : [journal_mbarki.md](journal_mbarki.md)
Mohamed MESTI — journal : [journal_mesti.md](journal_mesti.md)

## Objectif

Construire un moteur de tournoi permettant de faire s'affronter différentes
stratégies du dilemme du prisonnier itéré, puis étudier l'effet de nouvelles
stratégies et de modifications du protocole expérimental.

## Organisation du code

```
dilemme/
  jeu.py         matrice des gains et moteur d'une partie
  strategies.py  stratégies (interface reinitialiser / jouer)
  tournoi.py     tournoi tous contre tous, classement, affichage
  __main__.py    ligne de commande
tests/           tests unitaires
resultats/       sorties des tournois
```

Python 3.10+ , aucune dépendance externe.

## Exécution

Étape 1 — tournoi de base (5 parties de 200 tours, graine 42) :

```
python -m dilemme etape1
```

Étape 2 — tournoi avec GRIM et PAVLOV :

```
python -m dilemme etape2
```

Options générales : `--graine N`, `--parties N`, `--tours N`,
`--contre-soi` (chaque stratégie joue aussi contre son double) et
`--bruit P` (probabilité d'inverser chaque coup).

Étape 3 — bruit (chaque coup inversé avec une probabilité de 5 %) :

```
python -m dilemme etape1 --bruit 0.05
```

Comparaisons avec une confrontation contre son double :

```
python -m dilemme etape1 --contre-soi
python -m dilemme etape1 --bruit 0.05 --contre-soi
```

Étape 3 — horizon inconnu (durée moyenne de 200 tours) :

```
python -m dilemme etape2 --continuation 0.995
```

L'option `--continuation W` remplace la durée fixe par une probabilité `W`
de poursuivre la partie après chaque tour. Le classement est alors établi
sur la moyenne de points par tour.

## Tests

```
python -m unittest -v
```

---

# Partie 2 — Sujet B : le jeu du tee-shirt

Journaux : [partie_2/journal_mesti2.md](partie_2/journal_mesti2.md) (MESTI),
[partie_2/journal_mbarki2.md](partie_2/journal_mbarki2.md) (M'BARKI).

```
partie_2/
  moteur.py              population, paires, gains, mémoire ; règles du cours (MESTI)
  lancer_mesti.py        étape 1, têtus, voisinage (MESTI)
  graphiques_mesti.py    graphiques et captures de MESTI (nécessite matplotlib)
  regles_mbarki.py       nouvelles règles de l'étape 2 (M'BARKI)
  lancer_mbarki.py       nouvelles règles, mémoire, gains asymétriques (M'BARKI)
resultats/partie_2/      sorties des simulations
captures/partie_2/       graphiques et captures
```

Paramètres par défaut : 20 agents, graines 0 à 199, 500 tours au maximum,
mémoire de 10 rencontres, gains +2 si même couleur et −1 sinon. Toutes les
commandes se lancent depuis la racine du dépôt.

Étape 1 — jeu de base, deux règles du cours :

```
python -B -m partie_2.lancer_mesti base
python -B -m partie_2.lancer_mesti base --essais 2000
```

Étape 2 — nouvelles règles comparées aux règles du cours :

```
python -B -m partie_2.lancer_mbarki regles --moteur partie_2.moteur
```

Étape 3 — modifications :

```
python -B -m partie_2.lancer_mesti tetus
python -B -m partie_2.lancer_mesti voisinage
python -B -m partie_2.lancer_mbarki memoire --moteur partie_2.moteur
python -B -m partie_2.lancer_mbarki gains --moteur partie_2.moteur
```

La comparaison mémoire utilise 5, 10 et 30 rencontres avec la récompense
cumulée. Pour les gains asymétriques, chaque agent a une préférence fixe.
Un accord vaut 3 pour la couleur préférée et 2 pour l'autre. Un désaccord
vaut −1 pour les deux agents, comme dans le jeu de base. Les sorties
`etape2_regles.txt`, `etape3_memoire.txt` et `etape3_gains.txt` sont
archivées dans `resultats/partie_2/`.

Graphiques (installer `matplotlib` avec `python -m pip install matplotlib`
si nécessaire, puis lancer les commandes de MESTI et enregistrer les sorties dans
`resultats/partie_2/`) :

```
python -B -m partie_2.graphiques_mesti
```

Options de `lancer_mesti` : `--agents N` (pair), `--essais N`,
`--graine-debut N`, `--tours N`, `--memoire N`.

Tests :

```
python -B -m unittest -v tests.test_dilemme partie_2.test_moteur partie_2.test_mbarki partie_2.test_mesti
```
