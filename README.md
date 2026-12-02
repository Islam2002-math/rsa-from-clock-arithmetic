# De l'arithmétique de l'horloge à RSA : chiffrer, signer, et pourquoi c'est sûr

Idée mathématique simple : l'arithmétique de l'horloge (modulo). Application spéciale en cybersécurité : la cryptographie à clé publique.
Un projet Python (NumPy, Matplotlib) avec une vidéo animée de 31 s.

## Le principe

- 9 h + 5 h = 14 ≡ 2 (mod 12) : on ne garde que le reste.
- RSA : n = p × q (p, q premiers secrets), φ(n) = (p−1)(q−1), e premier avec φ(n), d = e⁻¹ mod φ(n).
- Chiffrer : c = mᵉ mod n (clé publique). Déchiffrer : m = cᵈ mod n (clé privée).
- Signer : s = hᵈ mod n, vérifié par sᵉ mod n = h (h = empreinte du message).
- La sécurité repose sur la difficulté de factoriser n.

## Ce que montre la vidéo

1. L'horloge (mod 12), puis les puissances 3ᵏ mod 17 qui sautent de façon imprévisible.
2. Génération de clés pas à pas (61 × 53 = 3233, e = 17, d = 2753), puis chiffrer = nuage d'apparence aléatoire (bijection), déchiffrer = la droite y = x.
3. Chiffrer le mot « ALGER » bloc par bloc, puis signer « VIREMENT 100 » et rejeter « VIREMENT 900 ».
4. Pourquoi c'est sûr : temps de factorisation mesuré selon la taille de n, et applications.

## Auto-tests et mesures (`python rsa_toy.py`, `results/resultats.md`)

- Exemple jouet : déchiffrer(chiffrer(m)) = m pour les 3233 messages possibles ; m ↦ mᵉ mod n est une bijection ; le théorème d'Euler est vérifié pour les 3120 entiers premiers avec n.
- Clé de 512 bits (tirée avec `secrets`) : 50 messages aléatoires corrects, signature valide acceptée, message modifié rejeté.
- Clé de 64 bits : factorisée par Pollard rho en quelques dizaines de millisecondes, clé privée reconstruite.
- Temps de factorisation mesuré (Pollard rho, un cœur Python, médiane de 7 clés par taille, de 24 à 84 bits) : le temps double environ tous les 4 bits, conforme à la théorie (coût en n^(1/4)).

## Limites à connaître

- L'extrapolation (un an de calcul vers 190 bits) concerne Pollard rho sur un cœur Python. Un attaquant réel utilise de meilleurs algorithmes (crible général du corps de nombres) et du matériel puissant, ce qui est la raison de la taille minimale de 2048 bits (≈ 112 bits de sécurité selon le NIST). Cette extrapolation n'est donc pas une estimation de la sécurité de RSA-2048.
- RSA brut (sans remplissage) est faible : déterministe (même message, même chiffré) et malléable (c·2ᵉ mod n se déchiffre en 2m), tous deux vérifiés dans les auto-tests. En pratique : OAEP pour chiffrer, PSS pour signer, via une bibliothèque éprouvée.
- Le hachage de la démonstration de signature est un jouet (SHA-256 réduit modulo 3233) ; avec un n si petit, deux messages peuvent collisionner.
- Un ordinateur quantique (algorithme de Shor) casserait RSA : d'où la cryptographie post-quantique.
- Implémentation pédagogique non auditée : ne pas l'utiliser pour protéger de vraies données.

## Lancer

    pip install numpy matplotlib      # + ffmpeg installé
    python rsa_toy.py                 # auto-tests
    python rsa_toy.py measure         # mesure de la factorisation (~1 min)
    python rsa_video.py               # vidéo dans results/
