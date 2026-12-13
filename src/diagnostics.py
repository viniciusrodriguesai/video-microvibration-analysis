"""Private CP02 diagnostic panels. Use only verified measurement products."""
import argparse
import json
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

from .acquisition import Monitor
from .experiment import read_sealed
from .survey import patches


def sample_indices(x):
    if not np.isfinite(x).any():
        raise ValueError("Sem posição válida")
    return sorted({0, len(x)//2, len(x)-1, int(np.nanargmin(x)), int(np.nanargmax(x))})


def draw_channel(ax, x, y, key, unit):
    color = {"A": "#15558c", "F": "#a34208", "L": "#346749"}[key]
    ax.plot(x, y, color=color, linewidth=1.2)
    ax.grid(alpha=.22)
    ax.set_ylabel(f"{key}  ({unit})")
    ax.margins(x=.01)


def _signals(folder, rows, label, path):
    fig = Figure(figsize=(11, 6), layout="constrained")
    axes = fig.subplots(3, 2, sharex="col")
    fig.suptitle(label+"   ·   sinais brutos centrados e amplitudes unilaterais", weight="bold")
    for (left, right), key in zip(axes, "AFL"):
        unit = "níveis" if key == "L" else "px"
        if key+"_centered" not in rows.dtype.names:
            left.text(.1, .5, "Série incompleta ou relógio inválido")
            continue
        draw_channel(left, rows["local_s"], rows[key+"_centered"], key, unit)
        f, a, _ = np.loadtxt(folder/f"{key}_fft.csv", skiprows=1, delimiter=",").T
        draw_channel(right, f, a, key, unit)
    axes[0, 0].set_title("Tempo local · escalas verticais próprias")
    axes[0, 1].set_title("Hann periódica · 0 a 30 Hz de arquivo")
    axes[2, 0].set_xlabel("Tempo de arquivo (s)")
    axes[2, 1].set_xlabel("Frequência de arquivo (Hz)")
    fig.savefig(path, dpi=120)
    fig.clear()


def _edges(folder, info, rois, rows, label, path):
    fig = Figure(figsize=(10, 3.6), layout="constrained")
    axes = fig.subplots(2, 5)
    fig.suptitle(label+"   ·   início, meio, fim e extremos de cada borda", weight="bold")
    for group, key in zip(axes, "AF"):
        source, box, *_ = rois[key]
        frames = patches(folder, info, source, box)
        pos = rows[key+"_position"]
        for ax in group:
            ax.set_axis_off()
        if not np.isfinite(pos).any():
            continue
        for ax, i in zip(group, sample_indices(pos)):
            index = int(rows["frame"][i])
            ax.imshow(frames[index], interpolation="nearest", vmin=0, vmax=255, cmap="gray")
            ax.axhline(pos[i]-box[1], lw=1, color="#00dcff")
            ax.set_title(f"{key}  ·  {index}", fontsize=10)
    fig.savefig(path, dpi=110)
    fig.clear()


def _comparison(pair, out):
    fig = Figure(figsize=(11, 6), layout="constrained")
    axes = fig.subplots(2, 2, sharex="col", sharey="col")
    fig.suptitle("Régua   ·   sensibilidade à duração da janela", weight="bold")
    for (left, right), window in zip(axes, ("tardia", "cauda")):
        for ident, color, style in [("R7274", "#15558c", "-"), ("R7273", "#a34208", "--")]:
            folder = pair/ident/window
            rows = np.genfromtxt(folder/"signals.csv", delimiter=",", names=True)
            if "A_centered" not in rows.dtype.names:
                continue
            f, a, _ = np.loadtxt(folder/"A_fft.csv", delimiter=",", skiprows=1).T
            left.plot(rows["local_s"], rows["A_centered"], style, color=color, lw=1, label=ident)
            right.semilogy(f, np.where(a > 0, a, np.nan), style, color=color, lw=1.5, label=ident)
        left.set_ylabel(window.capitalize()+" · A (px)")
        right.set_ylabel("Amplitude de A (px, log)")
        for ax in (left, right):
            ax.grid(alpha=.25)
            ax.legend(loc="upper right", framealpha=.9)
    axes[0, 0].set_title("Deslocamento centrado")
    axes[0, 1].set_title("Hann periódica · amplitudes positivas")
    axes[1, 0].set_xlabel("Tempo desde o início da janela (s de arquivo)")
    axes[1, 1].set_xlabel("Frequência de arquivo (Hz)")
    fig.savefig(out/"comparacao.png", dpi=130)
    fig.clear()


def render(cp, pair, out):
    out.mkdir(parents=True)
    with (out/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        results = json.loads((pair/"results.json").read_text(encoding="utf8"))
        index = read_sealed(cp/"CP01.json", results["cp01"])["files"]
        _comparison(pair, out)
        for ident, entry in results["clips"].items():
            folder = cp/"leitura6"/ident
            info = read_sealed(folder/"complete.json", index[f"leitura6/{ident}/complete.json"])
            for name, (i, j, _) in entry["plan"]["windows"].items():
                if "blocked" in entry[name]:
                    continue
                src = pair/ident/name
                rows = np.genfromtxt(src/"signals.csv", delimiter=",", names=True)
                label = f"{ident}  [{i}, {j})"
                _signals(src, rows, label, out/f"{ident}_{name}.png")
                monitor.record(label+"_signals", True)
                _edges(folder, info, entry["plan"]["rois"], rows, label,
                       out/f"{ident}_{name}_edges.png")
                monitor.record(label+"_edges", True)
        monitor.record("end", True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("cp01", "pair", "out"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    render(args.cp01, args.pair, args.out)
