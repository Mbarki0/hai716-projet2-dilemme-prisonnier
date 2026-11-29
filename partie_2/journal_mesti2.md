# Journal de bord — Projet 2, partie 2

## Informations générales

- Module : HAI716I
- Sujet : B, le jeu du tee-shirt (cours 5)
- Auteur : Mohamed Mesti (binôme avec Mohammed M'BARKI)
- Langage : Python 3.10+, sans dépendance (matplotlib seulement pour les graphiques)
- Séance : 27 novembre 2026 ; rendu : 29 novembre 2026

Répartition :

| Qui | Quoi |
|---|---|
| MESTI | Moteur commun (`partie_2/moteur.py`), les deux règles du cours, étape 1, modifications « têtus » et « voisinage » (`partie_2/lancer_mesti.py`). |
| M'BARKI | Deux nouvelles règles (étape 2), modifications « mémoire » et « gains asymétriques » (voir `partie_2/journal_mbarki2.md`). |

---

## 1. Protocole

| Paramètre | Valeur | Raison du choix |
|---|---|---|
| Population | 20 agents | assez pour former 10 paires, assez petit pour lancer 200 graines en moins d'une seconde |
| Couleur de départ | rouge ou bleu au hasard (une chance sur deux) | énoncé : « en porte un au hasard au premier tour » |
| Paires | tirées au hasard à chaque tour, tout le monde joue | énoncé et CM5 |
| Mémoire | 10 dernières rencontres de l'agent | le CM5 ne donne pas de valeur ; 10 laisse une décision appuyée sur plusieurs rencontres sans garder un passé trop ancien |
| Gains | +2 chacun si même couleur, −1 chacun sinon | le CM5 dit seulement « on gagne si c'est la même couleur » ; voir la première impasse pour le choix des valeurs |
| Tours maximum | 500 | les parties de base finissent en moins de 70 tours : 500 laisse une grande marge aux variantes plus lentes |
| Graines | 0 à 199 (200 parties par condition) | assez pour voir une tendance ; vérification sur 0 à 1999 pour la question de la couleur gagnante |
| Mesures | accords (rouge / bleu), durée du premier accord, accord encore présent au tour 500 | énoncé : nombre de tours jusqu'à ce que tous portent la même couleur |
| Modifications (étape 3) | têtus et voisinage (moi), mémoire et gains asymétriques (M'BARKI) | binôme : les quatre sont demandées |

Déroulement d'un tour :

1. On forme les paires.
2. Chaque agent voit la couleur actuelle de son partenaire, reçoit son gain et
   ajoute `(ma couleur, couleur du partenaire, mon gain)` à sa mémoire.
3. Tous les agents décident ensuite à partir de ce même tour, et les nouvelles
   couleurs sont appliquées en même temps.

Une règle ne reçoit que la mémoire de l'agent, sa couleur et son générateur
aléatoire. Elle ne voit jamais la mémoire des autres ni le pourcentage de rouge.
Seul le simulateur compte les couleurs pour constater l'unanimité.

Reproductibilité : chaque partie utilise trois générateurs dérivés de la
graine, un pour les couleurs de départ, un pour les paires, un par agent
pour ses décisions. Deux règles lancées avec la même graine partent donc des
mêmes couleurs et voient la même suite de paires : la comparaison porte
seulement sur la règle.

Un accord déjà présent au départ compte au tour 0. Une partie sans accord au
tour 500 compte comme échec et reste dans le dénominateur du taux d'accord.
La durée moyenne est calculée sur les seules parties avec accord.

---

## 2. Règles du cours (étape 1)

| Règle | Fonctionnement | Origine | Devrait bien marcher quand… | Devrait mal marcher quand… |
|---|---|---|---|---|
| Majorité simple | prend la couleur vue le plus souvent chez ses partenaires dans sa mémoire ; garde sa couleur en cas d'égalité ou de mémoire vide | CM5, diapositive 49 | une couleur est déjà un peu majoritaire : elle est vue plus souvent et s'amplifie | la population est coupée en groupes qui ne se rencontrent pas (voisinage) : chaque groupe voit surtout sa propre couleur |
| Plus forte récompense cumulée | additionne les gains qu'elle a obtenus avec chaque couleur portée ; change seulement si l'autre couleur a rapporté strictement plus | CM5, diapositive 49 ; Shoham et Tennenholtz (1992) | même cas que la majorité ; le CM5 dit qu'elle « converge presque sûrement, reste stable » | un barème où perdre ne coûte rien (voir impasse 1) |

Les nouvelles règles de l'étape 2 (copie du dernier partenaire, tirage
pondéré) sont décrites dans le journal de M'BARKI.

---

## 3. Étape 1 — le jeu de base

Commande : `python -B -m partie_2.lancer_mesti base`

Sortie (fichier `resultats/partie_2/etape1_base.txt`) :

```
base | 20 agents | graines 0 à 199 | 500 tours maximum | mémoire 10
Majorité simple : 200/200 accords (100.0%) | rouge 114 | bleu 86 | durée : moyenne 13.8, médiane 13, max 42
    couleur majoritaire au départ gagnante : 156/159 accords (départs à égalité exclus : 41)
    accord toujours présent au tour 500 : 200/200 accords
Récompense cumulée : 200/200 accords (100.0%) | rouge 110 | bleu 90 | durée : moyenne 16.8, médiane 16, max 61
    couleur majoritaire au départ gagnante : 154/159 accords (départs à égalité exclus : 41)
    accord toujours présent au tour 500 : 200/200 accords
```

![Sortie étape 1](../captures/partie_2/sortie_etape1_base.png)

![Trajectoires étape 1](../captures/partie_2/etape1_trajectoires.png)

**Convergence.** Les deux règles mettent tout le monde d'accord dans les
200 parties. En prolongeant chaque partie jusqu'au tour 500, l'accord est
toujours encore là : il ne se défait jamais. Cela correspond à ce que dit le
CM5 (« converge presque sûrement, reste stable »).

**Vitesse.** La majorité simple est un peu plus rapide (médiane 13 tours
contre 16). Avec le barème +2 / −1, un agent qui n'a porté qu'une couleur ne
change avec la récompense cumulée que si ses désaccords sont plus de deux
fois plus nombreux que ses accords (chaque accord vaut +2, chaque désaccord
−1). La majorité simple change dès que plus de la moitié des partenaires
vus portaient l'autre couleur. La récompense cumulée demande donc plus de
preuves avant de changer, et elle est plus lente.

### Question : quelle couleur l'emporte ?

Aucune couleur n'est favorisée. Sur 200 graines, rouge gagne un peu plus
souvent (114 contre 86), mais sur 2000 graines l'écart disparaît
(`python -B -m partie_2.lancer_mesti base --essais 2000`, fichier
`resultats/partie_2/etape1_base_2000_graines.txt`) :

| | Rouge | Bleu |
|---|---|---|
| Majorité simple, 2000 graines | 1003 | 997 |
| Récompense cumulée, 2000 graines | 994 | 1006 |

L'avance du rouge sur les graines 0 à 199 vient du hasard des départs : 88
parties commencent avec plus de rouges que de bleus, et seulement 71 avec
plus de bleus (41 à égalité, 10 contre 10).

Ce qui décide vraiment, c'est la couleur majoritaire au départ : elle gagne
156 fois sur 159 avec la majorité simple et 154 fois sur 159 avec la
récompense cumulée (départs à égalité mis à part). La couleur la plus
portée est la plus vue, donc plus d'agents l'adoptent, donc elle devient
encore plus vue : un petit écart au départ s'amplifie (on le voit sur les
trajectoires : les courbes s'éloignent de la ligne 10). Les règles traitent
le rouge et le bleu exactement de la même façon, donc aucune couleur n'a
d'avantage en elle-même. Quand le départ est à égalité, ce sont les
premières rencontres, tirées au hasard, qui créent l'écart (rouge gagne 25
des 41 départs à égalité avec la majorité simple).

