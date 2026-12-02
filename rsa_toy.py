#!/usr/bin/env python3
"""
De l'arithmétique de l'horloge (modulo) à RSA : chiffrement, signature et pourquoi factoriser est dur.

RSA "brut" (textbook) à but pédagogique : sans remplissage OAEP/PSS, il est NON sûr en pratique.

Usage : python rsa_toy.py            (auto-tests)
        python rsa_toy.py measure    (mesure du temps de factorisation, écrit results/mesure_factorisation.json)
"""
import hashlib
import json
import math
import os
import random
import secrets
import statistics
import sys
import time

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def is_prime(n, rounds=20):
    """Miller-Rabin (déterministe pour n < 3,3·10^24 avec les 12 premiers bases, probabiliste au-delà)."""
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    bases = list(SMALL_PRIMES) + [secrets.randbelow(n - 3) + 2 for _ in range(rounds)]
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def gen_prime(bits, rnd=None):
    draw = (lambda b: secrets.randbits(b)) if rnd is None else (lambda b: rnd.getrandbits(b))
    while True:
        c = draw(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1  # 2 bits de poids fort + impair
        if is_prime(c):
            return c


def keygen(bits=2048, e=65537, rnd=None):
    """Retourne (n, e, d, p, q). n a exactement `bits` bits."""
    while True:
        p = gen_prime(bits // 2, rnd)
        q = gen_prime(bits - bits // 2, rnd)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if math.gcd(e, phi) != 1:
            continue
        n = p * q
        if n.bit_length() != bits:
            continue
        return n, e, pow(e, -1, phi), p, q


def encrypt(m, n, e):
    return pow(m, e, n)


def decrypt(c, n, d):
    return pow(c, d, n)


def toy_hash(msg: str, n):
    return int.from_bytes(hashlib.sha256(msg.encode()).digest(), "big") % n


def sign(msg, n, d):
    return pow(toy_hash(msg, n), d, n)


def verify(msg, s, n, e):
    return pow(s, e, n) == toy_hash(msg, n)


def pollard_rho(n, rnd=None):
    """Pollard rho (variante de Brent) : trouve un facteur non trivial de n composé."""
    rnd = rnd or random.Random(12345)
    if n % 2 == 0:
        return 2
    while True:
        c = rnd.randrange(1, n)
        y = rnd.randrange(0, n)
        m, g, r, q = 128, 1, 1, 1
        x = ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if g != n:
            return g


def measure_factoring(bits_list=None, samples=7, seed=1):
    """Temps médian de factorisation (Pollard rho, 1 cœur Python) de semi-premiers de b bits."""
    bits_list = bits_list or list(range(24, 85, 4))
    rnd = random.Random(seed)
    rows = []
    for b in bits_list:
        times = []
        for _ in range(samples):
            p = gen_prime(b // 2, rnd)
            q = gen_prime(b - b // 2, rnd)
            while q == p:
                q = gen_prime(b - b // 2, rnd)
            n = p * q
            t0 = time.perf_counter()
            f = pollard_rho(n, random.Random(rnd.getrandbits(32)))
            times.append(time.perf_counter() - t0)
            assert f in (p, q)
        rows.append({"bits": b, "median_s": statistics.median(times), "max_s": max(times)})
        print(f"  {b} bits : médiane {rows[-1]['median_s']:.4f} s", flush=True)
    xs = [r["bits"] for r in rows if r["median_s"] > 5e-3]
    ys = [math.log2(r["median_s"]) for r in rows if r["median_s"] > 5e-3]
    a, b0 = (sum((x - sum(xs) / len(xs)) * (y - sum(ys) / len(ys)) for x, y in zip(xs, ys)) /
             sum((x - sum(xs) / len(xs)) ** 2 for x in xs), None)
    b0 = sum(ys) / len(ys) - a * sum(xs) / len(xs)
    res = {"rows": rows, "slope_log2_per_bit": a, "intercept_log2": b0,
           "bits_per_doubling": 1 / a, "bits_for_one_year": (math.log2(3.15e7) - b0) / a}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "mesure_factorisation.json"), "w") as f:
        json.dump(res, f, indent=1)
    return res


def selftest():
    lines = []
    # 1. Exemple jouet : n = 61 x 53
    p, q, e = 61, 53, 17
    n, phi = p * q, (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    assert (n, phi, d) == (3233, 3120, 2753)
    imgs = [pow(m, e, n) for m in range(n)]
    ok = sum(pow(c, d, n) == m for m, c in enumerate(imgs))
    assert ok == n and len(set(imgs)) == n
    coprime = [a for a in range(1, n) if math.gcd(a, n) == 1]
    euler = sum(pow(a, phi, n) == 1 for a in coprime)
    assert euler == len(coprime) == phi
    lines.append("1. Exemple jouet n = 61 x 53 = 3233, e = 17, d = 2753 (e·d = 46801 = 15·3120 + 1)")
    lines.append(f"   - déchiffrer(chiffrer(m)) = m pour les {ok}/{n} messages m dans [0, n)")
    lines.append(f"   - m -> m^e mod n est une bijection : {len(set(imgs))} images distinctes sur {n}")
    lines.append(f"   - théorème d'Euler a^φ(n) ≡ 1 (mod n) vérifié pour les {euler}/{len(coprime)} a premiers avec n")

    # 2. Clé 512 bits tirée avec secrets
    n2, e2, d2, p2, q2 = keygen(512)
    msgs = [secrets.randbelow(n2) for _ in range(50)]
    ok2 = sum(decrypt(encrypt(m, n2, e2), n2, d2) == m for m in msgs)
    s = sign("VIREMENT 100", n2, d2)
    v_ok = verify("VIREMENT 100", s, n2, e2)
    v_bad = verify("VIREMENT 900", s, n2, e2)
    assert ok2 == 50 and v_ok and not v_bad
    lines.append("2. Clé de 512 bits (secrets) : 50 messages aléatoires")
    lines.append(f"   - chiffrement/déchiffrement : {ok2}/50 corrects")
    lines.append(f"   - signature valide acceptée : {v_ok} ; message modifié accepté : {v_bad}")

    # 3. Faiblesses du RSA brut
    m = secrets.randbelow(n2 // 4)
    c1, c2 = encrypt(m, n2, e2), encrypt(m, n2, e2)
    mall = decrypt(c1 * pow(2, e2, n2) % n2, n2, d2)
    assert c1 == c2 and mall == 2 * m
    lines.append("3. Faiblesses du RSA brut (sans OAEP) : à ne jamais utiliser tel quel")
    lines.append("   - déterministe : le même message donne toujours le même chiffré")
    lines.append("   - malléable : c·2^e mod n se déchiffre en 2·m sans connaître la clé privée")

    # 4. Casser une clé trop petite
    n3, e3, d3, p3, q3 = keygen(64, rnd=random.Random(5))
    t0 = time.perf_counter()
    f = pollard_rho(n3)
    d_rec = pow(e3, -1, (f - 1) * (n3 // f - 1))
    dt = time.perf_counter() - t0
    assert d_rec == d3
    lines.append(f"4. Clé de 64 bits : facteurs retrouvés par Pollard rho en {dt * 1000:.1f} ms, clé privée d reconstruite")
    return lines


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "measure":
        r = measure_factoring()
        print(f"pente = {r['slope_log2_per_bit']:.3f} (log2 s / bit) -> temps x2 tous les {r['bits_per_doubling']:.1f} bits")
        print(f"1 an de calcul (1 cœur Python) atteint vers {r['bits_for_one_year']:.0f} bits")
    else:
        print("\n".join(selftest()))
