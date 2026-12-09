"""CryptoBox - outils de chiffrement.

TP 1 : César, substitution, transposition par colonnes.
TP 2 : Vigenère et casseur de Vigenère.
TP 3 : RSA jouet (codé à la main, sans pow) et empreintes SHA-256 (hashlib).

Les chiffrements classiques travaillent sur des lettres majuscules A-Z.
Aucune bibliothèque de cryptographie n'est utilisée, sauf hashlib pour SHA-256.
"""

import argparse
import hashlib
import itertools
import sys
import unicodedata

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ---------------------------------------------------------------------------
# Normalisation
# ---------------------------------------------------------------------------

def normaliser(texte):
    """Met en majuscules, retire accents, espaces et tout caractère hors A-Z."""
    sans_accents = unicodedata.normalize("NFD", texte)
    sans_accents = "".join(c for c in sans_accents if unicodedata.category(c) != "Mn")
    return "".join(c for c in sans_accents.upper() if c in ALPHABET)


# ---------------------------------------------------------------------------
# César : C = (M + k) mod 26
# ---------------------------------------------------------------------------

def cesar_chiffrer(message, k):
    message = normaliser(message)
    return "".join(ALPHABET[(ALPHABET.index(c) + k) % 26] for c in message)


def cesar_dechiffrer(chiffre, k):
    return cesar_chiffrer(chiffre, -k)


def cesar_force_brute(chiffre):
    """Retourne la liste des couples (k, texte) pour les 25 clés k = 1..25."""
    return [(k, cesar_dechiffrer(chiffre, k)) for k in range(1, 26)]


# ---------------------------------------------------------------------------
# Substitution : A -> cle[0], B -> cle[1], ...
# ---------------------------------------------------------------------------

def verifier_cle_substitution(cle):
    cle = normaliser(cle)
    if len(cle) != 26 or set(cle) != set(ALPHABET):
        raise ValueError("La clé de substitution doit contenir les 26 lettres, chacune une seule fois.")
    return cle


def substitution_chiffrer(message, cle):
    cle = verifier_cle_substitution(cle)
    message = normaliser(message)
    return "".join(cle[ALPHABET.index(c)] for c in message)


def substitution_dechiffrer(chiffre, cle):
    cle = verifier_cle_substitution(cle)
    chiffre = normaliser(chiffre)
    return "".join(ALPHABET[cle.index(c)] for c in chiffre)


# ---------------------------------------------------------------------------
# Transposition par colonnes
# ---------------------------------------------------------------------------

def ordre_colonnes(mot_cle):
    """Indices des colonnes dans l'ordre de lecture (ordre alphabétique du mot-clé).

    En cas de lettres répétées, la colonne la plus à gauche passe en premier.
    """
    mot_cle = normaliser(mot_cle)
    if not mot_cle:
        raise ValueError("Le mot-clé de transposition ne peut pas être vide.")
    return sorted(range(len(mot_cle)), key=lambda i: (mot_cle[i], i))


def transposition_chiffrer(message, mot_cle):
    message = normaliser(message)
    ordre = ordre_colonnes(mot_cle)
    n = len(ordre)
    if len(message) % n:
        message += "X" * (n - len(message) % n)
    lignes = [message[i:i + n] for i in range(0, len(message), n)]
    return "".join("".join(ligne[col] for ligne in lignes) for col in ordre)


def transposition_dechiffrer(chiffre, mot_cle):
    chiffre = normaliser(chiffre)
    ordre = ordre_colonnes(mot_cle)
    n = len(ordre)
    if len(chiffre) % n:
        raise ValueError("La longueur du texte chiffré doit être un multiple de la longueur du mot-clé.")
    nb_lignes = len(chiffre) // n
    colonnes = [None] * n
    for rang, col in enumerate(ordre):
        colonnes[col] = chiffre[rang * nb_lignes:(rang + 1) * nb_lignes]
    return "".join(colonnes[c][r] for r in range(nb_lignes) for c in range(n))


# ---------------------------------------------------------------------------
# Vigenère (TP 2)
# ---------------------------------------------------------------------------

def preparer(texte):
    """Majuscules et accents retirés, mais espaces, chiffres et ponctuation conservés.

    Exemple : "Clé à l'école" -> "CLE A L'ECOLE".
    """
    decompose = unicodedata.normalize("NFD", texte)
    sans_accents = "".join(c for c in decompose if unicodedata.category(c) != "Mn")
    return sans_accents.upper().replace("Œ", "OE").replace("Æ", "AE")


