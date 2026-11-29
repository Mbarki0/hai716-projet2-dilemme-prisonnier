# Jeu du tee-shirt — comprendre le code et préparer l'oral

## Le problème en une phrase

On cherche à savoir comment une seule population peut choisir une couleur
commune quand chaque agent ne voit que la couleur de son partenaire du tour
et que sa mémoire contient seulement ses propres rencontres.

## Déroulement d'un tour

1. Le moteur forme des paires dans la population.
2. Il lit les couleurs actuelles de chaque paire et calcule les gains.
3. Chaque agent ajoute à sa mémoire une observation
   `(ma couleur, couleur du partenaire, mon gain)`.
4. Les règles proposent les nouvelles couleurs à partir de cet instantané.
   Le moteur applique ensuite les décisions en même temps.
5. Le moteur vérifie si toute la population porte la même couleur. Cette
   statistique sert à l'expérimentation. Elle reste en dehors des règles.

Ce déroulement décrit l'interface proposée pour préparer les expériences.
L'ordre exact des opérations et les règles du cours seront vérifiés dans le
moteur de MESTI et les slides du CM5.

## Lire les fichiers dans l'ordre

| Fichier | Rôle |
|---|---|
| [regles_mbarki.py](regles_mbarki.py) | Transforme une mémoire locale et une couleur actuelle en une décision. |
| [mesures_mbarki.py](mesures_mbarki.py) | Relance une règle sur les graines choisies et compte les accords, leur couleur et leur durée. |
| [experiences_mbarki.py](experiences_mbarki.py) | Prépare les comparaisons de règles, de tailles de mémoire et de gains. |
| [lancer_mbarki.py](lancer_mbarki.py) | Lit les paramètres et affiche les bilans avec la plage de graines utilisée. |
| [test_mbarki.py](test_mbarki.py) | Vérifie des décisions simples, les mesures et ce qui est transmis au simulateur. |
| [journal_mbarki2.md](journal_mbarki2.md) | Conserve le protocole, les prédictions et, après exécution, les observations. |

Le script d'expériences reçoit le moteur sous la forme de la fonction
`simulate`. On peut ainsi vérifier les paramètres et les mesures sur des cas
simples pendant que l'intégration est en attente. Les tests avec un moteur
fictif ne donnent aucune mesure de convergence réelle.

## Décisions d'implémentation

- **Copie du dernier partenaire.** L'entrée la plus récente de la mémoire
  donne la couleur à adopter. Avec deux agents de couleurs opposées, les deux
  échangent leurs couleurs au même tour. Dans le jeu de base avec des paires
  complètes, chaque duo conserve son nombre de rouges. La couleur de chaque
  agent peut changer, mais le nombre total de rouges est invariant.
- **Tirage pondéré.** On tire uniformément une entrée de la mémoire et on
  reprend la couleur du partenaire de cette entrée. Sur trois entrées dont
  deux rouges, deux indices sur trois conduisent au rouge. L'égalité et la
  mémoire vide ont leur propre règle : conserver la couleur actuelle. Le
  générateur est fourni par le moteur pour permettre la reproduction.
- **Comparaison.** On garde les graines et les paramètres communs. Le taux
  d'accord divise les accords par toutes les parties. La durée moyenne porte
  sur les accords observés. Sans accord, le programme renvoie `None` pour
  la durée moyenne. Un accord initial, s'il est détecté par le moteur,
  compte au tour zéro.
- **Mémoire.** Dans la variante, la fenêtre compte des rencontres de
  l'agent. Quand on compare les tailles, on garde la même règle. La longueur
  de mémoire de référence doit être confirmée dans le CM5.
- **Gains asymétriques.** La fonction calcule le gain de chaque partenaire à
  partir de sa préférence et des couleurs portées. Dans un duo rouge–rouge
  d'agents qui préfèrent respectivement rouge et bleu, les gains sont 3 et
  2. L'ordre des agents peut changer dans une paire, leurs préférences
  restent les mêmes. La comparaison des gains doit utiliser une règle
  sensible aux récompenses, par exemple la récompense cumulée. Le moteur
  devra transmettre les gains individuels dans la mémoire.

### Point à résoudre à l'intégration : le barème

