#!/usr/bin/env python3
"""
Vidéo : de l'arithmétique de l'horloge (modulo) à RSA.
 1. L'horloge (mod 12) puis les puissances modulo 17
 2. Génération de clés (exemple 61 x 53) puis chiffrer = nuage aléatoire, déchiffrer = diagonale
 3. Chiffrer un message, signer un message
 4. Pourquoi c'est sûr : temps de factorisation mesuré ; applications

Usage : python rsa_video.py            (tout, après `python rsa_toy.py measure`)
        python rsa_video.py part 1..4
        python rsa_video.py finish
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation

import rsa_toy as R

OUT = R.OUT
os.makedirs(OUT, exist_ok=True)
COL = plt.get_cmap("tab10").colors

# exemple jouet
P_, Q_, E_ = 61, 53, 17
N_ = P_ * Q_
PHI_ = (P_ - 1) * (Q_ - 1)
D_ = pow(E_, -1, PHI_)
CIPH = np.array([pow(m, E_, N_) for m in range(N_)])
DECR = np.array([pow(int(c), D_, N_) for c in CIPH])

# message : 2 lettres par bloc (A=1..Z=26, espace=0), m = 27*a + b < 729 < n
TEXT = "ALGER "
def enc_letter(ch):
    return 0 if ch == " " else ord(ch) - 64
BLOCKS = [TEXT[i:i + 2] for i in range(0, len(TEXT), 2)]
M_LIST = [27 * enc_letter(b[0]) + enc_letter(b[1]) for b in BLOCKS]
C_LIST = [pow(m, E_, N_) for m in M_LIST]
B_LIST = [pow(c, D_, N_) for c in C_LIST]
assert B_LIST == M_LIST

# signature jouet
MSG_OK, MSG_BAD = "VIREMENT 100", "VIREMENT 900"
H_OK, H_BAD = R.toy_hash(MSG_OK, N_), R.toy_hash(MSG_BAD, N_)
assert H_OK != H_BAD
S_OK = pow(H_OK, D_, N_)
V_OK = pow(S_OK, E_, N_)         # = H_OK
V_BAD_EXPECT = H_BAD             # message modifié : le hachage attendu change

MEAS = json.load(open(os.path.join(OUT, "mesure_factorisation.json")))


def fr(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def make_video(path, part):
    frames = []
    if part == "1":
        frames += [("A1", i) for i in range(46)] + [("A2", i) for i in range(16 * 6 + 10)]
    elif part == "2":
        frames += [("B", i) for i in range(80)] + [("C1", i) for i in range(70)]
    elif part == "3":
        frames += [("C2", i) for i in range(70)] + [("S", i) for i in range(80)]
    else:
        frames += [("D", i) for i in range(80)] + [("E", i) for i in range(80)]

    fig = plt.figure(figsize=(10, 7.2), dpi=100)
    ax = fig.add_axes([0.08, 0.31, 0.88, 0.57])
    axL = fig.add_axes([0.07, 0.31, 0.41, 0.55])
    axR = fig.add_axes([0.56, 0.31, 0.41, 0.55])
    axb = fig.add_axes([0.05, 0.02, 0.90, 0.22])
    axb.axis("off")
    axo = fig.add_axes([0, 0, 1, 1])
    axo.axis("off")

    def note(txt):
        axb.clear()
        axb.axis("off")
        axb.text(0.0, 0.95, txt, va="top", ha="left", fontsize=10.5, linespacing=1.6)

    def vis(kind):
        ax.set_visible(kind in ("A1", "A2", "D"))
        axL.set_visible(kind == "C1")
        axR.set_visible(kind == "C1")
        axb.set_visible(kind in ("A1", "A2", "C1", "D"))
        axo.set_visible(kind in ("B", "C2", "S", "E"))

    def box(x, y, txt, color, size=12, ha="center", fc="white", weight="normal", family=None):
        axo.text(x, y, txt, ha=ha, va="center", fontsize=size, color=color, weight=weight, family=family,
                 bbox=dict(boxstyle="round,pad=0.5", fc=fc, ec=color, lw=1.5))

    def update(f):
        kind, i = frames[f]
        vis(kind)
        title = ""
        if kind != "B" and kind in ("C2", "S", "E"):
            axo.clear(); axo.axis("off"); axo.set_xlim(0, 1); axo.set_ylim(0, 1)

        # ---------------------------------------------------------------- A1 : horloge
        if kind == "A1":
            ax.clear()
            ax.axis("off")
            ax.set_xlim(-1.9, 1.9)
            ax.set_ylim(-1.25, 1.25)
            ax.set_aspect("equal")
            th = np.linspace(0, 2 * math.pi, 200)
            ax.plot(np.cos(th), np.sin(th), color="#333", lw=2)
            for h in range(1, 13):
                a = math.radians(90 - 30 * h)
                ax.text(1.12 * math.cos(a), 1.12 * math.sin(a), str(h), ha="center", va="center", fontsize=14)
            steps = 5
            k = min(steps, max(0, (i - 6) // 6))
            hour = 9 + k
            res = hour % 12
            ang = math.radians(90 - 30 * res)
            ax.plot([0, 0.78 * math.cos(ang)], [0, 0.78 * math.sin(ang)], color="#c0392b", lw=4)
            ax.scatter(0, 0, s=60, color="#333", zorder=5)
            lbl = 12 if res == 0 else res
            ax.text(1.55, 0.35, f"9 + {k} = {hour}", fontsize=16, ha="left")
            ax.text(1.55, -0.05, f"≡ {res} (mod 12)", fontsize=16, ha="left", color="#c0392b", weight="bold")
            ax.text(1.55, -0.45, f"l'aiguille indique {lbl} h", fontsize=11, ha="left", color="#555")
            title = "L'arithmétique de l'horloge : on ne garde que le reste de la division par 12"
            note("Après 12, on repart de 0 : c'est l'arithmétique modulaire.\n"
                 "9 heures + 5 heures = 14 ≡ 2 (mod 12). C'est la brique de base de la cryptographie à clé publique.")
        # ---------------------------------------------------------------- A2 : puissances mod 17
        elif kind == "A2":
            ax.clear()
            ax.axis("off")
            ax.set_xlim(-1.9, 1.9)
            ax.set_ylim(-1.25, 1.25)
            ax.set_aspect("equal")
            pts = [(math.cos(math.radians(90 - 360 * r / 17)), math.sin(math.radians(90 - 360 * r / 17))) for r in range(17)]
            for r, (x, y) in enumerate(pts):
                ax.scatter(x, y, s=300, color="#eef2f7", edgecolor="#555", zorder=2)
                ax.text(1.14 * x, 1.14 * y, str(r), ha="center", va="center", fontsize=10)
            seq = [1] + [pow(3, k, 17) for k in range(1, 17)]
            kk = min(16, i // 6)
            for t in range(kk):
                a, b = pts[seq[t]], pts[seq[t + 1]]
                ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=plt.cm.viridis(t / 16), lw=2.2), zorder=3)
            if kk >= 1:
                cx, cy = pts[seq[kk]]
                ax.scatter(cx, cy, s=380, color="#c0392b", zorder=4)
                ax.text(1.55, 0.25, r"$3^{%d} = %d$" % (kk, 3 ** kk), fontsize=15, ha="left")
                ax.text(1.55, -0.2, r"$\equiv %d\ \ (\mathrm{mod}\ 17)$" % seq[kk], fontsize=15, ha="left", color="#c0392b")
            title = "Puissances modulo 17 : 3^k mod 17 saute de façon imprévisible sur les 16 résidus"
            note("Calculer 3^k mod 17 est rapide, même pour de très grands nombres.\n"
                 "Remonter de la valeur obtenue à l'exposant est difficile : c'est l'asymétrie qu'exploite la cryptographie.")
        # ---------------------------------------------------------------- B : génération de clés
        elif kind == "B":
            axo.clear(); axo.axis("off"); axo.set_xlim(0, 1); axo.set_ylim(0, 1)
            axo.text(0.5, 0.91, "Génération de clés RSA (exemple jouet)", ha="center", fontsize=18, weight="bold")
            steps = [
                ("1", "Choisir deux nombres premiers secrets :", f"p = {P_},  q = {Q_}", "#2980b9"),
                ("2", "Calculer le module (public) :", f"n = p × q = {N_}", "#2980b9"),
                ("3", "Calculer φ(n) = (p − 1)(q − 1) (secret) :", f"φ(n) = {P_ - 1} × {Q_ - 1} = {PHI_}", "#8e44ad"),
                ("4", f"Choisir e premier avec φ(n) :", f"e = {E_}", "#27ae60"),
                ("5", "Calculer d = e⁻¹ mod φ(n) :", f"d = {D_}   car  {E_} × {D_} = {E_ * D_} = {E_ * D_ // PHI_} × {PHI_} + 1", "#c0392b"),
            ]
            for j, (num, lab, val, col) in enumerate(steps):
                start = j * 12
                if i < start:
                    continue
                a_ = min(1.0, (i - start + 1) / 5)
                y = 0.78 - j * 0.115
                axo.text(0.05, y, num, fontsize=15, color=col, weight="bold", alpha=a_)
                axo.text(0.09, y + 0.02, lab, fontsize=12, alpha=a_, va="center")
                axo.text(0.09, y - 0.025, val, fontsize=14, color=col, weight="bold", alpha=a_, va="center", family="monospace")
            if i >= 52:
                a_ = min(1.0, (i - 51) / 6)
                box(0.27, 0.16, f"clé publique : (n, e) = ({N_}, {E_})", "#27ae60", size=12, fc="#e8f6ee")
                box(0.73, 0.16, f"clé privée : d = {D_}", "#c0392b", size=12, fc="#fdecea")
            axo.text(0.5, 0.04, "Seul celui qui connaît p et q calcule φ(n), donc d. Publier n ne révèle pas p et q si n est assez grand.",
                     ha="center", fontsize=10)
            title = ""
        # ---------------------------------------------------------------- C1 : nuage et diagonale
        elif kind == "C1":
            m = max(2, int(N_ * min(1.0, (i + 1) / 55)))
            for a_, ys, col, ttl in ((axL, CIPH, "#c0392b", f"chiffrer :  m ↦ m^{E_} mod {N_}"),
                                     (axR, DECR, "#27ae60", f"déchiffrer :  c ↦ c^{D_} mod {N_}")):
                a_.clear()
                a_.scatter(np.arange(m), ys[:m], s=2.5, color=col)
                a_.set_xlim(0, N_)
                a_.set_ylim(0, N_)
                a_.set_aspect("equal")
                a_.set_xlabel("message m", fontsize=8)
                a_.set_ylabel("résultat", fontsize=8)
                a_.tick_params(labelsize=7)
                a_.set_title(ttl, fontsize=10)
            title = f"n = {N_}  |  {m} messages testés  |  déchiffrer(chiffrer(m)) = m pour tous"
            note("À gauche, le chiffrement mélange les messages : le nuage paraît aléatoire (c'est une bijection : 3233 images distinctes).\n"
                 "À droite, élever le chiffré à la puissance d remet exactement chaque message à sa place : la droite y = x.")
        # ---------------------------------------------------------------- C2 : chiffrer un message
        elif kind == "C2":
            axo.text(0.5, 0.91, f"Chiffrer le mot « ALGER » avec la clé publique ({N_}, {E_})", ha="center", fontsize=17, weight="bold")
            axo.text(0.5, 0.835, "2 lettres par bloc : m = 27·a + b  (A=1 … Z=26, espace=0)", ha="center", fontsize=11, color="#555")
            heads = [(0.10, "bloc"), (0.26, "m"), (0.50, f"c = m^{E_} mod {N_}"), (0.76, f"c^{D_} mod {N_}"), (0.92, "texte")]
            for x, h in heads:
                axo.text(x, 0.74, h, ha="center", fontsize=12, weight="bold", color="#333")
            axo.plot([0.04, 0.97], [0.71, 0.71], color="#999", lw=1)
            for j, b in enumerate(BLOCKS):
                start = j * 16
                if i < start:
                    continue
                y = 0.62 - j * 0.14
                a_ = min(1.0, (i - start + 1) / 4)
                axo.text(0.10, y, "« " + b.replace(" ", "␣") + " »", ha="center", fontsize=14, alpha=a_, family="monospace")
                axo.text(0.26, y, str(M_LIST[j]), ha="center", fontsize=14, alpha=a_)
                if i >= start + 5:
                    a2 = min(1.0, (i - start - 4) / 4)
                    axo.text(0.50, y, str(C_LIST[j]), ha="center", fontsize=14, color="#c0392b", weight="bold", alpha=a2)
                if i >= start + 10:
                    a3 = min(1.0, (i - start - 9) / 4)
                    axo.text(0.76, y, str(B_LIST[j]), ha="center", fontsize=14, color="#27ae60", weight="bold", alpha=a3)
                    axo.text(0.92, y, "« " + b.replace(" ", "␣") + " »", ha="center", fontsize=14, color="#27ae60", alpha=a3, family="monospace")
            axo.text(0.5, 0.14, "Chiffrer = clé publique (n, e) : tout le monde peut le faire.  Déchiffrer = clé privée d : seul le destinataire.",
                     ha="center", fontsize=11, weight="bold")
            axo.text(0.5, 0.07, "RSA brut est déterministe : même message, même chiffré. En vrai on ajoute un remplissage aléatoire (OAEP).",
                     ha="center", fontsize=10, color="#922b21")
            title = ""
        # ---------------------------------------------------------------- S : signature
        elif kind == "S":
            tampered = i >= 40
            msg = MSG_BAD if tampered else MSG_OK
            axo.text(0.5, 0.92, "Signer : prouver que le message vient du détenteur de d", ha="center", fontsize=17, weight="bold")
            box(0.22, 0.66, "Alice (clé privée d)", "#c0392b", size=12, fc="#fdecea")
            box(0.78, 0.66, "Bob (clé publique n, e)", "#27ae60", size=12, fc="#e8f6ee")
            axo.text(0.22, 0.52, f"message : {MSG_OK}", ha="center", fontsize=12, family="monospace")
            axo.text(0.22, 0.45, f"h = hachage(m) mod n = {H_OK}", ha="center", fontsize=11)
            if i >= 12:
                axo.text(0.22, 0.36, f"s = h^d mod n = {S_OK}", ha="center", fontsize=12, color="#c0392b", weight="bold")
            if i >= 20:
                axo.annotate("", xy=(0.62, 0.40), xytext=(0.40, 0.40), arrowprops=dict(arrowstyle="->", lw=2.5, color="#555"))
                axo.text(0.51, 0.435, "message + s", ha="center", fontsize=10, color="#555")
                axo.text(0.78, 0.52, f"reçu : {msg}", ha="center", fontsize=12, family="monospace",
                         color="#922b21" if tampered else "black")
                hh = H_BAD if tampered else H_OK
                axo.text(0.78, 0.45, f"h' = hachage(reçu) mod n = {hh}", ha="center", fontsize=11)
            if i >= 28:
                vv = V_OK
                axo.text(0.78, 0.36, f"s^e mod n = {vv}", ha="center", fontsize=12, weight="bold")
                if not tampered:
                    box(0.78, 0.22, f"{vv} = {H_OK}  →  signature VALIDE ✓", "#27ae60", size=13, fc="#e8f6ee", weight="bold")
                elif i >= 50:
                    box(0.78, 0.22, f"{V_OK} ≠ {H_BAD}  →  message modifié : REJETÉ ✗", "#c0392b", size=13, fc="#fdecea", weight="bold")
            axo.text(0.5, 0.09, "Seul d produit un s tel que s^e mod n = h. Toute modification du message change h : la signature ne colle plus.",
                     ha="center", fontsize=10.5, weight="bold")
            axo.text(0.5, 0.04, "Hachage jouet (SHA-256 réduit mod 3233) pour la démonstration : en vrai SHA-256 complet + remplissage PSS.",
                     ha="center", fontsize=9.5, color="#922b21")
            title = ""
        # ---------------------------------------------------------------- D : factorisation mesurée
        elif kind == "D":
            ax.clear()
            rows = MEAS["rows"]
            a, b0 = MEAS["slope_log2_per_bit"], MEAS["intercept_log2"]
            bx = [r["bits"] for r in rows]
            by = [r["median_s"] for r in rows]
            k = min(len(rows), 1 + int(i / 30 * len(rows)))
            ax.set_yscale("log")
            xmax = MEAS["bits_for_one_year"] * 1.12
            ax.set_xlim(20, xmax)
            ax.set_ylim(1e-5, 1e9)
            ax.plot(bx[:k], by[:k], "o-", color="#c0392b", lw=2, ms=5, label="mesuré (Pollard rho, médiane de 7 clés)")
            if i >= 40:
                xs = np.linspace(60, xmax, 100)
                t = min(1.0, (i - 40) / 20)
                xe = 60 + (xmax - 60) * t
                xs = xs[xs <= xe]
                ax.plot(xs, 2 ** (a * xs + b0), "--", color="#555", lw=1.8, label="extrapolation (même pente)")
            for sec, lab in ((1, "1 seconde"), (3600, "1 heure"), (3.15e7, "1 an")):
                ax.axhline(sec, color="#bbb", lw=0.8, ls=":")
                ax.text(21, sec * 1.3, lab, fontsize=8, color="#777")
            ax.set_xlabel("taille de n (bits)", fontsize=9)
            ax.set_ylabel("temps de factorisation (s, échelle log)", fontsize=9)
            ax.tick_params(labelsize=8)
            ax.grid(alpha=0.25, which="both")
            ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(0.08, 0.93), frameon=False)
            cur = bx[k - 1]
            title = f"Casser une clé RSA ? Temps pour factoriser n  |  n de {cur} bits : {fr(by[k - 1], 4)} s"
            if i >= 60:
                note(f"Mesure : le temps double tous les {fr(MEAS['bits_per_doubling'], 1)} bits environ. À ce rythme, 1 an de calcul "
                     f"(1 cœur Python) correspond à un n d'environ {MEAS['bits_for_one_year']:.0f} bits.\n"
                     "RSA-2048 : bien au-delà (≈ 112 bits de sécurité d'après le NIST), même avec de meilleurs algorithmes que Pollard rho.\n"
                     "C'est pourquoi la clé 64 bits de nos tests se casse en millisecondes, et pourquoi on utilise au moins 2048 bits.")
            else:
                note("On factorise des n = p × q de plus en plus grands avec Pollard rho et on mesure le temps (une seule machine, Python).\n"
                     "Chaque tranche de quelques bits en plus multiplie le temps : croissance exponentielle.")
        # ---------------------------------------------------------------- E : outro
        else:
            axo.text(0.5, 0.93, "Ce que permet un calcul modulaire simple", ha="center", fontsize=19, weight="bold")
            cols = [
                (0.19, "Chiffrer", "#2980b9",
                 ["tout le monde chiffre avec (n, e)", "seul le détenteur de d déchiffre", "échange de clés de session (HTTPS)"],
                 r"$c = m^{e}\ \mathrm{mod}\ n$" + "\n" + r"$m = c^{d}\ \mathrm{mod}\ n$", 0),
                (0.50, "Signer", "#8e44ad",
                 ["authenticité d'un message", "mises à jour logicielles signées", "certificats numériques"],
                 r"$s = h^{d}\ \mathrm{mod}\ n$" + "\n" + r"vérifié par $s^{e}\ \mathrm{mod}\ n = h$", 12),
                (0.81, "Pourquoi c'est sûr", "#c0392b",
                 ["n = p × q public, p et q secrets", "factoriser : temps exponentiel (mesuré)", "clés d'au moins 2048 bits"],
                 "n public\np, q, d secrets", 24),
            ]
            for cx, head, col, items, res, start in cols:
                if i < start:
                    continue
                a_ = min(1.0, (i - start + 1) / 6)
                axo.text(cx, 0.80, head, ha="center", fontsize=19, color=col, weight="bold", alpha=a_)
                for j, it in enumerate(items):
                    axo.text(cx, 0.70 - 0.08 * j, "• " + it, ha="center", fontsize=10.5, alpha=a_)
                axo.text(cx, 0.40, res, ha="center", va="top", fontsize=12, color=col, alpha=a_,
                         bbox=dict(boxstyle="round,pad=0.5", fc="white", ec=col, lw=1.2))
            if i >= 40:
                a_ = min(1.0, (i - 39) / 8)
                axo.text(0.5, 0.13, "Limites : RSA brut est faible (déterministe, malléable) : OAEP et PSS sont indispensables.\n"
                                    "Un ordinateur quantique (algorithme de Shor) casserait RSA : d'où la cryptographie post-quantique.",
                         ha="center", fontsize=11, weight="bold", alpha=a_)

        fig.suptitle(title, fontsize=10.5, weight="bold", y=0.965)

    anim = FuncAnimation(fig, update, frames=len(frames), interval=50)
    writer = FFMpegWriter(fps=20, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-crf", "20"])
    anim.save(path, writer=writer)
    plt.close(fig)


PARTS = ["1", "2", "3", "4"]


def concat_parts():
    lst = os.path.join(OUT, "parts.txt")
    with open(lst, "w") as f:
        for p in PARTS:
            f.write(f"file 'part_{p}.mp4'\n")
    os.system(f"ffmpeg -v error -y -f concat -safe 0 -i {lst} -c copy {os.path.join(OUT, 'rsa_horloge.mp4')}")
    for p in PARTS:
        os.remove(os.path.join(OUT, f"part_{p}.mp4"))
    os.remove(lst)


def report():
    lines = R.selftest()
    with open(os.path.join(OUT, "resultats.md"), "w", encoding="utf-8") as f:
        f.write("# Auto-tests (python rsa_toy.py)\n\n" + "\n".join(lines) + "\n\n")
        f.write("# Mesure du temps de factorisation (Pollard rho, 1 cœur Python)\n\n| bits | médiane (s) | max sur 7 clés (s) |\n|---|---|---|\n")
        for r in MEAS["rows"]:
            f.write(f"| {r['bits']} | {r['median_s']:.4f} | {r['max_s']:.4f} |\n")
        f.write(f"\nPente : {MEAS['slope_log2_per_bit']:.3f} (log2 du temps par bit), soit un temps doublé tous les "
                f"{MEAS['bits_per_doubling']:.1f} bits (ajustement sur les tailles ≥ 60 bits).\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "part":
        make_video(os.path.join(OUT, f"part_{sys.argv[2]}.mp4"), sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == "finish":
        concat_parts()
        report()
    else:
        for p in PARTS:
            print("Rendu de la partie", p)
            make_video(os.path.join(OUT, f"part_{p}.mp4"), p)
        concat_parts()
        report()
    print("Terminé :", OUT)
