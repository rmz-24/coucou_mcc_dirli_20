# CryptoBox

Cipher toolbox written in pure Python 3. It uses no cryptography library: every
algorithm is coded by hand in `cryptobox.py`. The only exception is SHA-256 (TP 3, part B),
which uses the standard library module `hashlib`, as the subject asks.

TP 4 adds a separate program, `enquete.py`, which compares fingerprint images with OpenCV and
reuses the Vigenère module.

| Session | Feature |
|---------|---------|
| TP 1 | César (encrypt, decrypt, brute force), substitution, columnar transposition |
| TP 2 | Vigenère (encrypt, decrypt) and an automatic Vigenère breaker |
| TP 3 | Toy RSA (keys, encrypt, decrypt, breaker) and SHA-256 fingerprints (text, file, compare, password search) |
| TP 4 | Fingerprint investigation: score a trace against every suspect, then decrypt with the culprit's key |

## Requirements and installation

- Python 3.8 or newer. `cryptobox.py` needs nothing else (standard library only).
- `enquete.py` (TP 4) needs OpenCV: `pip install opencv-python`.

```bash
git clone https://github.com/rmz-24/coucou_mcc_dirli_20.git
cd coucou_mcc_dirli_20
python cryptobox.py --help
```

On Windows, if accented characters look wrong in the console, run `set PYTHONIOENCODING=utf-8`
(cmd) or `$env:PYTHONIOENCODING="utf-8"` (PowerShell) first.

## Usage

The tool is a command-line program: `python cryptobox.py <algorithm> <mode> <text> -k <key>`.

### César, substitution, transposition (TP 1)

```bash
python cryptobox.py cesar chiffrer BONJOUR -k 3          # ERQMRXU
python cryptobox.py cesar dechiffrer ERQMRXU -k 3        # BONJOUR
python cryptobox.py cesar brute ERQMRXU                  # prints the 25 candidates

python cryptobox.py substitution chiffrer ATTAQUE -k QWERTYUIOPASDFGHJKLZXCVBNM    # QZZQJXT
python cryptobox.py substitution dechiffrer QZZQJXT -k QWERTYUIOPASDFGHJKLZXCVBNM  # ATTAQUE

python cryptobox.py transposition chiffrer RENDEZVOUSAMIDI -k PORTE     # ESIEVMRZANOIDUD
python cryptobox.py transposition dechiffrer ESIEVMRZANOIDUD -k PORTE   # RENDEZVOUSAMIDI
```

### Vigenère (TP 2)

```bash
python cryptobox.py vigenere chiffrer "ATTAQUE A L'AUBE" -k CLE      # CEXCBYG L P'CFFG
python cryptobox.py vigenere dechiffrer "EP VAX, 14W" -k TP          # LA CLE, 14H
python cryptobox.py vigenere chiffrer "Clé à l'école" -k CLE         # accents and case are handled
```

Long texts can be read from a file with `-f`, or from standard input:

```bash
python cryptobox.py vigenere dechiffrer -f message.txt -k SECRET
type message.txt | python cryptobox.py vigenere dechiffrer -k SECRET     # Windows
cat message.txt | python cryptobox.py vigenere dechiffrer -k SECRET      # Linux / macOS
```

### Vigenère breaker (TP 2)

```bash
# Key length known (-l): prints the key and the decrypted text
python cryptobox.py vigenere casser -f challenges/tp2/casseur.txt -l 9

# Key length unknown: tries L = 2 to 10, shows a table, keeps the smallest readable one
python cryptobox.py vigenere casser -f challenges/tp2/bonus.txt

# Print only the key
python cryptobox.py vigenere casser -f challenges/tp2/bonus.txt -q
```

### Toy RSA (TP 3, part A)