Avec un score de 0 pour une couleur jamais portée et un maintien à égalité,
des gains toujours positifs ou nuls empêchent le premier changement de
couleur pour la récompense cumulée. Cela vaut aussi pour le barème 3/2/0
actuellement codé. Il faut confirmer le barème avec le CM5 avant de lancer
la variante.

**Question possible : pourquoi +1/−1 peut-il donner le même résultat que la
majorité simple ?** Prends l'écart « score bleu moins score rouge ». Voir un
partenaire bleu fait monter cet écart de 1 : soit l'agent porte bleu et
gagne 1, soit il porte rouge et perd 1. Voir rouge fait baisser l'écart de 1.
Sur la même mémoire avec les mêmes égalités, les deux règles suivent donc
le même écart. Avec +2/−1, une réussite et un échec n'ont plus le même poids.

## Questions probables et réponses de compréhension

### Modèle et code

| Question | Réponse courte |
|---|---|
| Combien de groupes y a-t-il ? | Une population par simulation. Les paires sont temporaires et reformées à chaque tour dans la version de base. |
| Quelle est l'information accessible à un agent ? | Sa couleur, les observations de ses propres rencontres et ses propres gains. Le moteur relève le taux de rouge pour les mesures. |
| Quand le jeu est-il gagné ? | Une rencontre est réussie quand les deux partenaires ont la même couleur. Une simulation atteint l'accord quand toute la population porte la même couleur. |
| Pourquoi calculer toutes les décisions avant de les appliquer ? | Deux partenaires doivent observer les couleurs du même tour. Sinon, l'ordre d'exécution peut donner à un agent une information du tour suivant. |
| Quel est le rôle de la mémoire ? | La mémoire permet de prendre une décision à partir de plusieurs rencontres. La copie utilise seulement la dernière. |
| Majorité simple et récompense cumulée, quelle différence ? | La première compte les couleurs observées chez les partenaires. La seconde compare les gains que l'agent a obtenus en portant chaque couleur. |
| Pourquoi garder sa couleur en cas d'égalité ? | On a choisi une règle de départage symétrique entre rouge et bleu. Cela évite d'introduire une couleur prioritaire. |
| Pourquoi tester une règle qui peut échouer systématiquement ? | La copie fournit un cas de référence dont on peut prédire le résultat : les duos mixtes échangent et conservent le nombre de rouges. |
| En quoi le tirage pondéré diffère-t-il de la majorité ? | Même avec une majorité rouge de deux sur trois, le tirage peut donner bleu. La majorité simple prend rouge dans ce cas. |
| Que se passe-t-il si un agent n'a pas de voisin disponible ? | Dans la variante voisinage, il ne joue pas ce tour. Il ne reçoit donc aucune nouvelle observation à mémoriser. |

### Expériences et conclusions

| Question | Réponse courte |
|---|---|
| Pourquoi garder les mêmes graines ? | Pour pouvoir relancer les essais et comparer des conditions de départ comparables. Avec un générateur partagé entre appariement et décisions, les trajectoires peuvent diverger après le départ. |
| Pourquoi limiter le nombre de tours ? | Certaines parties peuvent continuer sans accord. La limite rend le calcul fini et définit le délai dans lequel on mesure le taux d'accord. |
| Une règle qui converge vite est-elle forcément meilleure ? | On regarde aussi combien de fois elle converge. Une moyenne de deux tours peut venir d'un seul succès sur cent essais. |
| Comment traiter un accord dès le départ ? | Le compter au tour zéro si le moteur le détecte. La règle n'a eu besoin d'aucun tour pour observer un accord déjà présent. |
| Est-ce que rouge et bleu doivent gagner exactement aussi souvent ? | Dans la version symétrique, les couleurs jouent le même rôle. Sur un nombre fini de graines, les deux fréquences peuvent différer. |
| Est-ce que l'accord est stable ? | Le premier accord et sa durée sont deux mesures différentes. Une règle qui exploite des observations anciennes peut encore faire changer un agent. Il faut continuer la simulation après l'accord pour mesurer cette stabilité. |
| Pourquoi les têtus peuvent-ils empêcher l'unanimité ? | Si un têtu reste rouge et un autre reste bleu, deux couleurs restent toujours présentes. On peut aussi relever séparément l'accord des agents qui sont libres de changer. |
| Pourquoi varier une seule chose par expérience ? | Pour pouvoir relier une différence observée à la modification étudiée, avec le reste du protocole identique. |
| Pourquoi comparer les gains avec la récompense cumulée ? | Cette règle utilise les gains. Avec la copie du partenaire, donner 1 ou 3 points à un agent ne change pas sa décision. |
| Un taux de 100 % prouve-t-il que la règle converge toujours ? | Cela signifie qu'elle a convergé dans tous les essais réalisés, avec ces paramètres et avant la limite. Une garantie générale demande un argument au-delà des simulations. |