def _vigenere(texte, cle, sens):
    cle = normaliser(cle)
    if not cle:
        raise ValueError("La clé de Vigenère doit contenir au moins une lettre.")
    resultat = []
    i = 0  # position dans la clé : n'avance que sur les lettres
    for c in preparer(texte):
        if c in ALPHABET:
            decalage = ALPHABET.index(cle[i % len(cle)])
            resultat.append(ALPHABET[(ALPHABET.index(c) + sens * decalage) % 26])
            i += 1
        else:
            resultat.append(c)
    return "".join(resultat)


def vigenere_chiffrer(message, cle):
    return _vigenere(message, cle, +1)


def vigenere_dechiffrer(chiffre, cle):
    return _vigenere(chiffre, cle, -1)


def colonnes(texte, longueur):
    """Découpe les lettres du texte en `longueur` colonnes (lettres 1, 1+L, 1+2L... puis 2, 2+L...)."""
    lettres = normaliser(texte)
    return [lettres[i::longueur] for i in range(longueur)]


def lettre_plus_frequente(texte):
    """Lettre la plus fréquente ; en cas d'égalité, la première dans l'alphabet."""
    comptes = [texte.count(l) for l in ALPHABET]
    return ALPHABET[comptes.index(max(comptes))]


def vigenere_casser(chiffre, longueur):
    """Retrouve la clé d'un texte français chiffré par Vigenère, connaissant sa longueur.

    Dans chaque colonne, la lettre la plus fréquente est supposée être un E chiffré :
    décalage = lettre - E (mod 26), et la lettre de clé est celle de rang décalage.
    """
    if longueur < 1:
        raise ValueError("La longueur de clé doit être au moins 1.")
    cle = ""
    for col in colonnes(chiffre, longueur):
        if not col:
            raise ValueError("Texte trop court pour cette longueur de clé.")
        decalage = (ALPHABET.index(lettre_plus_frequente(col)) - ALPHABET.index("E")) % 26
        cle += ALPHABET[decalage]
    return cle


def indice_coincidence(texte):
    """Probabilité que deux lettres tirées au hasard soient identiques.

    Environ 0,074 pour du français, 0,038 pour des lettres aléatoires.
    """
    n = len(texte)
    if n < 2:
        return 0.0
    return sum(texte.count(l) * (texte.count(l) - 1) for l in ALPHABET) / (n * (n - 1))


# Fréquences des lettres en français (en %), pour juger si un texte est « lisible ».
FREQUENCES_FR = {
    "A": 8.15, "B": 0.97, "C": 3.15, "D": 3.73, "E": 17.39, "F": 1.12, "G": 0.97,
    "H": 0.85, "I": 7.31, "J": 0.45, "K": 0.02, "L": 5.69, "M": 2.87, "N": 7.12,
    "O": 5.28, "P": 2.80, "Q": 1.21, "R": 6.64, "S": 8.14, "T": 7.22, "U": 6.38,
    "V": 1.64, "W": 0.03, "X": 0.41, "Y": 0.28, "Z": 0.15,
}

# Un texte français donne un score proche de 0 ; un texte mal déchiffré, plusieurs unités.
SEUIL_LISIBLE = 0.2


def score_francais(texte):
    """Distance du khi-deux (normalisée par la longueur) entre le texte et le français."""
    lettres = normaliser(texte)
    n = len(lettres)
    if n == 0:
        return float("inf")
    score = 0.0
    for l in ALPHABET:
        attendu = n * FREQUENCES_FR[l] / 100
        score += (lettres.count(l) - attendu) ** 2 / attendu
    return score / n


def vigenere_candidats(chiffre, l_min=2, l_max=10):
    """Pour chaque longueur L : (L, IC moyen des colonnes, clé, score français, aperçu)."""
    resultats = []
    for L in range(l_min, l_max + 1):
        ic = sum(indice_coincidence(c) for c in colonnes(chiffre, L)) / L
        cle = vigenere_casser(chiffre, L)
        clair = vigenere_dechiffrer(chiffre, cle)
        apercu = " ".join(clair.split())[:60]
        resultats.append((L, ic, cle, score_francais(clair), apercu))
    return resultats


def vigenere_longueur_probable(chiffre, l_min=2, l_max=10):
    """Plus petite longueur L dont le texte déchiffré est lisible (score français < seuil).

    Si aucune ne passe le seuil, on garde celle qui a le meilleur score.
    """
    candidats = vigenere_candidats(chiffre, l_min, l_max)
    for L, _, _, score, _ in candidats:
        if score < SEUIL_LISIBLE:
            return L
    return min(candidats, key=lambda c: c[3])[0]


