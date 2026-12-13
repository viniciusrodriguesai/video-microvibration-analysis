"""CP07. Build report figures and tables from published results, without footage."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .experiment import _save_rows

BASE = Path(__file__).resolve().parents[1]/"docs/evidencias"
OLD = BASE/"fortaleza_04_05"
NEW = BASE/"fortaleza_06_07"
INK, BLUE, RED, TEAL = "#162e48", "#2464a0", "#ad3b20", "#00766f"


def read(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def comparison():
    gains = {(r["name"], r["alpha"]): r for r in read(OLD/"gains.csv")}
    stress = {r["alpha"]: r for r in read(OLD/"stress.csv")
              if r["clip"] == "R7274" and r["window"] == "tardia" and r["channel"] == "A"}
    for alpha in ("0", "1", "2", "5", "10"):
        nominal, noise, large = (gains[key, alpha] for key in ("nominal", "static_noise", "large"))
        rejected = stress[alpha]
        yield dict(alpha=alpha, ideal=nominal["ideal_total"], measured=nominal["gain"],
                   error_px=nominal["amplitude_error_px"], synthetic_hz=nominal["frequency_hz"],
                   image_rmse=nominal["image_rmse"], clipping=nominal["clipping"],
                   static_noise_rms_px=noise["output_bin_rms_px"],
                   large_gain=large["gain"], large_status=large["status"],
                   large_clipping=large["clipping"], rejected_ruler_lost=rejected["lost"],
                   rejected_ruler_clipping=rejected["edge_clipping"],
                   rejected_ruler_plateau_sd=rejected["plateau_sd_gray"],
                   rejected_ruler_rms_px=rejected["band_rms_px"])


def layout(title, subtitle):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.8))
    fig.subplots_adjust(left=.09, right=.97, top=.73, bottom=.2, wspace=.32)
    fig.text(.045, .89, title, fontsize=21, weight="bold", color=INK)
    fig.text(.045, .82, subtitle, fontsize=12, color="#455d70")
    for ax in axes:
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", color="#dfe6eb")
        ax.set_axisbelow(True)
    return fig, axes


def synthetic(output, rows):
    fig, (ax, bx) = layout("Amplificação e ruído no ensaio sintético",
                           "Tom de 20 Hz  ·  Pico de 0,20 px  ·  λ = 32 px  ·  480 quadros úteis")
    def values(key):
        return np.array([float(r[key]) for r in rows])

    x = values("alpha")
    ax.plot(x, values("ideal"), "--", label="Ideal em banda", color=INK)
    ax.plot(x, values("measured"), "o-", label="Medido", color=TEAL, lw=2.3)
    ax.legend(frameon=False)
    ax.set(ylabel="Ganho total (×)", ylim=(0, 12))
    bars = bx.bar(np.arange(len(rows)), values("static_noise_rms_px"), width=.57, color=BLUE)
    bx.axhline(.01, color=RED, ls="--")
    bx.text(-.4, .0103, "Limite do controle", color=RED)
    bx.bar_label(bars, fmt="%.5f", padding=4, fontsize=10)
    bx.set(ylabel="Estático com ruído · RMS em banda (px)", ylim=(0, .0115))
    for panel, ticks in ((ax, x), (bx, np.arange(len(rows)))):
        panel.set_xticks(ticks, [r["alpha"] for r in rows])
        panel.set_xlabel("Ganho adicional α")
    fig.text(.045, .045, "Frequência preservada nos cinco ganhos. O controle usa σ = 2/255 e uma realização.",
             color=INK, fontsize=11)
    fig.savefig(output/"synthetic.png", dpi=160)
    plt.close(fig)


def field(output):
    fig, (ax, bx) = layout("Experimentos reais  ·  G6 bloqueado",
                           "Régua com reflexão temporal e ventilador sem amplificação  ·  Resultados exploratórios")
    bounds = read(NEW/"boundaries.csv")
    old = read(OLD/"guards.csv")
    for i, (name, label, color) in enumerate((("tardia", "Principal", BLUE), ("cauda", "Cauda", TEAL))):
        def selected(r):
            return r["clip"] == "R7274" and r["window"] == name and r["pad"] == "240"

        prior = next(r for r in old if selected(r) and r["smaller"] == "45" and r["larger"] == "90")
        data = [prior]+[r for r in bounds if selected(r) and r["right"] == "48"]
        for j, r in enumerate(data):
            x = j+(i-.5)*.34
            if r["relative"]:
                y = 100*float(r["relative"])
                ax.bar(x, y, width=.31, color=color, label=label if j == 0 else None)
                ax.text(x, y+.1, f"{y:.2f}", ha="center", fontsize=10)
            else:
                ax.text(x, .32, "×", color=RED, ha="center", fontsize=18)
    ax.set_xticks(range(4), ["45/45\nCP05", "60/48", "72/48", "120/48"])
    ax.set(ylabel="Régua · diferença RMS (%)", xlabel="Guardas iniciais esquerda/direita (quadros)", ylim=(0, 6.3))
    ax.axhline(1, ls="--", color=RED, label="Limite de 1%")
    ax.legend(frameon=False, fontsize=10)
    rows = [r for r in read(NEW/"contrast.csv") if r["channel"] == "S" and r["n"] == "480"]
    for i, (key, label, color) in enumerate((("target_px", "Suporte", TEAL),
                                               ("background_px", "Fundo", BLUE),
                                               ("control_px", "Controle", "#8594a5"))):
        bx.bar(np.arange(3)+(i-1)*.24, [float(r[key]) for r in rows], width=.23,
               color=color, label=label)
    bx.set_xticks(range(3), [f"IMG_{r['clip'][1:]}\nk = {r['k']}" for r in rows])
    bx.set(ylabel="Ventilador · RMS em banda (px)", xlabel="Pico do suporte em 480 quadros", ylim=(0, .14))
    bx.legend(frameon=False, fontsize=10, loc="upper left", ncol=2)
    fig.text(.045, .04, "×  Rastreio inválido na guarda longa.      Os picos de 7282 e 7283 coincidem com os da região das pás.",
             color=INK, fontsize=11)
    fig.savefig(output/"field.png", dpi=160)
    plt.close(fig)


def run(output):
    output.mkdir(parents=True)
    rows = list(comparison())
    _save_rows(output/"comparison.csv", rows)
    synthetic(output, rows)
    field(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(**vars(parser.parse_args()))
