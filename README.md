# CryptoBox

Cipher toolbox written in pure Python 3. It uses no cryptography library: every
algorithm is coded by hand in `cryptobox.py`. The only exception is SHA-256 (TP 3, part B),
which uses the standard library module `hashlib`, as the subject asks.

| Session | Feature |
|---------|---------|
| TP 1 | César (encrypt, decrypt, brute force), substitution, columnar transposition |
| TP 2 | Vigenère (encrypt, decrypt) and an automatic Vigenère breaker |
| TP 3 | Toy RSA (keys, encrypt, decrypt, breaker) and SHA-256 fingerprints (text, file, compare, password search) |

## Requirements and installation

- Python 3.8 or newer. Nothing to install (standard library only).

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

## Project structure

```
cryptobox.py          all the algorithms and the command-line interface
test_cryptobox.py     unit tests
challenges/tp2/       TP 2 ciphertexts (flag message, breaker text, bonus text)
challenges/tp3/       TP 3 data (RSA private key + message, public key + message, password fingerprint)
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