# ---------------------------------------------------------------------------
# RSA jouet (TP 3, partie A) : tout est codé à la main
# ---------------------------------------------------------------------------

def e_valide(e, phi):
    """Vrai si aucun nombre de 2 à e ne divise à la fois e et phi."""
    if e < 2:
        return False
    for k in range(2, e + 1):
        if e % k == 0 and phi % k == 0:
            return False
    return True


def trouver_d(e, phi):
    """Essaie d = 1, 2, 3... jusqu'à ce que (e × d) mod phi = 1."""
    if not e_valide(e, phi):
        raise ValueError(f"e = {e} n'est pas valide : e et φ = {phi} ont un diviseur commun.")
    d = 1
    while (e * d) % phi != 1:
        d += 1
    return d


def generer_cles(p, q, e):
    """Fabrique les clés à partir de p, q et e : retourne (n, phi, d)."""
    n = p * q
    phi = (p - 1) * (q - 1)
    if n <= 25:
        raise ValueError(f"n = {n} : il faut n > 25 pour chiffrer les lettres A = 0 … Z = 25.")
    d = trouver_d(e, phi)
    return n, phi, d


def puissance_mod(m, e, n):
    """r = 1, puis répéter e fois : r = (r × m) mod n."""
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def rsa_chiffrer(m, e, n):
    return puissance_mod(m, e, n)


def rsa_dechiffrer(c, d, n):
    return puissance_mod(c, d, n)


def rsa_chiffrer_mot(mot, e, n):
    """Chaque lettre (A = 0 … Z = 25) est chiffrée seule : un nombre par lettre."""
    if n <= 25:
        raise ValueError("Il faut n > 25.")
    return [rsa_chiffrer(ALPHABET.index(c), e, n) for c in normaliser(mot)]


def rsa_dechiffrer_mot(nombres, d, n):
    """Déchiffre une suite de nombres (un par lettre) et retourne le mot."""
    mot = ""
    for c in nombres:
        m = rsa_dechiffrer(c, d, n)
        if m > 25:
            raise ValueError(f"{c} se déchiffre en {m}, qui n'est pas une lettre (0-25) : mauvaise clé ?")
        mot += ALPHABET[m]
    return mot


def factoriser(n):
    """Trouve p et q en essayant les diviseurs de n : 2, 3, 4…"""
    k = 2
    while k * k <= n:
        if n % k == 0:
            return k, n // k
        k += 1
    raise ValueError(f"n = {n} n'a pas de diviseur : impossible de le factoriser.")


def rsa_casser(n, e):
    """À partir de la clé publique (n, e) seule : retourne (p, q, phi, d)."""
    p, q = factoriser(n)
    phi = (p - 1) * (q - 1)
    d = trouver_d(e, phi)
    return p, q, phi, d


# ---------------------------------------------------------------------------
# Empreintes SHA-256 (TP 3, partie B) : bibliothèque standard hashlib
# ---------------------------------------------------------------------------

def sha256_texte(texte):
    """Empreinte SHA-256 (hexadécimal) d'un texte encodé en UTF-8."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin, taille_bloc=65536):
    """Empreinte SHA-256 d'un fichier, lu en binaire par blocs (fonctionne pour les gros fichiers)."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(taille_bloc), b""):
            h.update(bloc)
    return h.hexdigest()


def comparer_fichiers(chemin1, chemin2):
    """Vrai si les deux fichiers ont la même empreinte (identiques), faux s'ils diffèrent."""
    return sha256_fichier(chemin1) == sha256_fichier(chemin2)


def retrouver_mot_de_passe(empreinte, longueur=4):
    """Essaie AAAA, AAAB… jusqu'à ZZZZ et retourne le mot qui a la même empreinte (ou None)."""
    empreinte = empreinte.strip().lower()
    for lettres in itertools.product(ALPHABET, repeat=longueur):
        mot = "".join(lettres)
        if sha256_texte(mot) == empreinte:
            return mot
    return None


# ---------------------------------------------------------------------------
# Interface en ligne de commande
# ---------------------------------------------------------------------------

def lire_texte(args):
    if args.fichier:
        with open(args.fichier, encoding="utf-8") as f:
            return f.read()
    if args.texte is None or args.texte == "-":
        return sys.stdin.read()
    return args.texte


