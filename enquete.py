"""Enquête (TP 4) : retrouver à qui appartient une trace de doigt.

Le programme compare une trace avec un dossier d'empreintes (une image par suspect).
Le nom du fichier est la clé de Vigenère du suspect : TILLEUL.png -> clé TILLEUL.
Si le meilleur score dépasse le seuil, sa clé déchiffre le message volé.

Dépendance : OpenCV (pip install opencv-python).
"""

import argparse
import os
import sys
from collections import namedtuple

import cv2
import numpy as np

from cryptobox import vigenere_dechiffrer

SEUIL = 0.60
ANGLES = range(-60, 61, 3)
# Les images du fichier de police font 632 pixels de haut : l'empreinte occupe
# les 560 premiers, le reste est l'étiquette « Team XX », inutile à la comparaison.
HAUTEUR_EMPREINTE = 560

# score : corrélation (1 = identique) ; angle : rotation de la trace, en degrés ;
# position : coin haut gauche du centre de la trace dans l'empreinte réduite de moitié.
Correspondance = namedtuple("Correspondance", "score angle position")


def charger(chemin):
    """Charge une image en niveaux de gris (np.fromfile accepte les chemins accentués)."""
    image = cv2.imdecode(np.fromfile(chemin, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise ValueError(f"{chemin} n'est pas une image lisible.")
    return image


def localiser(trace, empreinte):
    """Meilleure correspondance de la trace dans l'empreinte.

    C'est le programme de score de l'énoncé, qui garde aussi l'angle et la position.
    """
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = Correspondance(-1.0, 0, (0, 0))
    for angle in ANGLES:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, maximum, _, position = cv2.minMaxLoc(res)
        if maximum > meilleur.score:
            meilleur = Correspondance(maximum, angle, position)
    return meilleur


def score(trace, empreinte):
    return localiser(trace, empreinte).score


def charger_suspects(dossier):
    """Retourne {clé: empreinte} pour toutes les images PNG du dossier."""
    suspects = {}
    for fichier in sorted(os.listdir(dossier)):
        cle, extension = os.path.splitext(fichier)
        if extension.lower() == ".png":
            suspects[cle] = charger(os.path.join(dossier, fichier))[:HAUTEUR_EMPREINTE]
    if not suspects:
        raise ValueError(f"Aucune empreinte PNG dans {dossier}.")
    return suspects


def classer(trace, suspects):
    """Liste des couples (clé, correspondance), du meilleur score au plus faible."""
    resultats = [(cle, localiser(trace, empreinte)) for cle, empreinte in suspects.items()]
    return sorted(resultats, key=lambda r: r[1].score, reverse=True)


def trouver_coupable(classement, seuil=SEUIL):
    """Clé du premier suspect si son score dépasse le seuil, sinon None (faux doigt)."""
    cle, correspondance = classement[0]
    return cle if correspondance.score > seuil else None


def contour_trace(trace, correspondance):
    """Coins, dans l'empreinte d'origine, de la zone comparée et de la trace entière.

    La trace est tournée avant la comparaison : la zone comparée (son centre) est donc un
    carré droit, et le contour de la trace entière est un carré incliné.
    """
    h, w = (cote // 2 for cote in trace.shape)
    x, y = correspondance.position
    zone = np.float32([[x, y], [x + w // 2, y], [x + w // 2, y + h // 2], [x, y + h // 2]])
    M = cv2.getRotationMatrix2D((w / 2, h / 2), correspondance.angle, 1)
    coins = np.float32([[[0, 0], [w, 0], [w, h], [0, h]]])
    complet = cv2.transform(coins, M)[0] + [x - w // 4, y - h // 4]
    # Facteur 2 : la comparaison travaille sur des images réduites de moitié.
    return np.int32(np.round(zone * 2)), np.int32(np.round(complet * 2))


def annoter(trace, empreinte, correspondance):
    """Empreinte en couleur : zone comparée en rouge, contour de la trace en bleu."""
    zone, complet = contour_trace(trace, correspondance)
    # La trace peut dépasser de l'empreinte : marge blanche pour voir tout son contour.
    h, w = empreinte.shape
    x_min, y_min = complet.min(axis=0)
    x_max, y_max = complet.max(axis=0)
    marge = int(max(0, -x_min, -y_min, x_max - w, y_max - h)) + 10
    image = cv2.copyMakeBorder(empreinte, marge, marge, marge, marge, cv2.BORDER_CONSTANT, value=255)
    image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    cv2.polylines(image, [complet + marge], True, (220, 120, 0), 2, cv2.LINE_AA)
    cv2.polylines(image, [zone + marge], True, (0, 0, 230), 3, cv2.LINE_AA)
    return image


def main(argv=None):
    p = argparse.ArgumentParser(prog="enquete", description="Compare une trace avec des empreintes")
    p.add_argument("trace", help="image de la trace")
    p.add_argument("dossier", help="dossier des empreintes (CLE.png)")
    p.add_argument("-m", "--message", help="fichier du message chiffré avec Vigenère")
    p.add_argument("-s", "--seuil", type=float, default=SEUIL, help="score à dépasser (défaut : 0.60)")
    p.add_argument("-a", "--annoter", metavar="IMAGE", help="enregistre l'empreinte du coupable annotée")
    args = p.parse_args(argv)

    try:
        trace = charger(args.trace)
        suspects = charger_suspects(args.dossier)
        classement = classer(trace, suspects)
        print("Rang  Clé          Score   Angle")
        for rang, (cle, c) in enumerate(classement, 1):
            marque = "  <== dépasse le seuil" if c.score > args.seuil else ""
            print(f"{rang:>4}  {cle:<11}  {c.score:.4f}  {c.angle:>4}°{marque}")
        print()

        coupable = trouver_coupable(classement, args.seuil)
        if coupable is None:
            print(f"Aucun score ne dépasse {args.seuil:.2f} : la trace n'appartient à personne.")
            print("Réponse : INCONNU")
            return 0

        print(f"Coupable : {coupable}")
        if args.message:
            with open(args.message, encoding="utf-8") as f:
                print(f"\nMessage déchiffré :\n{vigenere_dechiffrer(f.read(), coupable).rstrip()}")
        if args.annoter:
            image = annoter(trace, suspects[coupable], classement[0][1])
            ok, donnees = cv2.imencode(".png", image)
            if not ok:
                raise ValueError("Impossible de créer l'image annotée.")
            donnees.tofile(args.annoter)
            print(f"\nImage annotée : {args.annoter}")
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Erreur : fichier inaccessible ({e.strerror}) : {e.filename}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(errors="replace")
    sys.exit(main())
