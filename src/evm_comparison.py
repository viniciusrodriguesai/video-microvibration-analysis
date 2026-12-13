"""Render the CP04 synthetic comparison and CP05 sensitivity figures."""
import argparse
import csv
from pathlib import Path
from zlib import crc32

import cv2
import numpy as np

from .acquisition import Monitor
from .evm_validation import FPS
from .video import open_video, write_json

ALPHAS = (0, 5, 10)
COLORS = ("#496674", "#007b76", "#b35324")
SIZE = (1152, 540)
PLAYBACK = 30


def _read(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def _frame(panels, index):
    image = np.full((SIZE[1], SIZE[0], 3), (48, 35, 24), np.uint8)

    def label(text, x, y, scale=.58, color=(240, 237, 230)):
        cv2.putText(image, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv2.LINE_AA)

    label("EVM   /   MOVIMENTO SINTETICO", 24, 40, .85)
    label(f"20 Hz   |   pico 0.20 px   |   {PLAYBACK} fps   |   velocidade 1/{FPS//PLAYBACK}x", 530, 39, .56)
    label("Textura ampliada 7x na tela    /    linha vertical = centro de referencia", 24, 78)
    for col, (alpha, pixels, trace, gain) in enumerate(panels):
        left = 24 + col*376
        center = left+168
        color = [(240, 217, 168), (189, 221, 85), (67, 169, 255)][col]
        label(f"alfa {alpha}", left, 126, .85, color)
        label(f"medido {gain:.2f}x", left+170, 126, .63, color)
        stripe = np.rint(np.clip(pixels[index, 40:88], 0, 1)*255).astype(np.uint8)
        enlarged = cv2.resize(stripe[None, :], (336, 144), interpolation=cv2.INTER_NEAREST)
        image[145:289, left:left+336] = enlarged[..., None]
        cv2.line(image, (center+3, 145), (center+3, 288), color, 1)
        label("Posicao aparente (px)", left, 323, .54)
        for value in (-2, 0, 2):
            y = 410-30*value
            label(str(value), left, y+5, .43)
            cv2.line(image, (left+28, y), (left+335, y), (97, 85, 72), 1)
        start = max(0, index-48)
        positions = np.arange(start, index+1)
        x = left+334-(index-positions)*6.3
        y = 410-30*trace[positions]
        points = np.rint(np.column_stack([x, y])).astype(np.int32)
        cv2.polylines(image, [points], False, color, 2, cv2.LINE_AA)
        cv2.circle(image, tuple(points[-1]), 4, color, -1, cv2.LINE_AA)
    label("Historico de 0.20 s    /    mesma escala nos tres paineis", 24, 517, .55)
    label(f"t = {index/FPS:.3f} s   |   quadro {index+1:03d} / {len(panels[0][1])}", 750, 517, .55)
    return image


def movie(source, output, rows, monitor):
    panels = []
    for alpha in ALPHAS:
        row = next(r for r in rows if r["name"] == "nominal" and int(r["alpha"]) == alpha)
        with np.load(source/f"alpha_{alpha}.npz") as data:
            panels.append((alpha, data["pixels"], data["trace"], float(row["gain"])))
    path = output/"comparison.avi"
    writer = cv2.VideoWriter(str(path), cv2.CAP_FFMPEG, cv2.VideoWriter_fourcc(*"FFV1"), PLAYBACK, SIZE)
    checksums = []
    try:
        if not writer.isOpened():
            raise OSError("FFV1 indisponível")
        for i in range(len(panels[0][1])):
            frame = _frame(panels, i)
            checksums.append(crc32(frame))
            writer.write(frame)
            monitor.record("encode")
    finally:
        writer.release()
    with open_video(path, sequential=True) as capture:
        if capture.get(cv2.CAP_PROP_FPS) != PLAYBACK:
            raise ValueError("Cadência de reprodução divergente")
        for checksum in checksums:
            ok, image = capture.read()
            if not ok or image.shape[:2][::-1] != SIZE or crc32(image) != checksum:
                raise ValueError("Vídeo comparativo divergente")
            monitor.record("reread")
        if capture.read()[0]:
            raise ValueError("Quadros extras")
    return dict(frames=len(checksums), fps=PLAYBACK, speed=PLAYBACK/FPS, size=SIZE, codec="FFV1",
                verified="CRC32 per decoded frame", alphas=ALPHAS)


def plots(rows, guards, output, monitor):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 11,
                         "axes.titleweight": "bold", "axes.titlelocation": "left"})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    for ax, field, title, unit in zip(axes, ("gain", "image_rmse"),
                                      ("Ganho aparente", "Erro frente à textura ideal"),
                                      ("Razão RMS em banda", "RMSE de luminância normalizada")):
        if field == "gain":
            ax.plot([0, 10], [1, 11], color="#83888c", ls="--", label="Ideal em banda")
        for color, name, label in zip(COLORS, ("nominal", "damped", "large"),
                                      ("0,20 px", "0,35 px amortecido", "1,00 px")):
            selected = [r for r in rows if r["name"] == name]
            ax.plot([int(r["alpha"]) for r in selected], [float(r[field]) for r in selected],
                    "o-", color=color, label=label)
            for r in selected:
                if r["status"] == "limit":
                    ax.scatter(int(r["alpha"]), float(r[field]), s=145, facecolor="none", edgecolor=color)
        ax.set(title=title, xlabel="Ganho adicional α", ylabel=unit, xticks=[0, 1, 2, 5, 10])
        ax.grid(alpha=.2)
        ax.legend(frameon=False, fontsize=9)
    fig.suptitle("20 Hz sintéticos  ·  λ = 32 px  ·  círculos abertos indicam limite excedido")
    fig.savefig(output/"gains.png", dpi=150)
    plt.close(fig)
    monitor.record("plot", True)
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained", sharey=True)
    for ax, (ident, name) in zip(axes.flat, [(i, n) for i in ("R7274", "R7273") for n in ("tardia", "cauda")]):
        for pad, label, color in zip((0, FPS), ("Periódica", "Reflexão"), COLORS):
            selected = [r for r in guards if r["clip"] == ident and r["window"] == name
                        and int(r["pad"]) == pad and int(r["larger"]) == 2*int(r["smaller"])]
            ax.plot([int(r["larger"]) for r in selected], [100*float(r["relative"]) for r in selected],
                    "o-", color=color, label=label)
        ax.axhline(1, color=COLORS[2], ls="--", label="Limite de 1%")
        ax.set(title=f"{ident}  ·  {name}", ylabel="Diferença RMS (%)", yscale="log",
               xlabel="Guarda maior, 2r (quadros)")
        ax.grid(alpha=.2)
    axes[0, 0].legend(frameon=False, fontsize=9)
    fig.suptitle("Sensibilidade temporal da correção  ·  mesmo trecho útil com guardas r e 2r")
    fig.savefig(output/"guards.png", dpi=150)
    plt.close(fig)


def generate(root, output):
    output.mkdir(parents=True)
    rows = _read(root/"cp04/gains.csv")
    guards = _read(root/"cp05/guards.csv")
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        report = movie(root/"cp04", output, rows, monitor)
        plots(rows, guards, output, monitor)
        monitor.record("end", True)
    write_json(output/"comparison.json", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    cv2.setNumThreads(1)
    generate(**vars(parser.parse_args()))
