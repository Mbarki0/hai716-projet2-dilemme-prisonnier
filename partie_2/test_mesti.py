import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from partie_2 import lancer_mesti
from partie_2.lancer_mesti import main, mesurer
from partie_2.moteur import BLEU, ROUGE, ResultatSimulation, majorite_simple


def resultat(converged, rounds, winner, rouges_depart, n=4, libres=None,
             couleur_libres=None, inactifs=()):
    return ResultatSimulation(
        converged=converged, rounds=rounds, winner=winner,
        couleurs_finales=[], rouges_par_tour=[rouges_depart],
        gains_totaux=[0] * n, accord_libres=libres,
        couleur_libres=couleur_libres, inactifs_par_tour=list(inactifs))


class TestMesurer(unittest.TestCase):
    def test_comptes_et_majorite_initiale(self):
        faux = {
            0: resultat(True, 5, ROUGE, 3, libres=5, couleur_libres=ROUGE),
            1: resultat(True, 7, ROUGE, 1, libres=7, couleur_libres=ROUGE),
            2: resultat(True, 0, BLEU, 2, libres=0, couleur_libres=BLEU),  # égalité
            3: resultat(False, 50, None, 2, inactifs=(2, 0)),
        }
        with patch.object(lancer_mesti, "simulate",
                          lambda regle, n, g, t, **o: faux[g]):
            b = mesurer(majorite_simple, range(4), 4, 50)
        self.assertEqual((b.essais, b.accords, b.rouges, b.bleus), (4, 3, 2, 1))
        self.assertEqual(b.durees, [5, 7, 0])
        # Graine 0 : 3 rouges sur 4, rouge gagne ; graine 1 : 1 rouge, rouge
        # gagne quand même ; graine 2 : départ à égalité, exclue.
        self.assertEqual((b.majorite_initiale_gagne, b.accords_sans_egalite), (1, 2))
        self.assertEqual((b.accords_libres, b.libres_rouges), (3, 2))
        self.assertEqual(b.inactifs_moyens, 1.0)

    def test_mesure_reelle_reproductible(self):
        a = mesurer(majorite_simple, range(5), 8, 50)
        b = mesurer(majorite_simple, range(5), 8, 50)
        self.assertEqual(a, b)


class TestLanceur(unittest.TestCase):
    def lancer(self, *args):
        sortie = StringIO()
        with redirect_stdout(sortie):
            main(list(args))
        return sortie.getvalue()

    def test_les_trois_experiences_s_executent(self):
        for exp in ("base", "tetus", "voisinage"):
            texte = self.lancer(exp, "--agents", "8", "--essais", "2", "--tours", "20")
            self.assertIn("Majorité simple", texte)
            self.assertIn("accords", texte)
        self.assertIn("accord des non-têtus",
                      self.lancer("tetus", "--agents", "8", "--essais", "1", "--tours", "5"))
        self.assertIn("grille : 2x4",
                      self.lancer("voisinage", "--agents", "8", "--essais", "1", "--tours", "5"))

    def test_parametres_invalides(self):
        with redirect_stdout(StringIO()), patch("sys.stderr", StringIO()):
            with self.assertRaises(SystemExit):
                main(["base", "--agents", "7"])


if __name__ == "__main__":
    unittest.main()
