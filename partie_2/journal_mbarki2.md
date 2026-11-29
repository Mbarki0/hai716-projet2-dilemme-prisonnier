# Journal de bord — Projet 2, partie 2

**Mohammed M’BARKI — Sujet B : le jeu du tee-shirt**

## 1. Répartition et protocole

MESTI prend le moteur commun et les règles du cours, puis les variantes
« têtus » et « voisinage ». Ma partie porte sur les règles supplémentaires,
les comparaisons sur plusieurs graines, la mémoire et les gains asymétriques.

Une partie simule une seule population. Au départ, chaque agent choisit une
couleur au hasard. À chaque tour, de nouvelles paires sont formées. Un agent
observe la couleur de son partenaire et garde l'historique de ses propres
rencontres. Tous les agents décident à partir des observations du même tour.
Le simulateur relève l'unanimité à des fins de mesure.

Le moteur de MESTI utilise 20 agents (10 paires), 200 graines de 0 à 199,
500 tours au maximum et une mémoire de référence de 10 rencontres. Le
barème de base donne +2 à chacun en cas d'accord et −1 en cas de désaccord.
Les comparaisons utilisent les mêmes graines. Les tirages des couleurs
initiales, des paires et des décisions des agents ont des générateurs
séparés. Un échec reste dans le calcul du taux d'accord. La durée moyenne
porte sur les parties qui ont atteint l'unanimité, y compris au tour zéro
si toutes les couleurs étaient déjà identiques.

Les 20 agents permettent de former des paires complètes. Les 200 graines
donnent plusieurs configurations de départ à comparer. La mémoire de 10
rencontres sert de référence entre la fenêtre courte de 5 et celle de 30.
La limite de 500 tours borne les essais, notamment ceux qui n'atteignent
jamais l'unanimité avec la règle de copie.