```bash
# Build the keys from p, q and e: prints n, φ, d
python cryptobox.py rsa cles -p 5 -q 11 -e 3                 # n = 55, φ = 40, d = 27

# Encrypt a number or a word (one number per letter, A = 0 ... Z = 25) with the public key (n, e)
python cryptobox.py rsa chiffrer 9 -n 55 -e 3                # 14
python cryptobox.py rsa chiffrer BSD -n 55 -e 3              # 1 2 27

# Decrypt with the private key (n, d): prints the numbers and the word
python cryptobox.py rsa dechiffrer "1 2 27" -n 55 -d 27      # BSD

# p, q, e can replace n / d in chiffrer and dechiffrer: the keys are built first
python cryptobox.py rsa chiffrer 65 -p 61 -q 53 -e 17        # 2790

# Break RSA from the public key only: finds p and q, then φ and d, then decrypts
python cryptobox.py rsa casser "9208 5233 8084 1542 8292 4470 4122 8292" -n 12877 -e 17
```

### SHA-256 fingerprints (TP 3, part B)

```bash
python cryptobox.py sha256 texte abc                         # ba7816bf...f20015ad
python cryptobox.py sha256 texte ""                          # e3b0c442...7852b855 (empty text)
python cryptobox.py sha256 fichier report.pdf                # fingerprint of a file
python cryptobox.py sha256 comparer report.pdf copy.pdf      # Identiques / Modifiés
python cryptobox.py sha256 motdepasse <fingerprint>          # tries AAAA ... ZZZZ
```

### Fingerprint investigation (TP 4)

