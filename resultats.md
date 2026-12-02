# Auto-tests (python rsa_toy.py)

1. Exemple jouet n = 61 x 53 = 3233, e = 17, d = 2753 (e·d = 46801 = 15·3120 + 1)
   - déchiffrer(chiffrer(m)) = m pour les 3233/3233 messages m dans [0, n)
   - m -> m^e mod n est une bijection : 3233 images distinctes sur 3233
   - théorème d'Euler a^φ(n) ≡ 1 (mod n) vérifié pour les 3120/3120 a premiers avec n
2. Clé de 512 bits (secrets) : 50 messages aléatoires
   - chiffrement/déchiffrement : 50/50 corrects
   - signature valide acceptée : True ; message modifié accepté : False
3. Faiblesses du RSA brut (sans OAEP) : à ne jamais utiliser tel quel
   - déterministe : le même message donne toujours le même chiffré
   - malléable : c·2^e mod n se déchiffre en 2·m sans connaître la clé privée
4. Clé de 64 bits : facteurs retrouvés par Pollard rho en 17.9 ms, clé privée d reconstruite

# Mesure du temps de factorisation (Pollard rho, 1 cœur Python)

| bits | médiane (s) | max sur 7 clés (s) |
|---|---|---|
| 24 | 0.0000 | 0.0000 |
| 28 | 0.0000 | 0.0001 |
| 32 | 0.0001 | 0.0001 |
| 36 | 0.0001 | 0.0002 |
| 40 | 0.0002 | 0.0004 |
| 44 | 0.0004 | 0.0008 |
| 48 | 0.0005 | 0.0016 |
| 52 | 0.0015 | 0.0028 |
| 56 | 0.0019 | 0.0037 |
| 60 | 0.0066 | 0.0156 |
| 64 | 0.0108 | 0.0361 |
| 68 | 0.0179 | 0.0595 |
| 72 | 0.0635 | 0.1136 |
| 76 | 0.0775 | 0.1424 |
| 80 | 0.2585 | 0.5237 |
| 84 | 0.2964 | 0.6805 |

Pente : 0.248 (log2 du temps par bit), soit un temps doublé tous les 4.0 bits (ajustement sur les tailles ≥ 60 bits).
