import tempfile
import unittest

from cryptobox import (
    cesar_chiffrer, cesar_dechiffrer, cesar_force_brute,
    substitution_chiffrer, substitution_dechiffrer,
    transposition_chiffrer, transposition_dechiffrer,
    normaliser, preparer,
    vigenere_chiffrer, vigenere_dechiffrer, vigenere_casser,
    vigenere_longueur_probable, indice_coincidence,
    e_valide, trouver_d, generer_cles, puissance_mod, rsa_chiffrer, rsa_dechiffrer,
    rsa_chiffrer_mot, rsa_dechiffrer_mot, factoriser, rsa_casser,
    sha256_texte, sha256_fichier, comparer_fichiers, retrouver_mot_de_passe,
)

CLE_SUB = "QWERTYUIOPASDFGHJKLZXCVBNM"


class TestCesar(unittest.TestCase):
    def test_exemple(self):
        self.assertEqual(cesar_chiffrer("BONJOUR", 3), "ERQMRXU")

    def test_aller_retour(self):
        for k in range(26):
            self.assertEqual(cesar_dechiffrer(cesar_chiffrer("ZEBRAXYZ", k), k), "ZEBRAXYZ")

    def test_force_brute(self):
        resultats = cesar_force_brute("ERQMRXU")
        self.assertEqual(len(resultats), 25)
        self.assertIn((3, "BONJOUR"), resultats)


class TestSubstitution(unittest.TestCase):
    def test_exemple(self):
        self.assertEqual(substitution_chiffrer("ATTAQUE", CLE_SUB), "QZZQJXT")

    def test_dechiffrer(self):
        self.assertEqual(substitution_dechiffrer("QZZQJXT", CLE_SUB), "ATTAQUE")

    def test_cle_invalide(self):
        with self.assertRaises(ValueError):
            substitution_chiffrer("A", "ABC")


class TestTransposition(unittest.TestCase):
    def test_exemple(self):
        self.assertEqual(transposition_chiffrer("RENDEZVOUSAMIDI", "PORTE"), "ESIEVMRZANOIDUD")

    def test_dechiffrer(self):
        self.assertEqual(transposition_dechiffrer("ESIEVMRZANOIDUD", "PORTE"), "RENDEZVOUSAMIDI")

    def test_bourrage_x(self):
        chiffre = transposition_chiffrer("BONJOUR", "PORTE")
        self.assertEqual(len(chiffre), 10)
        self.assertEqual(transposition_dechiffrer(chiffre, "PORTE"), "BONJOURXXX")

    def test_lettres_repetees(self):
        self.assertEqual(transposition_dechiffrer(transposition_chiffrer("ATTAQUEALAUBE", "ALLER"), "ALLER")[:13],
                         "ATTAQUEALAUBE")


class TestNormalisation(unittest.TestCase):
    def test_accents_espaces(self):
        self.assertEqual(normaliser("Rendez-vous à midi"), "RENDEZVOUSAMIDI")


import os

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "challenges", "tp2")


def lire(nom):
    with open(os.path.join(DOSSIER, nom), encoding="utf-8") as f:
        return f.read()


# Texte français d'environ 500 mots : le texte bonus déchiffré.
TEXTE_FR = vigenere_dechiffrer(lire("bonus.txt"), "MUNOIHH")


class TestVigenere(unittest.TestCase):
    def test_exemples(self):
        self.assertEqual(vigenere_chiffrer("ATTAQUE A L'AUBE", "CLE"), "CEXCBYG L P'CFFG")
        self.assertEqual(vigenere_chiffrer("LA CLE, 14H", "TP"), "EP VAX, 14W")

    def test_dechiffrer(self):
        self.assertEqual(vigenere_dechiffrer("CEXCBYG L P'CFFG", "CLE"), "ATTAQUE A L'AUBE")
        self.assertEqual(vigenere_dechiffrer("EP VAX, 14W", "TP"), "LA CLE, 14H")

    def test_preparer(self):
        self.assertEqual(preparer("Clé à l'école"), "CLE A L'ECOLE")

    def test_accents_minuscules(self):
        self.assertEqual(vigenere_chiffrer("attaque à l'aube", "cle"), "CEXCBYG L P'CFFG")

    def test_cle_vide(self):
        with self.assertRaises(ValueError):
            vigenere_chiffrer("ABC", "123")


class TestChallenge(unittest.TestCase):
    def test_flag_vigenere(self):
        self.assertEqual(vigenere_dechiffrer(lire("flag_vigenere.txt").strip(), "KJAMIT"), "HLGLJCDA")

    def test_flag_casseur(self):
        self.assertEqual(vigenere_casser(lire("casseur.txt"), 9), "SFTAUMNJS")

    def test_flag_bonus(self):
        chiffre = lire("bonus.txt")
        L = vigenere_longueur_probable(chiffre)
        self.assertEqual(L, 7)
        self.assertEqual(vigenere_casser(chiffre, L), "MUNOIHH")


