# -*- coding: utf-8 -*-
"""
IEC445 - Problema 2: espectro de c(t) y s(t)
m1 = 3cos(600t), m2 = 1.5cos(1000t), p = 8cos(24000t)  (omega en rad/s)
c(t) = [m1 + m2]·p   (DSB-SC);  filtro pasa-banda 2 kHz - 4.5 kHz
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

A1, w1 = 3.0, 600.0
A2, w2 = 1.5, 1000.0
Ap, wp = 8.0, 24000.0
f_lo, f_hi = 2000.0, 4500.0

# componentes de c(t): (omega, amplitud, etiqueta)
comp = [
    (wp - w2, A2 * Ap / 2, "ωp − ω2"),
    (wp - w1, A1 * Ap / 2, "ωp − ω1"),
    (wp + w1, A1 * Ap / 2, "ωp + ω1"),
    (wp + w2, A2 * Ap / 2, "ωp + ω2"),
]
f = lambda w: w / (2 * np.pi)

# verificación numérica (proyección de c(t) sobre cada coseno)
fs, T = 200000.0, 2.0
t = np.arange(0, T, 1 / fs)
c = (A1 * np.cos(w1 * t) + A2 * np.cos(w2 * t)) * Ap * np.cos(wp * t)
for w, A, _ in comp:
    An = 2 * np.mean(c * np.cos(w * t))   # proyección sobre cos(ωt)
    print("ω = %6.0f rad/s  f = %7.1f Hz  A teórica = %4.1f V  A numérica = %5.2f V" % (w, f(w), A, An))

fig, axs = plt.subplots(2, 1, figsize=(11, 8.5), sharex=True)
titulos = ["Espectro de c(t) = [m₁(t) + m₂(t)]·p(t)   (DSB-SC)",
           "Espectro de s(t) a la salida del filtro pasa-banda (2 kHz – 4.5 kHz)"]
colores = ["tab:blue", "tab:green"]

for i, ax in enumerate(axs):
    ax.axvspan(f_lo, f_hi, color="gold", alpha=0.18 if i == 1 else 0.08,
               label="Banda del filtro: 2 – 4.5 kHz")
    if i == 1:
        xs = [1500, f_lo, f_lo, f_hi, f_hi, 5000]
        ys = [0, 0, 14, 14, 0, 0]
        ax.plot(xs, ys, color="darkgoldenrod", ls="--", lw=1.5, label="Respuesta ideal del filtro")
    offs = [(-70, "right", -1.3), (-25, "right", -2.4), (25, "left", -2.4), (70, "left", -1.3)]
    for (w, A, lab), (dx, ha, yl) in zip(comp, offs):
        ax.vlines(f(w), 0, A, color=colores[i], lw=4)
        ax.plot(f(w), A, "o", color=colores[i], ms=9)
        ax.text(f(w) + dx, A + 0.3, "%g V | %.1f Hz | %d rad/s" % (A, f(w), w),
                ha=ha, fontsize=9)
        ax.text(f(w), yl, lab, ha="center", fontsize=8.5, color="0.3")
    # portadora suprimida
    ax.plot(f(wp), 0, "x", color="red", ms=12, mew=2.5)
    ax.annotate("portadora suprimida: %.1f Hz (24000 rad/s)" % f(wp), xy=(f(wp), 0.3),
                xytext=(f(wp), 15.3), ha="center", fontsize=9, color="red",
                arrowprops=dict(arrowstyle="->", color="red", lw=1))
    ax.set_ylim(-2.8, 17)
    ax.set_ylabel("Amplitud (V)")
    ax.set_title(titulos[i], fontsize=12.5, weight="bold")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=9)

axs[1].set_xlim(1500, 5000)
axs[1].set_xlabel("Frecuencia (Hz)     [f = ω / 2π]")
fig.text(0.5, 0.005,
         "c(t) = s(t) = 6cos(23000t) + 12cos(23400t) + 12cos(24600t) + 6cos(25000t) V"
         "  —  las 4 rayas caen dentro del filtro",
         ha="center", fontsize=10.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "problema2_espectro.png")
fig.savefig(out, dpi=110)
print("Guardado:", out)
