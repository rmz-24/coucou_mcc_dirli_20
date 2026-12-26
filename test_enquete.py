import os
import tempfile
import unittest

import cv2
import numpy as np

from cryptobox import vigenere_chiffrer, vigenere_dechiffrer
from enquete import (
    SEUIL, annoter, charger, charger_suspects, classer, contour_trace, localiser, score,
    trouver_coupable,
)

TRACE = "challenges/tp4/trace.png"
MESSAGE = "challenges/tp4/message.txt"
DOSSIER = "empreintes"


def fausse_empreinte(graine):
    """Texture aléatoire lissée, de la taille d'une vraie empreinte."""
    bruit = np.random.default_rng(graine).normal(size=(560, 440)).astype(np.float32)
    lisse = cv2.GaussianBlur(bruit, (0, 0), 5)
    return cv2.normalize(lisse, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)


def prelever(empreinte, centre, angle, taille=300):
    """Découpe une trace carrée autour de `centre`, tournée de `angle` degrés."""
    M = cv2.getRotationMatrix2D(centre, angle, 1)
    M[:, 2] += [taille / 2 - centre[0], taille / 2 - centre[1]]
    return cv2.warpAffine(empreinte, M, (taille, taille), borderMode=cv2.BORDER_REPLICATE)


class TestScore(unittest.TestCase):
    def setUp(self):
        self.suspects = {f"SUSPECT{g}": fausse_empreinte(g) for g in range(4)}

    def test_retrouve_coupable_angle_et_position(self):
        trace = prelever(self.suspects["SUSPECT2"], (220, 280), 30)
        classement = classer(trace, self.suspects)
        self.assertEqual(trouver_coupable(classement), "SUSPECT2")
        # La trace a été tournée de +30° : il faut la tourner de -30° pour la redresser.
        self.assertEqual(classement[0][1].angle, -30)
        zone, complet = contour_trace(trace, classement[0][1])
        for contour in (zone, complet):
            np.testing.assert_allclose(contour.mean(axis=0), (220, 280), atol=4)

    def test_classement_decroissant(self):
        classement = classer(prelever(self.suspects["SUSPECT0"], (220, 280), 0), self.suspects)
        scores = [c.score for _, c in classement]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(len(scores), 4)

    def test_faux_doigt(self):
        trace = prelever(fausse_empreinte(99), (220, 280), 15)
        self.assertIsNone(trouver_coupable(classer(trace, self.suspects)))

    def test_seuil_strict(self):
        empreinte = self.suspects["SUSPECT1"]
        classement = classer(prelever(empreinte, (220, 280), 0), {"SUSPECT1": empreinte})
        self.assertIsNone(trouver_coupable(classement, seuil=classement[0][1].score))

    def test_annotation(self):
        empreinte = self.suspects["SUSPECT0"]
        trace = prelever(empreinte, (220, 280), 0)
        image = annoter(trace, empreinte, localiser(trace, empreinte))
        self.assertEqual(image.shape[2], 3)
        self.assertTrue((image == (0, 0, 230)).all(axis=2).any())


class TestFichiers(unittest.TestCase):
    def test_nom_du_fichier_est_la_cle(self):
        with tempfile.TemporaryDirectory() as dossier:
            cv2.imencode(".png", np.zeros((632, 440), np.uint8))[1].tofile(os.path.join(dossier, "ANIS.png"))
            suspects = charger_suspects(dossier)
        self.assertEqual(list(suspects), ["ANIS"])
        self.assertEqual(suspects["ANIS"].shape, (560, 440))  # étiquette retirée

    def test_dossier_vide(self):
        with tempfile.TemporaryDirectory() as dossier, self.assertRaises(ValueError):
            charger_suspects(dossier)

    def test_image_invalide(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "X.png")
            with open(chemin, "wb") as f:
                f.write(b"pas une image")
            with self.assertRaises(ValueError):
                charger(chemin)


class TestMessage(unittest.TestCase):
    def test_retours_a_la_ligne_ignores(self):
        # Un retour à la ligne ne doit pas faire avancer la clé.
        clair = "LE CODE\nEST SECRET."
        self.assertEqual(vigenere_dechiffrer(vigenere_chiffrer(clair, "ANIS"), "ANIS"), clair)


@unittest.skipUnless(os.path.isdir(DOSSIER), "fichier de police absent (confidentiel, non versionné)")
class TestEnqueteTeam48(unittest.TestCase):
    def test_enquete(self):
        classement = classer(charger(TRACE), charger_suspects(DOSSIER))
        self.assertEqual(len(classement), 49)
        coupable = trouver_coupable(classement)
        self.assertEqual(coupable, "ROMARIN")
        self.assertLess(classement[1][1].score, SEUIL)  # un seul suspect dépasse le seuil
        with open(MESSAGE, encoding="utf-8") as f:
            clair = " ".join(vigenere_dechiffrer(f.read(), coupable).split())
        self.assertRegex(clair, r"LE CODE EST [A-Z]+\.$")

    def test_score_identique_au_programme_de_l_enonce(self):
        def score_enonce(trace, empreinte):
            t = cv2.resize(trace, None, fx=0.5, fy=0.5)
            e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
            h, w = t.shape
            meilleur = -1
            for angle in range(-60, 61, 3):
                M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
                r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
                centre = r[h//4:3*h//4, w//4:3*w//4]
                res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
                meilleur = max(meilleur, res.max())
            return meilleur

        trace = charger(TRACE)
        for cle in ("ROMARIN", "MELEZE", "SAPIN"):
            entiere = cv2.imread(os.path.join(DOSSIER, cle + ".png"), 0)  # étiquette comprise
            self.assertAlmostEqual(score(trace, entiere[:560]), score_enonce(trace, entiere), places=6)


if __name__ == "__main__":
    unittest.main()
