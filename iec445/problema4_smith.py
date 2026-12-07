# -*- coding: utf-8 -*-
"""
IEC445 - Tarea 1, Problema 4: red Pi C1 - L - C2
Zout = 200 - j150 ohm, ZL = 50 ohm, Z0 = 50 ohm, f = 200 MHz
Carta de Smith con los puntos LEIDOS POR EL PROFESOR (ruta hacia abajo).

Convencion de la carta del profesor: todos los puntos (z o y) se dibujan
con Gamma = (v - 1)/(v + 1). Pasar de z a y = punto opuesto respecto al
centro (linea transversal). Un movimiento a g constante sigue el circulo
de la rejilla con ese valor; uno a r constante, igual.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import os

Z0 = 50.0
f = 200e6
w = 2 * np.pi * f

# ---------------- puntos del profesor ----------------
zA = 4 + 3j            # Zout* / Z0
yA = 0.16 - 0.12j      # 1/zA
yB = 0.16 - 0.50j      # tras C1 (bajando por g = 0.16)
zB = 0.62 + 1.79j      # lectura del profesor de 1/yB
zC = 0.62 - 0.50j      # tras L (bajando por r = 0.62), cae en g = 1
yC = 1.00 + 0.85j      # lectura del profesor de 1/zC
yL = 1.00 + 0.00j      # carga 50 ohm normalizada (centro)

# ---------------- componentes ----------------
dB1 = yB.imag - yA.imag          # -0.38
dX = zC.imag - zB.imag           # -2.29
dB2 = yL.imag - yC.imag          # -0.85
C1 = -dB1 / (w * Z0)             # caminando desde la fuente: signo opuesto
L = -dX * Z0 / w
C2 = -dB2 / (w * Z0)


def G(v):
    v = complex(v)
    return (v - 1) / (v + 1)


def zin_red(C1, L, C2, ZL=50.0):
    Zc1 = 1 / (1j * w * C1)
    Zc2 = 1 / (1j * w * C2)
    Zp = Zc2 * ZL / (Zc2 + ZL)
    Zs = Zp + 1j * w * L
    return Zc1 * Zs / (Zc1 + Zs)


# ---------------- figura ----------------
fig, ax = plt.subplots(figsize=(10, 11.2))
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-1.25, 1.25)
ax.set_ylim(-1.62, 1.22)

clip = Circle((0, 0), 1, transform=ax.transData)

# rejilla gris tenue
for r in [0.2, 0.5, 2, 5]:
    c = Circle((r / (1 + r), 0), 1 / (1 + r), fill=False, color="0.78", lw=0.8)
    ax.add_patch(c)
    c.set_clip_path(clip)
for x in [0.2, 0.5, 1, 2, 5]:
    for s in (1, -1):
        c = Circle((1, s / x), 1 / x, fill=False, color="0.78", lw=0.8)
        ax.add_patch(c)
        c.set_clip_path(clip)
ax.plot([-1, 1], [0, 0], color="0.78", lw=0.8)

# circulo unitario exterior
ax.add_patch(Circle((0, 0), 1, fill=False, color="black", lw=2))

# circulos r = 1 y g = 1 en rojo
ax.add_patch(Circle((0.5, 0), 0.5, fill=False, color="red", lw=3))
ax.add_patch(Circle((-0.5, 0), 0.5, fill=False, color="red", lw=3))
ax.text(0.5, 0.53, "r = 1", color="red", fontsize=12, ha="center", weight="bold")
ax.text(-0.5, 0.53, "g = 1", color="red", fontsize=12, ha="center", weight="bold")

# circulo |Gamma| constante del punto de partida (azul)
ax.add_patch(Circle((0, 0), abs(G(zA)), fill=False, color="tab:blue", lw=1.3, ls="-", alpha=0.6))

# circulos de movimiento
ax.add_patch(Circle((0.16 / 1.16, 0), 1 / 1.16, fill=False, color="green", lw=1.6, ls="--"))   # g = 0.16
c = Circle((0.62 / 1.62, 0), 1 / 1.62, fill=False, color="tab:blue", lw=1.6)                  # r = 0.62
ax.add_patch(c)
ax.text(G(0.16 - 2.2j).real - 0.02, G(0.16 - 2.2j).imag - 0.07, "g = 0.16", color="green", fontsize=10)
ax.text(G(0.62 + 0.25j).real + 0.02, G(0.62 + 0.25j).imag, "r = 0.62", color="tab:blue", fontsize=10)

# centro
ax.plot(0, 0, "k+", ms=16, mew=2)


def transversal(v):
    g = G(v)
    ax.plot([g.real, -g.real], [g.imag, -g.imag], color="black", lw=1.2)


transversal(zA)   # zA -> yA
transversal(yB)   # yB -> zB
transversal(zC)   # zC -> yC


def arco(re, im0, im1, color):
    t = np.linspace(im0, im1, 300)
    p = np.array([G(re + 1j * k) for k in t])
    ax.plot(p.real, p.imag, color=color, lw=4, solid_capstyle="round")
    ax.annotate("", xy=(p[-1].real, p[-1].imag), xytext=(p[-6].real, p[-6].imag),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.5, mutation_scale=28))


arco(0.16, yA.imag, yB.imag, "green")      # C1 paralelo (g = 0.16)
arco(0.62, zB.imag, zC.imag, "tab:blue")   # L serie (r = 0.62)
arco(1.00, yC.imag, yL.imag, "green")      # C2 paralelo (g = 1)


def punto(v, txt, color, dx, dy):
    g = G(v)
    ax.plot(g.real, g.imag, "o", color=color, ms=11, mec="black", mew=1, zorder=5)
    ax.text(g.real + dx, g.imag + dy, txt, color=color, fontsize=12, weight="bold",
            bbox=dict(fc="white", ec=color, alpha=0.9, boxstyle="round,pad=0.2"), zorder=6)


punto(zA, "z_A = 4 + j3", "darkorange", 0.03, 0.06)
punto(yA, "y_A = 0.16 − j0.12", "green", -0.05, 0.08)
punto(yB, "y_B = 0.16 − j0.50", "green", -0.22, -0.13)
punto(zB, "z_B = 0.62 + j1.79", "tab:blue", 0.03, 0.06)
punto(zC, "z_C = 0.62 − j0.50", "tab:blue", -0.42, -0.12)
punto(yC, "y_C = 1 + j0.85", "green", 0.04, 0.05)
punto(yL, "y_L = 1 (50 Ω)", "green", 0.04, -0.09)

ax.text(0, 1.13, "Problema 4 – Red Π C1–L–C2 (puntos del profesor)", ha="center",
        fontsize=15, weight="bold")
ax.text(0, 1.05, "Zout = 200 − j150 Ω  →  A = Zout* = 200 + j150 Ω,  Z0 = 50 Ω,  ZL = 50 Ω,  f = 200 MHz",
        ha="center", fontsize=10.5)

Zin = zin_red(C1, L, C2)
ley = [
    f"C1 (paralelo, g = 0.16):  ΔB = {dB1:+.2f}  →  b = +0.38 capacitiva  →  C1 = b/(ω·Z0) = {C1*1e12:.2f} pF",
    f"L (serie, r = 0.62):  ΔX = {dX:+.2f}  →  x = +2.29 inductiva  →  L = x·Z0/ω = {L*1e9:.1f} nH",
    f"C2 (paralelo, g = 1):  ΔB = {dB2:+.2f}  →  b = +0.85 capacitiva  →  C2 = b/(ω·Z0) = {C2*1e12:.2f} pF",
    "(Caminando desde la fuente hacia la carga el signo del componente es opuesto al de Δ.)",
    f"Comprobación: Zin de la red = {Zin.real:.1f} {'+' if Zin.imag >= 0 else '−'} j{abs(Zin.imag):.1f} Ω"
    f"  ≈  200 + j150 Ω (diferencia por lectura gráfica)",
]
for i, s in enumerate(ley):
    ax.text(-1.22, -1.15 - 0.09 * i, s, fontsize=10.5, color="black" if i != 3 else "0.35")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "problema4_smith.png")
fig.savefig(out, dpi=110, bbox_inches="tight")
print("C1 = %.3f pF, L = %.2f nH, C2 = %.3f pF" % (C1 * 1e12, L * 1e9, C2 * 1e12))
print("Zin =", Zin)
print("Guardado:", out)
