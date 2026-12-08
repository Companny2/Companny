# -*- coding: utf-8 -*-
"""
IEC445 - Problema 2: dibujo paso a paso
Diagrama de bloques con el espectro en cada punto: m(t), p(t), c(t), s(t).
m1 = 3cos(600t), m2 = 1.5cos(1000t), p = 8cos(24000t)  (omega en rad/s)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch
import os

TWO_PI = 2 * np.pi
hz = lambda w: w / TWO_PI

fig = plt.figure(figsize=(13, 13))
gs = fig.add_gridspec(3, 2, height_ratios=[0.62, 1, 1], hspace=0.38, wspace=0.18)

# ---------------- diagrama de bloques ----------------
ax = fig.add_subplot(gs[0, :])
ax.set_xlim(0, 13)
ax.set_ylim(0.3, 4.4)
ax.set_aspect("equal")
ax.axis("off")


def flecha(x0, y0, x1, y1, color="black"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=18, lw=1.8, color=color))


def circulo(x, y, s):
    ax.add_patch(Circle((x, y), 0.38, fill=False, lw=2))
    ax.text(x, y, s, ha="center", va="center", fontsize=20, weight="bold")


yb = 2.6
circulo(3.0, yb, "+")
circulo(6.5, yb, "×")
ax.add_patch(Rectangle((8.6, yb - 0.45), 1.5, 0.9, fill=False, lw=2))
xs = np.linspace(8.75, 9.95, 50)
ax.plot(xs, yb - 0.25 + 0.5 * ((xs > 9.05) & (xs < 9.65)), color="black", lw=1.5)
ax.text(9.35, yb - 0.75, "Pasa-banda\n2 – 4.5 kHz", ha="center", va="top", fontsize=10)

flecha(-0.2, yb, 2.62, yb)
ax.set_xlim(-0.6, 12.3)
ax.text(-0.2, yb + 0.25, "m₁(t) = 3cos(600t)", fontsize=10, color="tab:blue")
flecha(3.0, 0.9, 3.0, yb - 0.38)
ax.text(2.85, 0.75, "m₂(t) = 1.5cos(1000t)", fontsize=10.5, ha="right", color="tab:purple")
flecha(3.38, yb, 6.12, yb)
ax.text(4.75, yb + 0.25, "m(t) = m₁ + m₂", ha="center", fontsize=11, weight="bold")
flecha(6.5, 0.9, 6.5, yb - 0.38)
ax.text(6.65, 0.75, "p(t) = 8cos(24000t)", fontsize=10.5, ha="left", color="tab:red")
flecha(6.88, yb, 8.6, yb)
ax.text(7.75, yb + 0.25, "c(t)", ha="center", fontsize=12, weight="bold")
flecha(10.1, yb, 12.0, yb)
ax.text(11.05, yb + 0.25, "s(t)", ha="center", fontsize=12, weight="bold")

for x, n in [(4.75, "①"), (7.0, "②"), (7.75, "③"), (11.05, "④")]:
    ax.text(x, yb - 0.75 if n != "②" else 1.35, n, ha="center", fontsize=16, color="darkgreen")
ax.text(6.0, 4.0, "Problema 2 — Sistema y espectro en cada punto", ha="center",
        fontsize=15, weight="bold")


# ---------------- espectros ----------------
def rayas(ax, comp, color, xlim, ymax, titulo, filtro=None, portadora=None):
    if filtro:
        ax.axvspan(*filtro, color="gold", alpha=0.25)
        ax.plot([xlim[0], filtro[0], filtro[0], filtro[1], filtro[1], xlim[1]],
                [0, 0, ymax * 0.9, ymax * 0.9, 0, 0], ls="--", color="darkgoldenrod", lw=1.4)
        ax.text(sum(filtro) / 2, ymax * 0.93, "Filtro: 2 – 4.5 kHz (pasa)", ha="center",
                fontsize=9, color="darkgoldenrod")
    for i, (f, A, c, lab) in enumerate(comp):
        col = c or color
        ax.vlines(f, 0, A, color=col, lw=4)
        ax.plot(f, A, "o", color=col, ms=8)
        ax.text(f, A + ymax * 0.03, lab, ha="center", fontsize=8.8)
    if portadora:
        ax.plot(portadora, 0, "x", color="red", ms=11, mew=2.5)
        ax.text(portadora, ymax * 0.06, "portadora\nsuprimida", ha="center", fontsize=8, color="red")
    ax.axhline(0, color="black", lw=1)
    ax.set_xlim(*xlim)
    ax.set_ylim(0, ymax)
    ax.set_title(titulo, fontsize=11.5, weight="bold")
    ax.set_xlabel("f (Hz)")
    ax.set_ylabel("Amplitud (V)")
    ax.grid(alpha=0.3)


# ① m(t)
a1 = fig.add_subplot(gs[1, 0])
rayas(a1, [(hz(600), 3, "tab:blue", "3 V\n95.5 Hz\n(600 rad/s)"),
           (hz(1000), 1.5, "tab:purple", "1.5 V\n159.2 Hz\n(1000 rad/s)")],
      None, (0, 250), 4.6, "① Paso 2 – Sumador: m(t) = m₁(t) + m₂(t)")
a1.text(125, 4.1, "Sumar no crea frecuencias nuevas", ha="center", fontsize=9.5, style="italic")

# ② p(t)
a2 = fig.add_subplot(gs[1, 1])
rayas(a2, [(hz(24000), 8, "tab:red", "8 V\n3819.7 Hz\n(24000 rad/s)")],
      None, (3500, 4150), 10.5, "② Portadora: p(t) = 8cos(24000t)")

# ③ c(t)
comp_c = [(hz(23000), 6, "tab:purple", "6 V\n3660.6"),
          (hz(23400), 12, "tab:blue", "12 V\n3724.2"),
          (hz(24600), 12, "tab:blue", "12 V\n3915.2"),
          (hz(25000), 6, "tab:purple", "6 V\n3978.9")]
a3 = fig.add_subplot(gs[2, 0])
rayas(a3, comp_c, None, (3500, 4150), 16, "③ Paso 3 – Multiplicador: c(t) = m(t)·p(t)",
      portadora=hz(24000))
a3.annotate("", xy=(hz(23000), 8.2), xytext=(hz(24000), 8.2),
            arrowprops=dict(arrowstyle="<->", color="tab:purple"))
a3.text(hz(23500), 8.9, "−1000 rad/s", ha="center", fontsize=8, color="tab:purple", bbox=dict(fc="white", ec="none", pad=0.5))
a3.annotate("", xy=(hz(24000), 8.2), xytext=(hz(25000), 8.2),
            arrowprops=dict(arrowstyle="<->", color="tab:purple"))
a3.text(hz(24500), 8.9, "+1000 rad/s", ha="center", fontsize=8, color="tab:purple", bbox=dict(fc="white", ec="none", pad=0.5))
a3.text(hz(24000), 14.6, "BLI  ←  ωp  →  BLS", ha="center", fontsize=9.5)

# ④ s(t)
a4 = fig.add_subplot(gs[2, 1])
rayas(a4, [(f, A, c, "") for f, A, c, _ in comp_c], None, (1500, 5000), 16, "④ Paso 5 – Filtro: s(t) = c(t)",
      filtro=(2000, 4500))
a4.text(2750, 8.5, "Las 4 rayas están\nentre 2000 y 4500 Hz:\n\n6 V en 3660.6 Hz\n12 V en 3724.2 Hz\n12 V en 3915.2 Hz\n6 V en 3978.9 Hz", ha="center", fontsize=9.5,
        bbox=dict(fc="white", ec="0.6"))

fig.text(0.5, 0.035,
         "Azul: viene de m₁ (amplitud 3·8/2 = 12 V)     Morado: viene de m₂ (amplitud 1.5·8/2 = 6 V)     "
         "BLI/BLS = banda lateral inferior/superior",
         ha="center", fontsize=10)
fig.text(0.5, 0.015,
         "s(t) = 6cos(23000t) + 12cos(23400t) + 12cos(24600t) + 6cos(25000t) V   (DSB-SC, f = ω/2π)",
         ha="center", fontsize=11, weight="bold")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "problema2_dibujo.png")
fig.savefig(out, dpi=110, bbox_inches="tight")
print("Guardado:", out)