def construire_parser():
    p = argparse.ArgumentParser(prog="cryptobox", description="CryptoBox - outils de chiffrement classiques")
    sous = p.add_subparsers(dest="algo", required=True)

    c = sous.add_parser("cesar", help="Chiffrement de César")
    c.add_argument("mode", choices=["chiffrer", "dechiffrer", "brute"])
    c.add_argument("texte")
    c.add_argument("-k", "--cle", type=int, help="clé (0-25), inutile en mode brute")

    s = sous.add_parser("substitution", help="Substitution mono-alphabétique")
    s.add_argument("mode", choices=["chiffrer", "dechiffrer"])
    s.add_argument("texte")
    s.add_argument("-k", "--cle", required=True, help="alphabet de 26 lettres")

    t = sous.add_parser("transposition", help="Transposition par colonnes")
    t.add_argument("mode", choices=["chiffrer", "dechiffrer"])
    t.add_argument("texte")
    t.add_argument("-k", "--cle", required=True, help="mot-clé")

    v = sous.add_parser("vigenere", help="Chiffrement de Vigenère et casseur")
    v.add_argument("mode", choices=["chiffrer", "dechiffrer", "casser"])
    v.add_argument("texte", nargs="?", help="texte (ou '-' / rien pour lire l'entrée standard)")
    v.add_argument("-f", "--fichier", help="lire le texte dans un fichier")
    v.add_argument("-k", "--cle", help="clé (chiffrer / dechiffrer)")
    v.add_argument("-l", "--longueur", type=int,
                   help="longueur de la clé (casser) ; absente = essai de L = 2 à 10")
    v.add_argument("-q", "--quiet", action="store_true", help="casser : n'afficher que la clé")

    r = sous.add_parser("rsa", help="RSA jouet (une lettre = un nombre)")
    r.add_argument("mode", choices=["cles", "chiffrer", "dechiffrer", "casser"])
    r.add_argument("donnees", nargs="?",
                   help="chiffrer : un nombre ou un mot ; dechiffrer / casser : nombres séparés par des espaces")
    r.add_argument("-p", type=int, help="premier nombre premier")
    r.add_argument("-q", type=int, help="second nombre premier")
    r.add_argument("-e", type=int, help="exposant public")
    r.add_argument("-d", type=int, help="exposant privé")
    r.add_argument("-n", type=int, help="module n = p × q")

    h = sous.add_parser("sha256", help="Empreintes SHA-256")
    h.add_argument("mode", choices=["texte", "fichier", "comparer", "motdepasse"])
    h.add_argument("valeurs", nargs="*",
                   help="texte : le texte ; fichier : un chemin ; comparer : deux chemins ; "
                        "motdepasse : l'empreinte à retrouver")

    return p


def afficher(texte):
    """Affiche un texte sans ajouter de ligne vide s'il finit déjà par un retour à la ligne."""
    print(texte, end="" if texte.endswith("\n") else "\n")


def commande_vigenere(args):
    texte = lire_texte(args)
    if args.mode in ("chiffrer", "dechiffrer"):
        if not args.cle:
            print("Erreur : la clé -k est requise.", file=sys.stderr)
            return 1
        f = vigenere_chiffrer if args.mode == "chiffrer" else vigenere_dechiffrer
        afficher(f(texte, args.cle))
        return 0

    if args.longueur:
        L = args.longueur
    else:
        L = vigenere_longueur_probable(texte)
        if not args.quiet:
            print("Longueur inconnue : essai de L = 2 à 10")
            print(f"  {'L':>2}  {'IC moyen':>8}  {'score FR':>8}  {'clé':<10}  début du texte déchiffré")
            for l, ic, cle, score, apercu in vigenere_candidats(texte):
                marque = " <==" if l == L else ""
                print(f"  {l:>2}  {ic:8.4f}  {score:8.3f}  {cle:<10}  {apercu[:36]}{marque}")
            print()
    cle = vigenere_casser(texte, L)
    if args.quiet:
        print(cle)
        return 0
    print(f"Longueur : {L}")
    print(f"Clé      : {cle}")
    print()
    afficher(vigenere_dechiffrer(texte, cle))
    return 0


def lire_nombres(donnees):
    if not donnees:
        raise ValueError("Donnez les nombres chiffrés, par exemple \"1 2 27\".")
    try:
        return [int(x) for x in donnees.replace(",", " ").split()]
    except ValueError:
        raise ValueError("Le message chiffré doit être une suite de nombres séparés par des espaces.")


def afficher_mot(nombres, d, n):
    clairs = [rsa_dechiffrer(c, d, n) for c in nombres]
    print("Nombres : " + " ".join(str(m) for m in clairs))
    if all(m <= 25 for m in clairs):
        print("Mot     : " + "".join(ALPHABET[m] for m in clairs))


