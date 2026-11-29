import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

from partie_2.experiences_mbarki import (
    calculer_gains_asymetriques,
    comparer_gains,
    comparer_memoires,
    comparer_regles,
)
from partie_2.mesures_mbarki import mesurer
from partie_2.lancer_mbarki import main
from partie_2.regles_mbarki import copier_partenaire, tirage_pondere


class TestMesures(unittest.TestCase):
    def test_accord_initial_et_echec(self):
        resultats = {
            10: SimpleNamespace(converged=True, rounds=0, winner="bleu"),
            11: SimpleNamespace(converged=True, rounds=4, winner="rouge"),
            12: SimpleNamespace(converged=False, rounds=None, winner=None),
        }

        def simuler_exemple(rule, n_agents, seed, max_rounds):
            return resultats[seed]

        bilan = mesurer(
            simuler_exemple, copier_partenaire, n_agents=4, graines=(10, 11, 12),
            max_rounds=10,
        )
        self.assertEqual(bilan.victoires_rouges, 1)
        self.assertEqual(bilan.victoires_bleues, 1)
        self.assertEqual(bilan.taux_accord, 2 / 3)
        self.assertEqual(bilan.moyenne_tours, 2)

    def test_aucun_accord(self):
        def simuler_exemple(rule, n_agents, seed, max_rounds):
            return SimpleNamespace(converged=False, rounds=None, winner=None)

        bilan = mesurer(
            simuler_exemple, copier_partenaire, n_agents=4, graines=(10,),
            max_rounds=10,
        )
        self.assertEqual(bilan.taux_accord, 0)
        self.assertIsNone(bilan.moyenne_tours)


class TestReglesLocales(unittest.TestCase):
    def test_copie_derniere_observation(self):
        memoire = [("bleu", "rouge", 0), ("bleu", "bleu", 1)]
        self.assertEqual(copier_partenaire(memoire, "rouge", None), "bleu")
        self.assertEqual(copier_partenaire([], "rouge", None), "rouge")

    def test_pondere_peut_choisir_la_couleur_minoritaire(self):
        memoire = [
            ("bleu", "rouge", 0), ("bleu", "rouge", 0), ("bleu", "bleu", 1),
        ]
        self.assertEqual(tirage_pondere(memoire, "bleu", SimpleNamespace(random=lambda: 0.1)), "rouge")
        self.assertEqual(tirage_pondere(memoire, "bleu", SimpleNamespace(random=lambda: 0.9)), "bleu")

    def test_pondere_garde_la_couleur_a_egalite(self):
        memoire = [("bleu", "rouge", 0), ("bleu", "bleu", 1)]
        self.assertEqual(tirage_pondere(memoire, "bleu", None), "bleu")
        self.assertEqual(tirage_pondere([], "bleu", None), "bleu")


class TestExperiences(unittest.TestCase):
    def setUp(self):
        self.appels = []
        self.conditions = {"n_agents": 20, "graines": iter([17, 42]), "max_rounds": 500}

    def simuler_exemple(self, rule, n_agents, seed, max_rounds, **options):
        self.appels.append((rule, n_agents, seed, max_rounds, options))
        return SimpleNamespace(converged=False, rounds=None, winner=None)

    def test_memes_graines_pour_chaque_regle(self):
        comparer_regles(
            self.simuler_exemple,
            {"copie": copier_partenaire, "pondere": tirage_pondere},
            **self.conditions,
        )
        self.assertEqual(
            [appel[:4] for appel in self.appels],
            [(regle, 20, graine, 500)
             for regle in (copier_partenaire, tirage_pondere) for graine in (17, 42)],
        )

    def test_memoire_change_seulement_la_longueur(self):
        comparer_memoires(
            self.simuler_exemple, tirage_pondere, longueurs=(5, 30), **self.conditions,
        )
        self.assertEqual(
            [appel[2:] for appel in self.appels],
            [(graine, 500, {"memory_len": longueur})
             for longueur in (5, 30) for graine in (17, 42)],
        )

    def test_gains_individuels(self):
        gains = calculer_gains_asymetriques
        self.assertEqual(gains("rouge", "rouge", "rouge", "bleu"), (3, 2))
        self.assertEqual(gains("bleu", "bleu", "rouge", "bleu"), (2, 3))
        self.assertEqual(gains("rouge", "bleu", "rouge", "bleu"), (-1, -1))
        self.assertEqual(gains("rouge", "rouge", "bleu", "rouge"), (2, 3))

    def test_gains_compare_la_meme_regle_et_la_meme_memoire(self):
        payoffs = object()
        comparer_gains(
            self.simuler_exemple, tirage_pondere, gains_asymetriques=payoffs,
            memory_len=10, **self.conditions,
        )
        self.assertEqual(
            [appel[2:] for appel in self.appels],
            [(17, 500, {"memory_len": 10}), (42, 500, {"memory_len": 10}),
             (17, 500, {"memory_len": 10, "payoffs": payoffs}),
             (42, 500, {"memory_len": 10, "payoffs": payoffs})],
        )

    def test_lanceur_base_affiche_accords_et_absence_de_duree(self):
        moteur = SimpleNamespace(
            simulate=self.simuler_exemple,
            majorite_simple=object(),
            recompense_cumulee=object(),
        )
        sortie = StringIO()
        with patch("partie_2.lancer_mbarki.import_module", return_value=moteur):
            with redirect_stdout(sortie):
                main(["base", "--moteur", "moteur_fictif", "--essais", "2"])

        self.assertEqual([appel[2] for appel in self.appels], [0, 1, 0, 1])
        self.assertIn("0/2 accords", sortie.getvalue())
        self.assertIn("durée moyenne des accords : aucune", sortie.getvalue())

    def test_lanceur_gains_prepare_des_preferences_equilibrees(self):
        payoffs = object()

        def preparer_gains(preferences, calculer_gains):
            self.assertEqual(preferences, ("rouge", "rouge", "bleu", "bleu"))
            self.assertIs(calculer_gains, calculer_gains_asymetriques)
            return payoffs

        moteur = SimpleNamespace(
            simulate=self.simuler_exemple,
            recompense_cumulee=object(),
            preparer_gains_asymetriques=preparer_gains,
        )
        with patch("partie_2.lancer_mbarki.import_module", return_value=moteur):
            with redirect_stdout(StringIO()):
                main(["gains", "--moteur", "moteur_fictif", "--agents", "4", "--essais", "1"])

        self.assertEqual([appel[4] for appel in self.appels], [{}, {"payoffs": payoffs}])
