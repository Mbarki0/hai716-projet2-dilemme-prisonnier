import random
import unittest

from partie_2.moteur import (BLEU, MEMOIRE_REFERENCE, ROUGE, _paires,
                             dimensions_grille, voisins,
                             preparer_gains_asymetriques,
                             majorite_simple, recompense_cumulee, simulate)

RNG = random.Random(0)


def copier_partenaire(memoire, couleur, rng):
    """Règle témoin locale : reprend la couleur du dernier partenaire."""
    return memoire[-1][1] if memoire else couleur


class TestRegles(unittest.TestCase):
    def test_majorite_suit_les_partenaires(self):
        m = [(BLEU, ROUGE, -1), (BLEU, ROUGE, -1), (BLEU, BLEU, 1)]
        self.assertEqual(majorite_simple(m, BLEU, RNG), ROUGE)

    def test_majorite_garde_sa_couleur_si_egalite_ou_vide(self):
        self.assertEqual(majorite_simple([], BLEU, RNG), BLEU)
        m = [(BLEU, ROUGE, -1), (BLEU, BLEU, 1)]
        self.assertEqual(majorite_simple(m, BLEU, RNG), BLEU)

    def test_recompense_change_si_autre_couleur_rapporte_plus(self):
        # Rouge : +1 ; bleu : -1 -1 = -2. L'agent bleu passe au rouge.
        m = [(ROUGE, ROUGE, 1), (BLEU, ROUGE, -1), (BLEU, ROUGE, -1)]
        self.assertEqual(recompense_cumulee(m, BLEU, RNG), ROUGE)

    def test_recompense_compte_ses_propres_gains_pas_les_partenaires(self):
        # Trois partenaires rouges, mais le bleu a rapporté plus : l'agent
        # reste bleu, alors que la majorité simple passerait au rouge.
        m = [(BLEU, BLEU, 1), (BLEU, ROUGE, -1), (ROUGE, ROUGE, 1),
             (ROUGE, ROUGE, -5), (BLEU, ROUGE, 3)]
        self.assertEqual(recompense_cumulee(m, BLEU, RNG), BLEU)
        self.assertEqual(majorite_simple(m, BLEU, RNG), ROUGE)

    def test_recompense_garde_sa_couleur_en_cas_d_egalite(self):
        m = [(ROUGE, ROUGE, 1), (BLEU, BLEU, 1)]
        self.assertEqual(recompense_cumulee(m, ROUGE, RNG), ROUGE)
        self.assertEqual(recompense_cumulee(m, BLEU, RNG), BLEU)
        self.assertEqual(recompense_cumulee([], BLEU, RNG), BLEU)

    def test_recompense_quitte_une_couleur_qui_perd(self):
        # Couleur jamais essayée = 0, couleur actuelle négative : on change.
        self.assertEqual(recompense_cumulee([(ROUGE, BLEU, -1)], ROUGE, RNG), BLEU)


def bareme(accord, desaccord):
    return {(ROUGE, ROUGE): (accord, accord), (BLEU, BLEU): (accord, accord),
            (ROUGE, BLEU): (desaccord, desaccord),
            (BLEU, ROUGE): (desaccord, desaccord)}


class TestBareme(unittest.TestCase):
    """Effet du barème sur la récompense cumulée (voir sa docstring)."""

    def trajectoires(self, regle, payoffs, graines=range(30)):
        return [simulate(regle, 20, g, 100, payoffs=payoffs).rouges_par_tour
                for g in graines]

    def test_bareme_symetrique_equivaut_a_la_majorite(self):
        for payoffs in (bareme(1, -1), bareme(2, -2)):
            self.assertEqual(self.trajectoires(majorite_simple, payoffs),
                             self.trajectoires(recompense_cumulee, payoffs))

    def test_desaccord_nul_fige_la_recompense_cumulee(self):
        for t in self.trajectoires(recompense_cumulee, bareme(1, 0)):
            self.assertEqual(len(set(t)), 1)

    def test_bareme_retenu_distingue_les_deux_regles(self):
        self.assertNotEqual(self.trajectoires(majorite_simple, None),
                            self.trajectoires(recompense_cumulee, None))