Le [jeu de base](journal_mesti2.md#3-étape-1--le-jeu-de-base) est détaillé
par MESTI, avec les résultats sur 200 et 2 000 graines. Ces résultats servent
de référence à la comparaison des nouvelles règles ci-dessous.

## 2. Étape 2 — nouvelles règles

| Règle | Fonctionnement et origine | Comportement attendu |
|---|---|---|
| Copier le dernier partenaire | Règle d'imitation directe proposée comme point de comparaison. L'agent reprend la dernière couleur qu'il a vue. | En appariement par paires et avec mise à jour simultanée, un duo mixte échange ses couleurs. Le nombre de rouges reste donc constant. |
| Tirage pondéré | Variante probabiliste proposée à partir des fréquences observées par chaque agent. Par exemple, deux observations rouges sur trois donnent une probabilité de rouge de deux tiers. | Un agent peut adopter une couleur minoritaire dans sa mémoire, ce qui permet des trajectoires différentes de la majorité simple. Si les fréquences sont à égalité ou si la mémoire est vide, il garde sa couleur. |

Ces propositions sont distinctes des quatre règles du CM5 recensées dans
les échanges avec MESTI : majorité simple, majorité par types, communication
sur succès et plus forte récompense cumulée (diapositive 49).

Commande : `python -B -m partie_2.lancer_mbarki regles --moteur partie_2.moteur`.

| Règle | Accords sur 200 | Rouge / bleu | Tours moyens parmi les accords |
|---|---:|---:|---:|
| Majorité simple | 200 | 114 / 86 | 13,78 |
| Récompense cumulée | 200 | 110 / 90 | 16,84 |
| Copie du dernier partenaire | 0 | 0 / 0 | — |
| Tirage pondéré | 189 | 99 / 90 | 165,15 |

La copie confirme ce qu'on peut déduire à la main : un duo mixte échange
ses couleurs et le nombre global de rouges ne change jamais. Aucune de
ces 200 populations ne partait déjà unanime. Le tirage pondéré permet
à un agent de suivre une couleur minoritaire dans sa mémoire. Cela peut
freiner l'amplification de la couleur la plus fréquente, ce qui est
cohérent avec son temps moyen plus élevé et ses 11 échecs avant le tour
500. Sur ces essais, la majorité simple est la plus rapide et partage le
meilleur taux d'accord avec la récompense cumulée.

[Sortie archivée](../resultats/partie_2/etape2_regles.txt)

![Sortie du programme mise en image, comparaison des règles](../captures/partie_2/lecture_etape2_regles.png)

## 3. Prédictions avant les expériences de l'étape 3

### Mémoire

Avec la récompense cumulée, je compare des fenêtres de 5, 10 et 30
rencontres, sur les mêmes graines et avec le barème de base. Je m'attends à
ce que la fenêtre de 5 réagisse plus vite lorsque les rencontres changent,
au prix de changements plus sensibles à quelques rencontres atypiques.
La fenêtre de 30 devrait conserver les anciens gains plus longtemps et
ralentir la convergence par rapport à 10. Le taux d'accord permettra de
voir si l'effet sur la vitesse s'accompagne d'un changement de fiabilité.

### Gains asymétriques

La moitié des agents préfère le rouge et l'autre moitié le bleu. Chaque
préférence reste attachée à l'identifiant de l'agent. Dans un duo assorti,
on gagne 3 si la couleur commune correspond à sa préférence, sinon 2. Dans
un duo mixte, chacun perd 1, comme en base. Le choix initial de 0 pour un
désaccord est abandonné : avec la règle de récompense cumulée, il empêche
le premier changement de couleur.

Avant le premier lancement avec le barème 3/2/−1, je m'attends à un accord
souvent plus lent qu'avec +2/−1, car une couleur qui a rapporté 3 laisse un
avantage plus marqué dans la mémoire. Je ne prédis pas de couleur gagnante,
puisque les préférences sont équilibrées. Les deux conditions gardent la
même règle, la mémoire de 10 rencontres et les mêmes graines.

## 4. Étape 3 — résultats et comparaison aux prédictions

### Mémoire

Commande : `python -B -m partie_2.lancer_mbarki memoire --moteur partie_2.moteur`.

| Fenêtre | Accords sur 200 | Rouge / bleu | Tours moyens |
|---|---:|---:|---:|
| 5 rencontres | 200 | 109 / 91 | 13,29 |
| 10 rencontres (référence) | 200 | 110 / 90 | 16,84 |
| 30 rencontres | 200 | 112 / 88 | 28,68 |

L'ordre prévu se retrouve dans les moyennes : 5 rencontres donnent un
accord plus rapide, 30 un accord plus lent. Une mémoire longue conserve
d'anciens gains qui peuvent retarder un changement. La sensibilité aux
rencontres atypiques n'a pas été mesurée directement. Dans cet essai, elle
ne se traduit pas par une baisse du nombre d'accords avec la fenêtre de 5.

[Sortie archivée](../resultats/partie_2/etape3_memoire.txt)

![Sortie du programme mise en image, variante mémoire](../captures/partie_2/lecture_etape3_memoire.png)

### Gains asymétriques

Commande : `python -B -m partie_2.lancer_mbarki gains --moteur partie_2.moteur`.

| Barème | Accords sur 200 | Rouge / bleu | Tours moyens |
|---|---:|---:|---:|
| Symétrique +2/−1 | 200 | 110 / 90 | 16,84 |
| Asymétrique 3/2/−1 | 200 | 112 / 88 | 19,02 |

L'accord prend en moyenne 2,18 tours de plus avec les préférences. Le
résultat est compatible avec l'idée qu'un gain de 3 peut prolonger
l'avantage d'une couleur dans la mémoire de certains agents. Le taux
d'accord reste à 100 % pour les deux conditions. Les 112 accords rouges
contre 110 en base ne suffisent pas à conclure que le dispositif favorise
le rouge.

[Sortie archivée](../resultats/partie_2/etape3_gains.txt)

![Sortie du programme mise en image, variante gains asymétriques](../captures/partie_2/lecture_etape3_gains.png)

Les deux autres modifications du binôme sont détaillées dans le
[journal de MESTI](journal_mesti2.md). Les têtus de couleurs opposées
rendent l'unanimité impossible, même si les agents libres s'accordent. Avec
le voisinage en anneau, les accords sont moins fréquents et plus lents
que dans la population mélangée.

![Capture du relevé des trois sorties archivées, affiché dans le Bloc-notes](../captures/partie_2/capture-resultats-mbarki.jpg)

## 5. Impasses, vérification et limites

- **Point soulevé par MESTI avant l'intégration : le barème.** Si la règle
  compare les sommes par couleur, attribue 0 à une couleur jamais portée et
  garde la couleur actuelle à égalité, un gain de désaccord nul empêche tout
  premier changement. Le barème asymétrique initial 3/2/0 est donc écarté.
  Avec +1/−1, chaque observation
  d'un partenaire bleu ajoute 1 à l'écart entre le score du bleu et celui
  du rouge, et chaque partenaire rouge retranche 1. Sur la même mémoire
  et avec le même départage, la récompense cumulée et la majorité simple
  font alors le même choix. Le moteur intégré utilise +2/−1 en base et
  la variante conserve −1 pour le désaccord.
- Le lanceur utilise maintenant le moteur de MESTI directement. Les tests
  vérifient notamment l'interface, le barème et l'agrégation, et les mesures
  ci-dessus viennent de simulations avec le vrai moteur.
- Les mesures portent sur le premier accord avant la limite. Les taux et
  moyennes décrivent ces 200 graines. Une suite possible serait de mesurer
  la stabilité après l'accord ou de comparer les mises à jour simultanée
  et séquentielle pour la règle de copie.

Vérifications locales, depuis la racine du dépôt :

```powershell
python -B -m unittest -v tests.test_dilemme partie_2.test_moteur partie_2.test_mbarki partie_2.test_mesti
```