class TestCasseur(unittest.TestCase):
    def test_casser_longueur_connue(self):
        for cle in ("CLE", "SOLEIL", "CRYPTOBOX", "ABCDEFGHIJ"):
            chiffre = vigenere_chiffrer(TEXTE_FR, cle)
            self.assertEqual(vigenere_casser(chiffre, len(cle)), cle)

    def test_longueur_inconnue(self):
        for cle in ("SOLEIL", "CRYPTOBOX", "MER"):
            chiffre = vigenere_chiffrer(TEXTE_FR, cle)
            self.assertEqual(vigenere_longueur_probable(chiffre), len(cle))

    def test_indice_coincidence(self):
        self.assertGreater(indice_coincidence(normaliser(TEXTE_FR)), 0.065)
        self.assertLess(indice_coincidence("ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 4), 0.04)


class TestRSA(unittest.TestCase):
    def test_cles_5_11_3(self):
        self.assertEqual(generer_cles(5, 11, 3), (55, 40, 27))

    def test_chiffrer_dechiffrer_9(self):
        self.assertEqual(rsa_chiffrer(9, 3, 55), 14)
        self.assertEqual(rsa_dechiffrer(14, 27, 55), 9)

    def test_chiffrer_bsd(self):
        self.assertEqual(rsa_chiffrer_mot("BSD", 3, 55), [1, 2, 27])
        self.assertEqual(rsa_dechiffrer_mot([1, 2, 27], 27, 55), "BSD")

    def test_cles_61_53_17(self):
        n, _, d = generer_cles(61, 53, 17)
        self.assertEqual((n, d), (3233, 2753))
        self.assertEqual(rsa_chiffrer(65, 17, 3233), 2790)
        self.assertEqual(rsa_dechiffrer(2790, 2753, 3233), 65)

    def test_puissance_mod(self):
        self.assertEqual(puissance_mod(7, 0, 13), 1)
        self.assertEqual(puissance_mod(2, 10, 1000), 24)

    def test_e_invalide(self):
        self.assertFalse(e_valide(4, 40))   # 2 divise 4 et 40
        self.assertTrue(e_valide(3, 40))
        with self.assertRaises(ValueError):
            trouver_d(5, 40)

    def test_n_trop_petit(self):
        with self.assertRaises(ValueError):
            generer_cles(2, 5, 3)

    def test_aller_retour_alphabet(self):
        n, _, d = generer_cles(61, 53, 17)
        self.assertEqual(rsa_dechiffrer_mot(rsa_chiffrer_mot(ALPHABET_TEST, 17, n), d, n), ALPHABET_TEST)

    def test_factoriser(self):
        self.assertEqual(factoriser(55), (5, 11))
        self.assertEqual(factoriser(3233), (53, 61))
        self.assertEqual(rsa_casser(3233, 17), (53, 61, 3120, 2753))


class TestSHA256(unittest.TestCase):
    def test_exemples(self):
        self.assertEqual(sha256_texte("abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(sha256_texte(""),
                         "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(sha256_texte("BSD"),
                         "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93")

    def test_fichiers(self):
        with tempfile.TemporaryDirectory() as dossier:
            f1, f2, f3 = (os.path.join(dossier, nom) for nom in ("a.txt", "b.txt", "c.txt"))
            for chemin, contenu in ((f1, b"abc"), (f2, b"abc"), (f3, b"abd")):
                with open(chemin, "wb") as f:
                    f.write(contenu)
            self.assertEqual(sha256_fichier(f1), sha256_texte("abc"))
            self.assertTrue(comparer_fichiers(f1, f2))
            self.assertFalse(comparer_fichiers(f1, f3))

    def test_mot_de_passe(self):
        self.assertEqual(retrouver_mot_de_passe(sha256_texte("CODE")), "CODE")
        self.assertIsNone(retrouver_mot_de_passe("0" * 64, longueur=2))


class TestChallengeTP3(unittest.TestCase):
    def test_flag_rsa(self):
        chiffre = [793, 4328, 2306, 3760, 2907, 824, 4477, 3050]
        self.assertEqual(rsa_dechiffrer_mot(chiffre, 2487, 5371), "DESTQZCK")

    def test_flag_casse_rsa(self):
        p, q, _, d = rsa_casser(12877, 17)
        self.assertEqual((p, q, d), (79, 163, 7433))
        chiffre = [9208, 5233, 8084, 1542, 8292, 4470, 4122, 8292]
        self.assertEqual(rsa_dechiffrer_mot(chiffre, d, 12877), "TNQMFKPF")

    def test_bonus_mot_de_passe(self):
        empreinte = "57f9a6963541aded2dd0302e293cc9b24c6943ee2bca1800b8496049ab4d4933"
        self.assertEqual(retrouver_mot_de_passe(empreinte), "PMIX")


ALPHABET_TEST = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


if __name__ == "__main__":
    unittest.main()