---

## 4. Étape 2 — nouvelles règles

Partie réalisée par Mohammed M'BARKI (voir `partie_2/journal_mbarki2.md`).

---

## 5. Étape 3 — modifications

Pour chaque modification : prédiction écrite **avant** de lancer, puis
résultat, puis explication de l'écart.

### Modification 1 : têtus

Commande : `python -B -m partie_2.lancer_mesti tetus`

- Justification : le cours présente une convention qui émerge sans chef.
  Les têtus testent ce qui se passe si quelques agents refusent de suivre :
  est-ce qu'une petite minorité qui ne bouge jamais suffit à imposer sa
  couleur ?
- Réglages : 1, 2 et 4 têtus rouges sur 20 (5 %, 10 %, 20 %), puis
  2 têtus rouges et 2 têtus bleus. Les têtus jouent et reçoivent des gains
  comme les autres, mais ne changent jamais de couleur. Mêmes graines que
  la base, et les têtus ne changent pas les couleurs de départ des autres.
- Mesures : l'unanimité de toute la population, et à part l'accord entre
  agents non têtus.
- Prédiction (avant exécution) :
  - Avec des têtus rouges, l'unanimité bleue devient impossible : un têtu
    rouge reste rouge. Toutes les unanimités seront donc rouges.
  - Si les autres se mettent d'accord sur le bleu, ils ne croisent un têtu
    que de temps en temps (1 chance sur 19 par tour avec 1 têtu). Avec 10
    rencontres en mémoire, un rouge vu parmi 9 bleus ne fait pas changer.
    Je pense donc que l'accord bleu des non-têtus va tenir, et que ces
    parties ne finiront jamais en unanimité.
  - Le taux d'unanimité va donc baisser par rapport à 100 % et dépendre
    surtout du départ. Je m'attends à environ 60 % de rouge avec 1 têtu,
    70 % avec 2, 85 % avec 4 (les têtus comptent comme des rouges au
    départ et sont vus à chaque tour).
  - Les non-têtus devraient presque toujours se mettre d'accord entre eux.
  - Avec 2 rouges et 2 bleus, l'unanimité est impossible (0 %). Les
    non-têtus devraient quand même s'accorder dans la plupart des parties,
    à moitié rouge, à moitié bleu, mais plus lentement.
  - Pas de grande différence entre les deux règles : dans les deux cas, un
    seul désaccord sur 10 rencontres ne suffit pas à faire changer.