def commande_rsa(args):
    if args.mode == "casser":
        if args.n is None or args.e is None:
            raise ValueError("casser demande la clé publique -n et -e.")
        p, q, phi, d = rsa_casser(args.n, args.e)
        print(f"p = {p}, q = {q}  (n = {p} × {q} = {args.n})")
        print(f"φ = ({p} - 1) × ({q} - 1) = {phi}")
        print(f"d = {d}  (vérification : {args.e} × {d} mod {phi} = {(args.e * d) % phi})")
        if args.donnees:
            afficher_mot(lire_nombres(args.donnees), d, args.n)
        return 0

    # Clés : soit p, q, e (on calcule n, φ et d), soit n et e / d donnés directement.
    n, d = args.n, args.d
    if args.p is not None or args.q is not None:
        if None in (args.p, args.q, args.e):
            raise ValueError("Donnez -p, -q et -e ensemble.")
        n, phi, d = generer_cles(args.p, args.q, args.e)
        print(f"n = {args.p} × {args.q} = {n}")
        print(f"φ = ({args.p} - 1) × ({args.q} - 1) = {phi}")
        print(f"e = {args.e} (valide)")
        print(f"d = {d}  ({args.e} × {d} mod {phi} = 1)")
        print(f"Clé publique (n, e) = ({n}, {args.e}), clé privée (n, d) = ({n}, {d})")
    elif args.mode == "cles":
        raise ValueError("cles demande -p, -q et -e.")

    if args.mode == "chiffrer":
        if n is None or args.e is None:
            raise ValueError("chiffrer demande la clé publique : -n et -e (ou -p, -q, -e).")
        texte = (args.donnees or "").strip()
        if not texte:
            raise ValueError("Donnez un nombre ou un mot à chiffrer.")
        if texte.replace(" ", "").isdigit():
            nombres = [rsa_chiffrer(int(x), args.e, n) for x in texte.split()]
        else:
            nombres = rsa_chiffrer_mot(texte, args.e, n)
        print("Chiffré : " + " ".join(str(c) for c in nombres))
    elif args.mode == "dechiffrer":
        if n is None or d is None:
            raise ValueError("dechiffrer demande la clé privée : -n et -d (ou -p, -q, -e).")
        afficher_mot(lire_nombres(args.donnees), d, n)
    return 0


def commande_sha256(args):
    v = args.valeurs
    if args.mode == "texte":
        # Sans argument (ou avec ""), on calcule l'empreinte du texte vide.
        print(sha256_texte(" ".join(v)))
    elif args.mode == "fichier":
        if len(v) != 1:
            raise ValueError("Donnez un chemin de fichier.")
        print(f"{sha256_fichier(v[0])}  {v[0]}")
    elif args.mode == "comparer":
        if len(v) != 2:
            raise ValueError("Donnez deux chemins de fichiers.")
        h1, h2 = sha256_fichier(v[0]), sha256_fichier(v[1])
        print(f"{h1}  {v[0]}")
        print(f"{h2}  {v[1]}")
        print("Identiques" if h1 == h2 else "Modifiés (empreintes différentes)")
    else:
        if len(v) != 1:
            raise ValueError("Donnez l'empreinte SHA-256 à retrouver.")
        mot = retrouver_mot_de_passe(v[0])
        if mot is None:
            print("Aucun mot de 4 lettres majuscules (AAAA à ZZZZ) n'a cette empreinte.")
            return 1
        print(f"Mot de passe : {mot}")
    return 0


def main(argv=None):
    args = construire_parser().parse_args(argv)
    try:
        if args.algo == "cesar":
            if args.mode == "brute":
                for k, texte in cesar_force_brute(args.texte):
                    print(f"k={k:2d} : {texte}")
                return 0
            if args.cle is None:
                print("Erreur : la clé -k est requise.", file=sys.stderr)
                return 1
            f = cesar_chiffrer if args.mode == "chiffrer" else cesar_dechiffrer
            print(f(args.texte, args.cle))
        elif args.algo == "vigenere":
            return commande_vigenere(args)
        elif args.algo == "rsa":
            return commande_rsa(args)
        elif args.algo == "sha256":
            return commande_sha256(args)
        elif args.algo == "substitution":
            f = substitution_chiffrer if args.mode == "chiffrer" else substitution_dechiffrer
            print(f(args.texte, args.cle))
        else:
            f = transposition_chiffrer if args.mode == "chiffrer" else transposition_dechiffrer
            print(f(args.texte, args.cle))
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Erreur : impossible de lire le fichier ({e.strerror}) : {e.filename}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Évite un plantage si la console ne sait pas afficher φ ou × (caractère remplacé par « ? »).
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(errors="replace")
    sys.exit(main())