The police file is confidential, so it is not in this repository. Download
`empreintes_TP4_equipes.zip` from the course platform and extract it into `empreintes/`
(one image per suspect, named after the suspect's key: `TILLEUL.png`).

```bash
# Rank all the suspects
python enquete.py challenges/tp4/trace.png empreintes

# Also decrypt the stolen message with the culprit's key
python enquete.py challenges/tp4/trace.png empreintes -m challenges/tp4/message.txt

# Also save the culprit's fingerprint with the position of the trace
python enquete.py challenges/tp4/trace.png empreintes -a docs/empreinte_annotee.png
```

`-s` changes the threshold (0.60 by default). If no score is above it, the program prints
`INCONNU` and decrypts nothing.

## How the algorithms work

All functions are in `cryptobox.py`. Letters are mapped to numbers with `A = 0, B = 1, ..., Z = 25`.

### Text preparation

- `normaliser(texte)`: uppercase, accents removed, and every non-letter removed. TP 1 uses it
  (`Rendez-vous à midi` becomes `RENDEZVOUSAMIDI`).
- `preparer(texte)`: uppercase and accents removed, but spaces, digits and punctuation are kept.
  Vigenère uses it (`Clé à l'école` becomes `CLE A L'ECOLE`). Accents are removed by Unicode
  decomposition (NFD): `é` becomes `e` + a combining accent, and the accent is dropped.

### César

`C = (M + k) mod 26`. Decryption is encryption with `-k`. The brute force decrypts with each
key `k = 1 ... 25` and lists the results; the reader picks the readable one.

### Substitution

The key is a 26-letter alphabet. The letter at index `i` of the alphabet is replaced by the
letter at index `i` of the key (A by the 1st letter, B by the 2nd...). Decryption looks up the
position of the letter in the key. The key is checked: exactly 26 letters, each one once.

### Columnar transposition

1. The message is written in rows under the keyword. The last row is padded with `X`.
2. Columns are numbered by the alphabetical order of the keyword letters (with repeated
   letters, the leftmost column comes first).
3. Each column is read top to bottom, in that order.

Decryption computes the number of rows, cuts the ciphertext back into columns, puts each column
back at its original place, and reads row by row.

### Vigenère

Each letter is shifted by the matching key letter: `C = (M + K) mod 26` to encrypt,
`M = (C - K) mod 26` to decrypt. The code follows the TP conventions:

- the text is first passed through `preparer` (uppercase, no accents);
- spaces, digits and punctuation are copied unchanged;
- the key position only advances on letters. A counter `i` is incremented only when the current
  character is a letter, and the key letter used is `cle[i % len(cle)]`.

Encryption and decryption share one function `_vigenere(texte, cle, sens)`, with `sens = +1` or `-1`.

### Vigenère breaker, key length known (`vigenere_casser`)

In French, `E` is by far the most frequent letter (about 17 %). With a key of length `L`, all
letters at positions `j, j+L, j+2L...` are shifted by the same key letter, so each column is a
simple César cipher.

1. Keep only the letters of the ciphertext (`normaliser`).
2. Cut them into `L` columns: column `j` is `lettres[j::L]`.
3. In each column, find the most frequent letter: it is an encrypted `E`.
4. Shift = that letter − `E` (mod 26, so a negative value gets +26). The key letter is the letter
   of rank shift.
5. Join the `L` key letters: this is the key. The text is then decrypted with the Vigenère module.

The method needs a long enough text (several hundred words), so each column has enough letters
for `E` to stand out.

### Vigenère breaker, key length unknown (bonus)

The breaker tries every length `L = 2 ... 10`. For each one it finds a key with the method above,
decrypts the text, and measures how French the result looks:

- **French score** (`score_francais`): chi-squared distance between the letter frequencies of
  the decrypted text and the reference French frequencies, divided by the number of letters.
  Real French scores close to 0 (about 0.01 to 0.03). A wrong key scores several units.
- The chosen length is the **smallest `L` whose score is below 0.2** (`SEUIL_LISIBLE`). Multiples
  of the right length (2L, 3L...) also give readable text, which is why the smallest one is kept.
- The table also shows the average **index of coincidence** (IC) of the columns: about 0.074 for
  French, 0.038 for random letters. It is shown for information only. The IC alone can be fooled:
  with key `SOLEIL` and `L = 3`, the middle column gets the same shift (`L`) twice, so the average
  IC looks French although the text is not readable. The French score of the decrypted text does
  not have this problem.

### Toy RSA (TP 3, part A)

Everything is coded by hand, without `pow(m, e, n)` and without any RSA library, exactly as the
subject describes. The functions are in the "RSA jouet" section of `cryptobox.py`.

- **Keys** (`generer_cles(p, q, e)`): `n = p × q`, `φ = (p − 1) × (q − 1)`, then `d`. The function
  refuses `n ≤ 25`, because every letter (0 to 25) must be smaller than `n`.
- **Check e** (`e_valide(e, φ)`): a loop tries every `k` from 2 to `e`. If one `k` divides both `e`
  and `φ`, `e` is refused (it has a common divisor with `φ`, so no `d` exists).
- **Find d** (`trouver_d(e, φ)`): try `d = 1, 2, 3...` until `(e × d) mod φ = 1`.
- **Modular power** (`puissance_mod(m, e, n)`): `r = 1`, then repeat `e` times `r = (r × m) mod n`.
  Taking `mod n` at every step keeps the numbers small (always below `n × m`).
- **Encrypt / decrypt**: `c = puissance_mod(m, e, n)` and `m = puissance_mod(c, d, n)`.
- **Words** (`rsa_chiffrer_mot`, `rsa_dechiffrer_mot`): the word goes through `normaliser`, each
  letter becomes its rank (`A = 0 ... Z = 25`) and is encrypted alone, so an 8-letter word gives
  8 numbers. On decryption, each number gives back a rank, which becomes a letter again. A result
  above 25 means the key is wrong, and the program says so.

Why it works: `e × d = 1 + k × φ`, so `(m^e)^d = m × (m^φ)^k`, and Euler's theorem gives
`m^φ mod n = 1`. Decrypting therefore gives back `m`.

**Breaking RSA** (`factoriser(n)`, `rsa_casser(n, e)`): with only the public key `(n, e)`, the
program tries the divisors `k = 2, 3, 4...` of `n`. The first one that divides `n` is `p`, and
`q = n / p`. Trying up to `k × k ≤ n` is enough, because the smaller factor is at most `√n`.
It then computes `φ` and `d` like above and decrypts with the private key. This only works
because `n` is tiny: a real RSA `n` has more than 600 digits and cannot be factored this way.

### SHA-256 fingerprints (TP 3, part B)

These functions use `hashlib`, from the Python standard library:

- `sha256_texte(texte)`: the text is encoded in UTF-8, then `hashlib.sha256(...).hexdigest()`
  gives the fingerprint as 64 hexadecimal characters.
- `sha256_fichier(chemin)`: the file is opened in binary mode and read in 64 KiB blocks, each
  block is added with `update()`. The whole file is never loaded in memory, so large files work.
- `comparer_fichiers(f1, f2)`: compares the two fingerprints. Same fingerprint: the files are
  identical. Different fingerprint: the file was modified. Changing even one byte changes the
  whole fingerprint.
- `retrouver_mot_de_passe(empreinte)` (bonus): a fingerprint cannot be reversed, but there are
  only 26⁴ = 456 976 passwords of 4 capital letters. `itertools.product` generates `AAAA`,
  `AAAB` ... `ZZZZ` in order; the program computes the fingerprint of each one and stops when it
  matches. It takes less than a second.

### Fingerprint investigation (TP 4)

- **Score** (`localiser`, `score`): the program given in the subject. Both images are reduced by
  half. The trace is rotated from -60° to +60° in steps of 3°. For each angle, its central part
  (half the width, half the height) slides over the fingerprint, and
  `cv2.matchTemplate(..., TM_CCOEFF_NORMED)` measures the correlation at every position: 1 means
  identical, 0 means unrelated. The score is the best value over all angles and positions. Only
  the centre is used, because the grey background of the USB stick would distort the score.
- **Position**: `localiser` also keeps the angle and the position of the best match. The score is
  unchanged, and a test checks it against the subject's own code.
- **Ranking** (`charger_suspects`, `classer`): every PNG of the folder is loaded in greyscale, the
  "Team XX" label under the fingerprint is cut off, and suspects are sorted by score.
- **Decision** (`trouver_coupable`): the first suspect is the culprit only if the score is strictly
  above the threshold. Otherwise the function returns `None` (false finger).
- **Decryption**: the culprit's file name is the key, passed to `vigenere_dechiffrer` (TP 2). Line
  breaks and punctuation do not advance the key.
- **Annotation** (`contour_trace`, `annoter`): the corners of the trace go through the same rotation
  as the trace, are moved to the matched position, then multiplied by 2 to undo the reduction.

## Screenshots

Vigenère with the TP examples and the short flag message:

![Vigenère examples](docs/vigenere_exemples.svg)

Breaker with a known key length (9):

![Breaker, key length 9](docs/casseur.svg)

Breaker with an unknown key length (bonus):

![Breaker, unknown key length](docs/bonus.svg)

Toy RSA with the TP examples:

![RSA examples](docs/rsa_exemples.svg)

The two RSA flags (private key given, then public key only):

![RSA flags](docs/rsa_flags.svg)

SHA-256: TP examples, file fingerprint, file comparison and password search (bonus):

![SHA-256](docs/sha256.svg)

Fingerprint investigation (ranking shortened, decrypted message left out on purpose):

![Investigation](docs/enquete.svg)

Unit tests:

![Tests](docs/tests.svg)

## Tests

```bash
python -m unittest -v
```

`test_cryptobox.py` covers the examples of both subjects, encrypt/decrypt round trips, `X`
padding, repeated keyword letters, accents, invalid keys, the breaker on a 500-word French text
encrypted with several keys (lengths 3 to 10), length detection, the three TP 2 challenges, all
the TP 3 RSA and SHA-256 examples, invalid `e` and too small `n`, file comparison, and the three
TP 3 challenges.

`test_enquete.py` covers TP 4 with generated textures: the right suspect, angle and position are
found, an unknown finger is rejected, and unreadable files are reported. The tests on the real
suspects are skipped when the `empreintes/` folder is absent.

## Project structure

```
cryptobox.py          all the algorithms and the command-line interface
enquete.py            TP 4 program: fingerprint comparison, decryption, annotation
test_cryptobox.py     unit tests of cryptobox.py
test_enquete.py       unit tests of enquete.py
challenges/tp2/       TP 2 ciphertexts (flag message, breaker text, bonus text)
challenges/tp3/       TP 3 data (RSA private key + message, public key + message, password fingerprint)
challenges/tp4/       TP 4 data (trace, stolen message)
docs/                 screenshots used in this README
instructions_tp1.md   TP 1 subject
instructions_tp2.md   TP 2 subject
instructions_tp3.md   TP 3 subject
```

## Challenge results (group 48)

### TP 1: three-layer message

Ciphertext `IDADCFGWGDTD`, encrypted with substitution (`OXNKQBTYURPADGCFHIZSWJMVLE`), then
transposition (`POULET`), then César (unknown k). Layers are removed in reverse order, testing
every César key:

```bash
for k in $(seq 1 25); do
  t=$(python cryptobox.py cesar dechiffrer IDADCFGWGDTD -k $k)
  t=$(python cryptobox.py transposition dechiffrer $t -k POULET)
  echo "$k $(python cryptobox.py substitution dechiffrer $t -k OXNKQBTYURPADGCFHIZSWJMVLE)"
done
```

Only `k = 6` gives readable text: `LUCIOLESBBBB` (the `BBBB` is the `X` padding mapped back
through the substitution). Flag: `BSD{LUCIOLES}`.

### TP 2: Vigenère

| Question | Command | Result |
|----------|---------|--------|
| Vigenère flag (key `KJAMIT`) | `python cryptobox.py vigenere dechiffrer RUGXRVNJ -k KJAMIT` | `BSD{HLGLJCDA}` |
| Breaker flag (L = 9) | `python cryptobox.py vigenere casser -f challenges/tp2/casseur.txt -l 9` | `BSD{SFTAUMNJS}` |
| Bonus (L unknown) | `python cryptobox.py vigenere casser -f challenges/tp2/bonus.txt` | L = 7, `BSD{MUNOIHH}` |

The breaker text decrypts to a French text about the sea (`LA MER CHANGE DE COULEUR SELON
L'HEURE...`), and the bonus text to one about a grandmother's garden (`LE JARDIN DE MA
GRAND-MERE ETAIT UN MONDE A PART...`).

### TP 3: toy RSA and SHA-256

| Question | Command | Result |
|----------|---------|--------|
| RSA flag (private key `n = 5371`, `d = 2487`) | `python cryptobox.py rsa dechiffrer "793 4328 2306 3760 2907 824 4477 3050" -n 5371 -d 2487` | `BSD{DESTQZCK}` |
| Broken RSA flag (public key `n = 12877`, `e = 17`) | `python cryptobox.py rsa casser "9208 5233 8084 1542 8292 4470 4122 8292" -n 12877 -e 17` | `BSD{TNQMFKPF}` |
| Bonus (SHA-256 of a 4-letter password) | `python cryptobox.py sha256 motdepasse 57f9a6963541aded2dd0302e293cc9b24c6943ee2bca1800b8496049ab4d4933` | `BSD{PMIX}` |

Breaking the public key: `12877 = 79 × 163`, so `φ = 78 × 162 = 12636` and
`d = 7433` (`17 × 7433 mod 12636 = 1`).

### TP 4: the investigation (team 48)

**Culprit: team 17, key `ROMARIN`, score 0.6981.** This is the only score above the threshold of
**0.60**. Decrypting the stolen message with this key gives a readable French sentence ending
with "LE CODE EST ...", which confirms the result. The code itself is not written here: run the
command with `-m` to get it.

#### All the scores

Threshold: **0.60**, the value given in the subject. It falls in the empty gap between the culprit
(0.70) and the second suspect (0.48), so the decision does not depend on its exact value.
"Angle" is the rotation applied to the trace for its best match.

| Rank | Team | Key | Score | Angle | Above 0.60 |
|---:|---:|---|---:|---:|---|
| 1 | 17 | ROMARIN | 0.6981 | -30° | **yes** |
| 2 | 45 | MELEZE | 0.4791 | -42° | no |
| 3 | 13 | GINGEMBRE | 0.4507 | -30° | no |
| 4 | 33 | TULIPE | 0.4473 | -33° | no |
| 5 | 28 | BAMBOU | 0.4243 | -30° | no |
| 6 | 48 | TILLEUL | 0.4051 | -42° | no |
| 7 | 41 | CYPRES | 0.4043 | -51° | no |
| 8 | 40 | PEUPLIER | 0.4028 | -30° | no |
| 9 | 39 | BOULEAU | 0.3874 | -24° | no |
| 10 | 47 | HETRE | 0.3812 | -57° | no |
| 11 | 32 | PIVOINE | 0.3798 | -27° | no |
| 12 | 18 | BASILIC | 0.3663 | -30° | no |
| 13 | 42 | SEQUOIA | 0.3652 | -60° | no |
| 14 | 34 | GLYCINE | 0.3632 | -60° | no |
| 15 | 23 | CERISIER | 0.3590 | -21° | no |
| 16 | 25 | FRAMBOISE | 0.3588 | -45° | no |
| 17 | 29 | LILAS | 0.3509 | -45° | no |
| 18 | 31 | MIMOSA | 0.3498 | -36° | no |
| 19 | 51 | CUMIN | 0.3439 | -60° | no |
| 20 | 50 | CORIANDRE | 0.3433 | -42° | no |
| 21 | 20 | POIVRIER | 0.3376 | -45° | no |
| 22 | 49 | PIMENT | 0.3213 | -27° | no |
| 23 | 2 | SAFRAN | 0.3120 | -57° | no |
| 24 | 24 | NOYER | 0.3112 | -54° | no |
| 25 | 30 | JASMIN | 0.3057 | -48° | no |
| 26 | 1 | CITRON | 0.2900 | -6° | no |
| 27 | 14 | VANILLE | 0.2855 | -27° | no |
| 28 | 35 | ORCHIDEE | 0.2854 | -24° | no |
| 29 | 21 | AMANDE | 0.2848 | -60° | no |
| 30 | 15 | MUSCADE | 0.2738 | -21° | no |
| 31 | 11 | FIGUIER | 0.2724 | -51° | no |
| 32 | 38 | ERABLE | 0.2722 | -60° | no |
| 33 | 3 | TAMARIN | 0.2690 | -45° | no |
| 34 | 26 | MYRTILLE | 0.2667 | -60° | no |
| 35 | 46 | FUSAIN | 0.2653 | -27° | no |
| 36 | 19 | ORANGER | 0.2622 | -42° | no |
| 37 | 52 | ANIS | 0.2619 | -54° | no |
| 38 | 10 | LAVANDE | 0.2559 | -15° | no |
| 39 | 43 | ACACIA | 0.2471 | -39° | no |
| 40 | 22 | PECHER | 0.2464 | -30° | no |
| 41 | 4 | OLIVIER | 0.2417 | -60° | no |
| 42 | 8 | PLATANE | 0.2360 | -42° | no |
| 43 | 27 | COTON | 0.2354 | -18° | no |
| 44 | 9 | CANNELLE | 0.2285 | 60° | no |
| 45 | 36 | SAPIN | 0.2227 | -42° | no |
| 46 | 37 | CHENE | 0.2223 | -60° | no |
| 47 | 5 | MENTHE | 0.2202 | -36° | no |
| 48 | 44 | EBENE | 0.2200 | -60° | no |
| 49 | 7 | NOISETTE | 0.2110 | -60° | no |

#### The trap: a false twin

Our trap is the **false twin**, not the false finger: one score is above 0.60, so the trace does
belong to someone in the class.

The closest look-alike by score is **team 45 (`MELEZE`)**, second with 0.4791. It was in our own
notebook, so it was the best suspect until we had the other teams' fingerprints. To the eye it is
convincing: like `ROMARIN`, it is a loop with its core near the centre and its delta (the small
triangle where ridges meet) at the lower left, and the ridges above the core curve the same way.
Team 13 (`GINGEMBRE`, 0.4507) has the same general shape too. The subject does not name the twin:
we identify it from the scores and from this visual comparison.

What gives the twin away:

- **The score is too low.** 0.48 is under the threshold and 0.22 below the culprit. The general flow of
  the ridges is enough to reach 0.4 to 0.5, but not 0.60.
- **The details do not match.** With `ROMARIN`, the ridge endings and forks visible in the trace fall
  on the same endings and forks in the fingerprint. With `MELEZE`, only the direction and spacing
  of the ridges agree.

The lesson: never accuse the best score of an incomplete list. With our notebook alone, `MELEZE`
came first, and only the threshold showed that the culprit was still missing.

#### Bonus: where the trace was taken

![Culprit's fingerprint with the position of the trace](docs/empreinte_annotee.png)

Fingerprint of team 17. **Red**: the central part of the trace, the one compared by the score.
**Blue**: the outline of the whole trace image, tilted because the finger was rotated by about 30°
on the USB stick. The trace comes from the top of the finger, above the core of the loop, slightly
to the right. The blue outline goes past the finger because the trace image also contains the
grey background of the stick.