- Résultat :
  Sortie (fichier `resultats/partie_2/etape3_tetus.txt`) :

  ![Sortie têtus](../captures/partie_2/sortie_etape3_tetus.png)

  ![Têtus](../captures/partie_2/etape3_tetus.png)

  | Condition | Prédiction (unanimité rouge) | Majorité simple | Récompense cumulée |
  |---|---|---|---|
  | aucun têtu | 100 % | 100 % (rouge 114, bleu 86) | 100 % (rouge 110, bleu 90) |
  | 1 têtu rouge | ≈ 60 % | 77 % | 73 % |
  | 2 têtus rouges | ≈ 70 % | 89,5 % | 84,5 % |
  | 4 têtus rouges | ≈ 85 % | 99,5 % | 98 % |
  | 2 rouges + 2 bleus | 0 % | 0 % | 0 % |

  Les non-têtus se mettent d'accord entre eux dans 200 parties sur 200,
  dans toutes les conditions. Avec 2 rouges + 2 bleus, leur accord est
  partagé (103 rouge / 97 bleu pour la majorité, 109 / 91 pour la
  récompense) et plus lent (durée moyenne 17,9 tours contre 13,8 sans têtu ;
  20,4 contre 16,8).

- Écart et explication :
  - Juste : toutes les unanimités sont rouges, et chaque partie sans
    unanimité est une partie où les non-têtus se sont mis d'accord sur le
    bleu. Cet accord bleu tient jusqu'au tour 500 : les têtus rouges sont
    trop rarement rencontrés pour le défaire.
  - Juste : avec des têtus des deux couleurs, l'unanimité est impossible,
    mais les autres s'accordent quand même, une fois sur deux sur chaque
    couleur, et plus lentement.
  - Juste : les deux règles réagissent pareil. La récompense cumulée est un
    peu moins sensible aux têtus (73 % contre 77 % avec 1 têtu), pour la
    même raison qu'à l'étape 1 : elle demande plus de désaccords avant de
    changer.
  - Faux : j'ai sous-estimé l'effet des têtus. Un seul têtu rouge (5 % de la
    population) fait passer les victoires rouges de 57 % à 77 % ; avec 4
    têtus, le rouge gagne presque toujours. L'étape 1 l'explique : tout se
    joue dans les premiers tours, quand la population est encore proche de
    10 contre 10. À ce moment-là, un agent qui reste rouge quoi qu'il voie
    suffit à faire pencher les nombreux départs serrés. Il compte aussi dès
    le départ : l'agent têtu aurait été bleu une fois sur deux.
  - Pas prévu : les têtus accélèrent l'accord (7,8 tours en moyenne avec 4
    têtus contre 13,8 sans). Comme ils rendent le départ plus déséquilibré,
    l'amplification va plus vite.