class TestSimulation(unittest.TestCase):
    def test_meme_graine_memes_couleurs_et_memes_paires(self):
        a = simulate(majorite_simple, 20, 7, 50)
        b = simulate(recompense_cumulee, 20, 7, 50)
        self.assertEqual(a.rouges_par_tour[0], b.rouges_par_tour[0])
        self.assertEqual(simulate(majorite_simple, 20, 7, 50),
                         simulate(majorite_simple, 20, 7, 50))

    def test_unanimite_au_depart_comptee_au_tour_0(self):
        for graine in range(200):
            r = simulate(majorite_simple, 2, graine, 5)
            if r.rouges_par_tour[0] in (0, 2):
                self.assertEqual((r.converged, r.rounds), (True, 0))
                self.assertEqual(r.winner, ROUGE if r.rouges_par_tour[0] else BLEU)
                return
        self.fail("aucune population unanime au départ")

    def test_copie_du_partenaire_conserve_le_nombre_de_rouges(self):
        # Mise à jour simultanée : un duo rouge-bleu échange ses couleurs.
        for graine in range(20):
            r = simulate(copier_partenaire, 20, graine, 100)
            self.assertEqual(len(set(r.rouges_par_tour)), 1)
            if 0 < r.rouges_par_tour[0] < 20:
                self.assertFalse(r.converged)
                self.assertIsNone(r.winner)
                self.assertEqual(r.rounds, 100)

    def test_la_regle_ne_recoit_que_sa_memoire_bornee(self):
        vus = []

        def espion(memoire, couleur, rng):
            vus.append((memoire, couleur))
            return couleur

        simulate(espion, 4, 0, 15, memory_len=3)
        for memoire, couleur in vus:
            self.assertIsInstance(memoire, tuple)
            self.assertLessEqual(len(memoire), 3)
            self.assertEqual(memoire[-1][0], couleur)   # ma couleur ce tour
        self.assertEqual(len(vus), 4 * 15)

    def test_memoire_de_reference_par_defaut(self):
        tailles = []
        simulate(lambda m, c, r: tailles.append(len(m)) or c, 4, 0, 30)
        self.assertEqual(max(tailles), MEMOIRE_REFERENCE)

    def test_gains_individuels_dans_la_bonne_memoire(self):
        # Agent 0 préfère rouge, agent 1 préfère bleu. Accord : 3 si la
        # couleur convient, 2 sinon ; désaccord : 0.
        prefs = {0: ROUGE, 1: BLEU}

        def gains(i, j, ci, cj):
            if ci != cj:
                return 0, 0
            return (3 if ci == prefs[i] else 2), (3 if cj == prefs[j] else 2)

        def fige(memoire, couleur, rng):
            return couleur

        vus = set()
        for graine in range(50):
            r = simulate(fige, 2, graine, 4, payoffs=gains, jusqu_au_bout=True)
            depart = r.couleurs_finales
            if depart[0] != depart[1]:
                attendu = [0, 0]
            elif depart[0] == ROUGE:
                attendu = [12, 8]
            else:
                attendu = [8, 12]
            self.assertEqual(r.gains_totaux, attendu)
            vus.add(tuple(depart))
        self.assertGreaterEqual(len(vus), 3)

    def test_preparer_gains_asymetriques_lie_les_preferences_aux_agents(self):
        def calcul(ca, cb, pa, pb):
            if ca != cb:
                return 0, 0
            return (3 if ca == pa else 2), (3 if cb == pb else 2)

        gains = preparer_gains_asymetriques((ROUGE, BLEU), calcul)
        self.assertEqual(gains(0, 1, ROUGE, ROUGE), (3, 2))
        self.assertEqual(gains(1, 0, ROUGE, ROUGE), (2, 3))
        self.assertEqual(gains(0, 1, ROUGE, BLEU), (0, 0))
        with self.assertRaises(ValueError):
            simulate(lambda m, c, r: c, 4, 0, 1, payoffs=gains)

    def test_gains_par_dictionnaire(self):
        table = {(ROUGE, ROUGE): (5, 5), (BLEU, BLEU): (5, 5),
                 (ROUGE, BLEU): (0, 7), (BLEU, ROUGE): (7, 0)}
        for graine in range(20):
            r = simulate(lambda m, c, rng: c, 2, graine, 1, payoffs=table,
                         jusqu_au_bout=True)
            ca, cb = r.couleurs_finales
            self.assertEqual(tuple(r.gains_totaux), table[(ca, cb)])

    def test_tetus_ne_changent_pas(self):
        r = simulate(majorite_simple, 20, 1, 200,
                     tetus={ROUGE: 2, BLEU: 2})
        self.assertEqual(r.couleurs_finales[:4], [ROUGE, ROUGE, BLEU, BLEU])
        self.assertFalse(r.converged)       # têtus opposés : unanimité impossible

    def test_tetus_ne_changent_pas_les_couleurs_des_autres(self):
        sans = simulate(majorite_simple, 20, 5, 0)
        avec = simulate(majorite_simple, 20, 5, 0, tetus={ROUGE: 3})
        self.assertEqual(sans.couleurs_finales[3:], avec.couleurs_finales[3:])

    def test_grille_torique_4_voisins(self):
        self.assertEqual(dimensions_grille(20), (4, 5))
        v = voisins(20, "grille")
        self.assertEqual(v[0], [1, 4, 5, 15])          # droite, gauche, bas, haut
        self.assertTrue(all(len(x) == 4 for x in v))
        self.assertTrue(all(i in v[j] for i in range(20) for j in v[i]))
        self.assertEqual(voisins(6, "anneau")[0], [1, 5])

    def test_voisinage_n_apparie_que_des_voisins_libres(self):
        for nom in ("grille", "anneau"):
            v = voisins(20, nom)
            rng = random.Random(0)
            for _ in range(50):
                paires = _paires(20, rng, v)
                joueurs = [k for p in paires for k in p]
                self.assertEqual(len(joueurs), len(set(joueurs)))
                for i, j in paires:
                    self.assertIn(j, v[i])
                # Un agent seul n'a plus aucun voisin libre.
                for i in set(range(20)) - set(joueurs):
                    self.assertTrue(all(k in joueurs for k in v[i]))

    def test_agent_inactif_ne_joue_ni_ne_decide(self):
        appels = []

        def espion(memoire, couleur, rng):
            appels.append(len(memoire))
            return couleur

        r = simulate(espion, 20, 3, 30, voisinage="anneau", jusqu_au_bout=True)
        self.assertEqual(len(r.inactifs_par_tour), 30)
        self.assertGreater(sum(r.inactifs_par_tour), 0)
        self.assertEqual(len(appels), 20 * 30 - sum(r.inactifs_par_tour))
        self.assertEqual(simulate(espion, 20, 3, 5, jusqu_au_bout=True).inactifs_par_tour,
                         [0] * 5)

    def test_paires_melangees_couvrent_toute_la_population(self):
        paires = _paires(20, random.Random(1), None)
        self.assertEqual(sorted(k for p in paires for k in p), list(range(20)))

    def test_parametres_invalides(self):
        with self.assertRaises(ValueError):
            simulate(majorite_simple, 5, 0, 10)
        with self.assertRaises(ValueError):
            simulate(majorite_simple, 4, 0, 10, memory_len=0)
        with self.assertRaises(ValueError):
            simulate(lambda m, c, r: "vert", 4, 0, 1)
        with self.assertRaises(ValueError):
            simulate(majorite_simple, 4, 0, 1, voisinage="etoile")


if __name__ == "__main__":
    unittest.main()
