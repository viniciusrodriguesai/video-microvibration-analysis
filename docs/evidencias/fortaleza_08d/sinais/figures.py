"""Draw figures from aggregate tables only. No private input or signal replay."""
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from src.acquisition import Monitor
from .verify import HERE, groups, rows

BLUE, RED, GREEN, INK = "#005D90", "#B34013", "#007263", "#172D40"
STYLES = [(BLUE, "o", "-"), (RED, "s", "--"), (GREEN, "^", ":")]
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8E9CA7",
         "axes.titlelocation": "left", "axes.titleweight": "bold", "axes.titlepad": 9,
         "axes.grid": True, "axes.axisbelow": True, "grid.color": "#DDE5E9",
         "text.color": INK, "axes.labelcolor": INK, "axes.labelsize": 11, "font.size": 10,
         "xtick.color": INK, "ytick.color": INK, "legend.frameon": False}


def extract(data, key):
    return np.array([float(r[key]) for r in data])


def title(fig, headline, explanation):
    fig.text(.075, .95, headline, fontsize=17, fontweight="bold")
    fig.text(.075, .907, explanation, fontsize=11)


def spectrum(ax, data, color, ls="-"):
    p = extract(data, "psd")
    if np.any(p <= 0):
        raise ValueError("Log axis requires positive PSD")
    ax.semilogy(extract(data, "file_hz"), p, color=color, linestyle=ls, lw=1.6)
    ax.set(xlim=(0, 30), xticks=range(0, 31, 5))


def ruler(data, spectra):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.8), sharex="col")
    fig.subplots_adjust(top=.785, bottom=.15, left=.092, right=.975, wspace=.25, hspace=.30)
    title(fig, "Régua   /   O pico persiste enquanto a amplitude cai",
          "Posições aparentes na janela de 480 quadros. Cada ponto à esquerda resume 120 quadros.")
    sets = [("R7274", "tardia"), ("R7273", "tardia"), ("R7273", "central")]
    for (clip, win), (color, marker, ls) in zip(sets, STYLES):
        blocks = data[clip, win, "F"]
        for row, (ch, key) in enumerate((("A", "x_peak_px"), ("F", "y_peak"))):
            v = extract(blocks, key)
            axes[row, 0].semilogy(range(1, 5), v, marker=marker, color=color, ls=ls, lw=1.9,
                                  label=f"{clip} · {win}", markersize=7)
            spectrum(axes[row, 1], spectra[clip, win, ch], color, ls)
    for row, name in enumerate(("Borda A", "Fundo F")):
        a, b = axes[row]
        a.set(title=f"{name}  ·  projeção em 1/12 ciclo por quadro",
              ylabel="Amplitude (px)", xticks=[1, 2, 3, 4], xlim=(.84, 4.16))
        b.set(title=f"{name}  ·  densidade espectral", ylabel="PSD (px²/Hz de arquivo)")
        b.axvline(20, ls="--", lw=1, color=INK, zorder=0)
    for col in axes.T:
        bounds = [a.get_ylim() for a in col]
        for a in col:
            a.set_ylim(min(b[0] for b in bounds), max(b[1] for b in bounds))
    axes[1, 0].set_xlabel("Bloco na janela, em ordem temporal")
    axes[1, 1].set_xlabel("Frequência (Hz de arquivo)")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), ncols=3, loc="upper left",
               bbox_to_anchor=(.066, .889))
    fig.text(.075, .035, "Escalas verticais log₁₀. A linha vertical indica 20 Hz de arquivo. "
             "A janela tardia de R7273 tem cadência de 239,95 quadros/s.")
    return fig


def fan(cross, spectra, metrics):
    fig, axes = plt.subplots(3, 4, figsize=(12.5, 8.3), sharey="row", height_ratios=[1, 1, .83])
    fig.subplots_adjust(top=.82, bottom=.14, left=.085, right=.979, wspace=.14, hspace=.34)
    title(fig, "Ventilador   /   Coincidência entre suporte e brilho das pás",
          "Os círculos vazios marcam o maior pico elegível em 480 quadros. V7280 é o provável controle.")
    for i, clip in enumerate(("V7280", "V7281", "V7282", "V7283")):
        axes[0, i].set_title(clip)
        for j, (ch, color) in enumerate((("S", BLUE), ("P", RED))):
            key = clip, "central", ch
            data = spectra[key]
            a = axes[j, i]
            spectrum(a, data, color)
            peak = data[int(metrics[key][0]["k"])]
            a.plot(float(peak["file_hz"]), float(peak["psd"]), "o", mec=color,
                   mfc="white", mew=1.6, ms=6)
            a.set_xticks(range(0, 31, 10))
            if j == 0:
                a.tick_params(labelbottom=False)
        a = axes[2, i]
        for window, shift, marker, color in (("central", -.09, "o", BLUE), ("cauda", .09, "^", RED)):
            samples = cross[clip, window, "P"]
            x = np.arange(len(samples))+shift
            if window == "central":
                a.vlines(x, extract(samples, "leave_min"), extract(samples, "leave_max"),
                         color=INK, lw=2)
            a.scatter(x, extract(samples, "coherence"), marker=marker, s=44, color=color, zorder=3)
        a.set(xlim=(-.5, 2.5), xticks=[0, 1, 2], xticklabels=["15,5", "18,5", "25,5"],
              ylim=(-.045, 1.045), yticks=[0, .5, 1], yticklabels=["0", "0,5", "1"])
    axes[0, 0].set_ylabel("S · PSD (px²/Hz)")
    axes[1, 0].set_ylabel("P · PSD (níveis²/Hz)")
    axes[2, 0].set_ylabel("Coerência S–P (γ²)")
    fig.text(.075, .868, "PSD em escala log₁₀. Todas as frequências estão em Hz de arquivo.")
    fig.legend(handles=[Line2D([], [], ls="", marker=m, color=c, label=t) for m, c, t in
               (("o", BLUE, "Central · 4 blocos"), ("^", RED, "Cauda · 2 blocos"),
                ("|", INK, "Faixa ao omitir um bloco da central"))], ncols=3,
               loc="lower left", bbox_to_anchor=(.064, .038), markerscale=1.3)
    fig.text(.075, .018, "A cauda reutiliza os dois últimos blocos. As faixas medem sensibilidade, sem interpretação probabilística.")
    return fig


def run(out, source=HERE):
    out.mkdir(parents=True)
    with (out/"memory.csv").open("x", newline="") as stream, mpl.rc_context(STYLE):
        monitor = Monitor(stream)
        spectra = groups(rows(source, "spectra"), "channel")
        for name, draw, args in (("regua", ruler, (groups(rows(source, "blocks"), "y"), spectra)),
                                 ("ventilador", fan, (groups(rows(source, "cross"), "y"),
                                                       spectra, groups(rows(source, "metrics"), "channel")))):
            fig = draw(*args)
            monitor.record(name, True)
            with (out/(name + ".png")).open("xb") as dest:
                fig.savefig(dest, format="png", dpi=150, facecolor="white", metadata={"Software": "Matplotlib"})
            plt.close(fig)
            monitor.record(name, True)
        monitor.record("done", True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
