TP 3 · CryptoBox, brique 3 : RSA jouet et empreintes SHA-256

Ce TP ajoute deux modules à votre outil CryptoBox : un RSA jouet codé à la main (partie A), puis des empreintes SHA-256 (partie B). Continuez dans le même langage. L'interface et l'organisation du code sont libres.

Votre sujet, en dessous, contient trois questions indépendantes les unes des autres. Résolvez-les avec votre propre outil : à la main ou avec un site en ligne, ça ne compte pas.
Partie A · RSA jouet

Codez RSA à la main, sans bibliothèque RSA ni fonction de puissance modulaire toute faite (pas de pow(m, e, n) en Python par exemple).

    Fabriquer les clés : à partir de p, q et e, calculer n = p × q, φ = (p − 1) × (q − 1), puis d.
    Vérifier e : aucun nombre de 2 à e ne doit diviser à la fois e et φ.
    Trouver d : essayer d = 1, 2, 3… jusqu'à ce que (e × d) mod φ = 1.
    puissance_mod(m, e, n) : r = 1, puis répéter e fois : r = (r × m) mod n.
    Chiffrer : c = puissance_mod(m, e, n). Déchiffrer : m = puissance_mod(c, d, n).

Conventions pour les mots

    A = 0, B = 1 … Z = 25
    Chaque lettre est chiffrée seule : un mot de 8 lettres donne 8 nombres
    Il faut n > 25

Testez votre module avec ces exemples

    p = 5, q = 11, e = 3 donne n = 55, φ = 40, d = 27
    Chiffrer 9 donne 14, déchiffrer 14 donne 9
    Chiffrer BSD donne 1 2 27
    p = 61, q = 53, e = 17 donne n = 3233, d = 2753
    Chiffrer 65 donne 2790

Partie B · Empreintes SHA-256

Ici, utilisez la bibliothèque standard de votre langage : hashlib (Python), MessageDigest (Java), crypto (Node), SHA256 (C#).

    Calculer l'empreinte SHA-256 d'un texte
    Calculer l'empreinte SHA-256 d'un fichier
    Comparer deux fichiers : identiques ou modifiés ?

Testez votre module avec ces exemples

    abc donne ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
    le texte vide donne e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
    BSD donne 49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93

Le challenge

Les trois questions sont indépendantes : vous pouvez les faire dans l'ordre que vous voulez.

    Flag RSA : votre sujet donne une clé privée (n, d) et un message chiffré, une suite de nombres (un par lettre). Déchiffrez-le avec votre module : le mot obtenu est votre flag.
    Flag casse RSA : votre sujet ne donne que la clé publique (n, e) et un message chiffré. Trouvez p et q en essayant les diviseurs de n (2, 3, 4…), calculez φ puis d, et déchiffrez. Le mot obtenu est votre flag.
    Bonus · mot de passe : votre sujet donne l'empreinte SHA-256 d'un mot de passe de 4 lettres majuscules. Sur votre machine, votre programme essaie AAAA, AAAB… jusqu'à ZZZZ et garde celui qui a la même empreinte. Le mot de passe trouvé est votre flag.

Répondez avec le mot seul, ou au format BSD{MOT}.
Barème sur 20

    Flag RSA : 4 points
    Flag casse RSA : 5 points
    Code · RSA jouet : 3 points
    Code · empreintes SHA-256 : 4 points
    README : 4 points
    Bonus · mot de passe retrouvé : +2 points

À rendre avant la séance 4

    Les trois flags, ici
    Le code des parties A et B, rendu comme en séance 1
    Un README : comment lancer votre outil, comment vos algorithmes sont codés, comment ils fonctionnent, et des captures d'écran si possible

Un flag sans code ne compte pas.

Début de la séance 4 : 2 binômes tirés au sort présentent leur travail en partage d'écran.

Sujet du groupe 48

Flag RSA · clé privée : n = 5371, d = 2487

Message chiffré (un nombre par lettre, A = 0 … Z = 25) :

793 4328 2306 3760 2907 824 4477 3050

Flag casse RSA · clé publique seulement : n = 12877, e = 17

Message chiffré (un nombre par lettre, A = 0 … Z = 25) :

9208 5233 8084 1542 8292 4470 4122 8292

Bonus · mot de passe · empreinte SHA-256 d'un mot de passe de 4 lettres majuscules :

57f9a6963541aded2dd0302e293cc9b24c6943ee2bca1800b8496049ab4d4933