## Présentation en cinq minutes

| Temps | Sujet |
|---|---|
| 0:00–0:30 | Présenter les deux parties du projet 2 et leur question commune : comment des décisions individuelles influencent le résultat collectif. |
| 0:30–2:30 | Résumer le journal Axelrod. Justifier GRIM et PAVLOV, puis expliquer la comparaison à horizon inconnu : avec `w = 0,995`, la durée attendue reste de 200 tours, et on classe par points par tour parce que les durées réalisées diffèrent. |
| 2:30–4:30 | Résumer le journal tee-shirt. Montrer un duo rouge–bleu qui échange ses couleurs et présenter un résultat réel de la comparaison ou d'une variante, lorsqu'il aura été obtenu. |
| 4:30–5:00 | Dire ce qu'on testerait avec plus de temps. |

**Avec plus de temps.** Comparer la mise à jour simultanée et une variante où
un seul agent du duo adopte la couleur de l'autre. Un duo mixte peut alors
devenir assorti en un seul changement. On pourrait mesurer si cet effet local
augmente le taux d'accord global et combien de temps l'accord dure. Pour
Axelrod, on pourrait relancer l'horizon inconnu avec plusieurs graines pour
évaluer la stabilité du classement observé.

### Questions possibles sur Axelrod pendant les deux minutes de questions

- **Pourquoi GRIM et PAVLOV ?** GRIM punit définitivement après la première
  trahison. PAVLOV peut reprendre la coopération après une trahison mutuelle.
  On observe ainsi deux réponses distinctes à une rupture de coopération.
- **Pourquoi `0,995` ?** Après chaque tour, on s'arrête avec une probabilité
  de 0,005. Avec au moins un tour par partie, la durée attendue vaut
  `1 / 0,005 = 200`. Les durées réalisées varient d'une partie à l'autre.
- **Pourquoi GRIM peut-elle être première avec moins de points que TFT ?**
  Dans le résultat à horizon inconnu, elle a joué moins de tours et a obtenu
  2,637 points par tour contre 2,524 pour TFT. Le classement suit cette moyenne.
- **Pourquoi ALL-D exploite-t-elle PAVLOV ?** PAVLOV revient à C après DD.
  ALL-D joue encore D et récolte le gain de la trahison un tour sur deux.

## Vérifier l'avancement actuel

Depuis la racine du dépôt :

```powershell
python -B -m unittest -v partie_2.test_mbarki
```

`python -B -m partie_2.lancer_mbarki --help` affiche les arguments. Les modes
sont `base` (règles du cours), `regles` (cours et nouvelles règles),
`memoire` (5, 10 et 30 rencontres) et `gains` (symétriques et asymétriques).
Chaque bilan indique le nombre d'accords rouges ou bleus, le taux d'accord
et la durée moyenne des accords.

### Raccordement au moteur de MESTI

L'option `--moteur` désignera un petit module adaptateur avec trois noms
communs : `simulate`, `majorite_simple` et `recompense_cumulee`. Si le moteur
utilise d'autres noms ou une autre représentation des couleurs, ce module
fera la traduction. L'adaptateur permet de conserver les comparaisons et
les tests quand l'interface réelle du moteur sera connue.

Pour `memoire`, `simulate` doit accepter `memory_len`. Pour `gains`,
l'adaptateur doit aussi exposer
`preparer_gains_asymetriques(preferences, calculer_gains_asymetriques)`.
Cette fonction prépare l'objet transmis à `simulate(..., payoffs=...)` selon
le mécanisme du moteur. Les préférences sont attribuées de façon équilibrée
et restent liées à l'identité des agents. Le mode `base` peut être validé
dès que le moteur minimal et les deux règles du cours sont disponibles.

**Question possible : pourquoi ajouter un adaptateur ?** Le lanceur fixe le
protocole d'expérience. L'adaptateur relie ce protocole à l'interface du
moteur. Si seul le nom d'une fonction diffère, on change ce raccordement.