### Modification 2 : voisinage

Commande : `python -B -m partie_2.lancer_mesti voisinage`

- Justification : dans le jeu de base, tout le monde peut rencontrer tout le
  monde. Dans une vraie population, on rencontre surtout ses voisins. Le
  cours insiste sur le fait que les agents n'ont pas de vue d'ensemble : le
  voisinage rend cette vue encore plus locale.
- Réglages (énoncé) : à chaque tour, les agents sont pris dans un ordre
  aléatoire, et chaque agent encore seul est apparié à un voisin libre tiré
  au hasard. Un agent sans voisin libre ne joue pas ce tour : il ne voit
  personne, ne gagne rien et garde sa couleur. Deux réseaux :
  - grille 4 × 5 dont les bords se rejoignent (tore), 4 voisins par agent,
    pour que tous les agents aient le même nombre de voisins ;
  - anneau, 2 voisins par agent, le réseau le plus pauvre.
- Prédiction (avant exécution) :
  - Des agents restent sans partenaire à chaque tour. Sur l'anneau, je
    m'attends à environ 13 % (le résultat connu pour des paires posées au
    hasard sur une ligne), soit 2 à 3 agents sur 20. Sur la grille, moins,
    environ 1 à 2 agents, car il y a plus de voisins pour trouver un
    partenaire libre.
  - Des groupes de même couleur vont se former : un agent au milieu d'un
    groupe rouge ne voit que du rouge et ne change pas. Seuls les agents à
    la frontière entre deux groupes peuvent changer.
  - La convergence sera donc plus lente que dans la base. Sur la grille, je
    pense qu'elle reste presque toujours atteinte avant 500 tours, mais 2 à
    3 fois plus lentement. Sur l'anneau, je m'attends à beaucoup d'échecs
    (plus de 30 %), car deux blocs de couleur peuvent rester face à face.
  - La couleur gagnante reste à moitié rouge, à moitié bleue : rien ne
    favorise une couleur.
- Résultat :
  Sortie (fichier `resultats/partie_2/etape3_voisinage.txt`) :

  ![Sortie voisinage](../captures/partie_2/sortie_etape3_voisinage.png)

  ![Voisinage](../captures/partie_2/etape3_voisinage.png)

  | | Prédiction | Majorité simple | Récompense cumulée |
  |---|---|---|---|
  | Agents sans partenaire, grille | 1 à 2 sur 20 | 1,50 | 1,50 |
  | Agents sans partenaire, anneau | ≈ 2,6 sur 20 (13 %) | 2,47 | 2,47 |
  | Accord avant 500 tours, mélange | 100 % | 100 % (médiane 13) | 100 % (médiane 16) |
  | Accord avant 500 tours, grille | presque toujours, 2 à 3 fois plus lent | 100 % (médiane 26, max 446) | 83,5 % (médiane 31) |
  | Accord avant 500 tours, anneau | moins de 70 % | 55,5 % (médiane 122) | 39,5 % (médiane 162) |

  ![Anneau, espace-temps](../captures/partie_2/etape3_anneau_espace_temps.png)

  Sur cette figure, chaque ligne est un tour et chaque colonne un agent de
  l'anneau (les agents 0 et 19 sont voisins : le bloc rouge des deux bords
  n'en forme qu'un).

