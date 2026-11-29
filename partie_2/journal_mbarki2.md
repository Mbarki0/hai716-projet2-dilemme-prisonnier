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

**Protocole proposé, à confirmer à l'intégration.** Prendre 20 agents pour
former 10 paires, 200 graines (de 0 à 199) et une limite de 500 tours. Ces
valeurs donnent plusieurs configurations initiales et bornent la durée des
parties. Comparer les règles sur les mêmes graines. Compter les accords
rouges et bleus ainsi que les échecs, puis calculer la durée moyenne parmi
les accords. Si la population est déjà unanime au départ, compter l'accord
au tour zéro. Vérifier dans le CM5 la règle de récompense cumulée et la
mémoire de référence avant de figer le protocole.

## 2. Règles supplémentaires candidates

| Règle | Fonctionnement et origine | Comportement attendu |
|---|---|---|
| Copier le dernier partenaire | Règle d'imitation directe proposée comme point de comparaison. L'agent reprend la dernière couleur qu'il a vue. | En appariement par paires et avec mise à jour simultanée, un duo mixte échange ses couleurs. Le nombre de rouges reste donc constant. |
| Tirage pondéré | Variante probabiliste proposée à partir des fréquences observées par chaque agent. Par exemple, deux observations rouges sur trois donnent une probabilité de rouge de deux tiers. | Un agent peut adopter une couleur minoritaire dans sa mémoire, ce qui permet des trajectoires différentes de la majorité simple. Si les fréquences sont à égalité ou si la mémoire est vide, il garde sa couleur. |

Vérifier leur absence des règles du CM5 avant de les présenter comme des
règles nouvelles dans le rendu.

## 3. Prédictions avant les expériences de l'étape 3

### Mémoire

Tester des fenêtres de 5, 10 et 30 rencontres avec la même règle, les mêmes
graines et la même limite de tours. Une fenêtre courte devrait réagir plus
vite quand les couleurs rencontrées changent, mais elle sera aussi plus
sensible à une succession de rencontres peu représentatives. Une fenêtre
longue devrait lisser ces fluctuations au prix d'une réaction plus lente.
La mesure dira si cet effet s'accompagne d'un gain de vitesse ou de fiabilité.

### Gains asymétriques

Proposition : attribuer une préférence rouge à la moitié des agents et une
préférence bleue à l'autre moitié. Dans un duo assorti, chacun gagne 3 si
la couleur commune correspond à sa préférence, sinon 2. Dans un duo mixte,
les deux gagnent 0. La préférence reste attachée à l'agent pendant la partie.

Avec la récompense cumulée, deux agents qui ont connu des succès similaires
peuvent préférer des couleurs opposées. Je m'attends à ce que cela ralentisse
ou empêche certains accords par rapport aux gains symétriques. Les préférences
étant équilibrées, je ne pars pas avec une prédiction de couleur gagnante.
La comparaison gardera la règle et la longueur de mémoire constantes.

## 4. Avancement et limites

- **Point soulevé par MESTI avant l'intégration : le barème.** Si la règle
  compare les sommes par couleur, attribue 0 à une couleur jamais portée et
  garde la couleur actuelle à égalité, un gain de désaccord nul empêche tout
  premier changement. Le barème asymétrique proposé plus haut, 3/2/0, doit
  donc être réexaminé avant l'expérience. Avec +1/−1, chaque observation
  d'un partenaire bleu ajoute 1 à l'écart entre le score du bleu et celui
  du rouge, et chaque partenaire rouge retranche 1. Sur la même mémoire
  et avec le même départage, la récompense cumulée et la majorité simple
  font alors le même choix. Le barème +2/−1 en base et 3/2/−1 en variante
  est une piste, à confirmer avec le CM5 et MESTI. Aucune mesure de ces
  variantes n'a été réalisée dans cette copie à ce stade.
- Les deux règles candidates, les calculs de mesures et le protocole de
  comparaison sont en place. Le lanceur prévoit quatre modes : base,
  nouvelles règles, mémoire et gains. Les tests utilisent de petites
  mémoires et des résultats fictifs pour vérifier les cas limites et les
  paramètres transmis.
- Le moteur commun n'est pas présent dans cette copie locale. Les expériences
  de population et leurs captures restent à faire. Le format exact de
  l'option de gains asymétriques sera confirmé avec le moteur.
- Lancer d'abord la base dès que les deux règles du cours sont disponibles.
  Puis comparer les nouvelles règles. Avant les expériences mémoire et
  gains, confirmer le protocole et relire les prédictions. Ajouter ensuite
  les commandes exactes, les captures, les résultats et leur interprétation.

Vérifications locales possibles avant le raccordement, depuis la racine
du dépôt :

```powershell
python -B -m unittest -v partie_2.test_mbarki
python -B -m partie_2.lancer_mbarki --help
```