- Écart et explication :
  - Juste : le nombre d'agents sans partenaire (7,5 % sur la grille, 12,4 %
    sur l'anneau).
  - Juste : des blocs de même couleur se forment (figure), et l'accord est
    beaucoup plus lent et moins sûr, surtout sur l'anneau. Sur un anneau, un
    bloc ne touche l'autre couleur que par ses deux bouts : seuls 2 agents
    par frontière peuvent changer, un à la fois.
  - Juste : la couleur gagnante n'est pas favorisée par le voisinage
    (mêmes départs que la base, mêmes proportions).
  - Faux : je pensais que les blocs restaient figés. En réalité, dans toutes
    les parties sans accord sur l'anneau, le nombre de rouges change encore
    pendant les 200 derniers tours : les frontières se déplacent au hasard
    et un bloc disparaît quand ses deux frontières se rejoignent. C'est ce
    qui se passe sur la figure au tour 286. Il faut seulement beaucoup de
    temps, d'où les durées jusqu'à 493 tours.
  - Faux : je n'avais pas prévu que la récompense cumulée échoue sur la
    grille (16,5 % d'échecs). Dans 7 de ces 33 échecs, la population est
    coupée en bandes droites qui font le tour du tore et ne bougent plus
    pendant les 200 derniers tours. Un agent au bord d'une bande a 3
    voisins de sa couleur et 1 de l'autre : il voit l'autre couleur environ
    une fois sur quatre, ce qui ne suffit presque jamais à la récompense
    cumulée (il faudrait plus de 2 désaccords par accord). La majorité
    simple change avec moins de preuves, donc ses frontières bougent et elle
    finit par converger.
  - Conclusion : plus le réseau est pauvre en voisins, plus le mélange est
    lent. La règle qui hésite le plus à changer (récompense cumulée) est la
    plus stable une fois l'accord atteint, mais aussi celle qui reste le
    plus souvent bloquée en groupes.

---

## 6. Impasses

- **Le barème de la récompense cumulée (étape 1).** Le CM5 dit seulement
  « on gagne si c'est la même couleur ». J'ai d'abord pris +1 / −1 (le jeu de
  coordination de Shoham et Tennenholtz).
  - Avec +1 / −1, la récompense cumulée donne exactement les mêmes décisions
    que la majorité simple : total(bleu) − total(rouge) vaut toujours
    (partenaires bleus − partenaires rouges). Vérifié sur 50 graines, à 4 et
    à 20 agents : trajectoires identiques. La comparaison des deux règles ne
    montrait donc rien.
  - Avec un désaccord à 0 (gagner 1 ou rien), personne ne change jamais :
    au départ, chacun n'a porté que sa couleur, qui vaut au moins 0, et
    l'autre couleur, jamais portée, vaut 0. Vérifié : 0 graine sur 20 où le
    nombre de rouges bouge. Le barème asymétrique prévu par M'BARKI (3 / 2 /
    0) a le même défaut.
  - Retenu : +2 / −1, proposé par M'BARKI dans son journal (désaccord
    négatif, et différent de l'opposé de l'accord). Les tests `TestBareme` de
    `partie_2/test_moteur.py` gardent la trace des trois cas. Les écarts
    entre les deux règles mesurés ici dépendent de ce choix.
- **Première version du voisinage.** J'avais codé un anneau où tout le monde
  joue à chaque tour (deux appariements fixes en alternance). Ce n'est pas
  ce que demande l'énoncé (un voisin libre tiré au hasard, un agent sans
  voisin libre ne joue pas). Réécrit, avec en plus une grille torique.
- **Têtus et couleurs de départ.** Dans la première version, les têtus ne
  tiraient pas de couleur au hasard : ajouter des têtus décalait le tirage
  et changeait les couleurs de départ de tous les autres agents. La
  comparaison avec la base n'était plus à départ égal. Corrigé : tout le
  monde tire une couleur, puis les têtus prennent la leur (test
  `test_tetus_ne_changent_pas_les_couleurs_des_autres`).
- **Captures écrasées.** Les captures des sorties portaient le même nom que
  les graphiques et les remplaçaient. Renommées `sortie_*.png`.
- **Code de M'BARKI arrivé le jour du rendu.** Le moteur a été écrit d'après
  la note de passation (`simulate`, format de la mémoire). À l'arrivée de
  son code, il manquait seulement `preparer_gains_asymetriques`, ajoutée au
  moteur ; son lanceur fonctionne sans adaptateur.

---

## 7. Refaire les résultats

Depuis la racine du dépôt (Python 3.10+) :

```powershell
python -B -m unittest -v tests.test_dilemme partie_2.test_moteur partie_2.test_mbarki partie_2.test_mesti
python -B -m partie_2.lancer_mesti base
python -B -m partie_2.lancer_mesti base --essais 2000
python -B -m partie_2.lancer_mesti tetus
python -B -m partie_2.lancer_mesti voisinage
python -B -m partie_2.graphiques_mesti
```

Options communes : `--agents N` (pair), `--essais N`, `--graine-debut N`,
`--tours N`, `--memoire N`.
