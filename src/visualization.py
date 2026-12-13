"""File-clock diagnostics. Display scaling never changes source coordinates."""
import cv2
import numpy as np

from .video import save_png


def overlays(dest, out, info, plan, indices):
    from .survey import patches
    colors = [(0, 215, 255), (230, 210, 0), (100, 245, 80), (240, 120, 225),
              (100, 150, 255), (240, 160, 100), (205, 235, 155)]
    for j, i in enumerate(info["samples"]):
        frame = cv2.imdecode(np.fromfile(dest / f"{i}.png", np.uint8), 1)
        if frame is None or list(frame.shape[:2][::-1]) != list(info["size"]):
            raise ValueError("Amostra de inspeção inválida")
        # The main box comes first in the plan. Paint it last on shared sides.
        for k, (label, (_, (x, y, w, h), *_)) in reversed(list(enumerate(plan["rois"].items()))):
            color = colors[k % len(colors)]
            cv2.rectangle(frame, (x, y), (x+w-1, y+h-1), color, 1)
            anchor = (x+w+5 if label[-1].isdigit() else max(0, x-22), max(15, y+10))
            cv2.putText(frame, label, anchor, cv2.FONT_HERSHEY_SIMPLEX, .52, (24, 24, 24), 3)
            cv2.putText(frame, label, anchor, cv2.FONT_HERSHEY_SIMPLEX, .52, color, 1, cv2.LINE_AA)
        save_png(out / ("rois.png" if not j else f"rois_{i}.png"), frame)
    # One row per audited frame. Use original pixels and show the entire box.
    canvas = np.full((46+90*len(indices), 130+200*len(plan["rois"]), 3), 30, np.uint8)
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(canvas, info["id"], (10, 28), font, .62, (240, 240, 240), 1)
    for k, (label, (key, box, *_)) in enumerate(plan["rois"].items()):
        x = 130+200*k
        data = patches(dest, info, key, box)
        cv2.putText(canvas, label, (x, 28), font, .62, colors[k % len(colors)], 2)
        scale = min(190/box[2], 84/box[3])
        for j, i in enumerate(indices):
            y = 46+90*j
            if not k:
                cv2.putText(canvas, str(i), (10, y+45), font, .6, (215, 215, 215), 1)
            tile = cv2.resize(data[i], None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
            canvas[y:y+tile.shape[0], x:x+tile.shape[1]] = tile[:, :, None]
        del data
    save_png(out / "inspecao.png", canvas)


def diagnostics(out, ident, pts, timing, mad, series, main, coarse):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = Figure(figsize=(11, 9), dpi=115, layout="constrained")
    FigureCanvasAgg(fig)
    axes = fig.subplots(6, 1, sharex=True)
    t = (np.array(pts)-pts[0])/2400
    a, b = main["start"], main["stop"]
    labels = ["ΔPTS (ms)", "Resíduo (ms)", "Mudança BGR¹", "Seção y (px)" if coarse is not None
              else "Pás (cinza)", "Referência (px)", "Luz (cinza)"]
    for ax, name in zip(axes, labels):
        ax.axvspan(t[a], t[b-1], color="#c4ebdf", alpha=.6)
        ax.grid(color="#dce5ec", linewidth=.55)
        ax.set_ylabel(name)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].scatter(t[1:], np.diff(pts)/2.4, s=3, c="#155772")
    axes[1].plot(t, 1000*(t-np.linspace(0, t[-1], len(pts))), color="#155772", lw=.9)
    axes[2].plot(t[1:], mad, color="#a94a32", lw=.8)
    if coarse is not None:
        axes[3].plot(t, coarse, lw=.8)
        axes[3].invert_yaxis()
    elif "P" in series:
        axes[3].plot(t, [q["gray"] for q in series["P"]], lw=.8)
    if "F" in series:
        axes[4].plot(t, [q["pixel"] if q["ok"] else np.nan for q in series["F"]], lw=.8)
    axes[5].plot(t, [q["gray"] for q in series["L"]], lw=.8)
    axes[5].set_xlabel("Tempo do arquivo (s)      •      ¹ média absoluta em grade a cada 16 px, entre quadros")
    axes[0].set_title(f"{ident}   /   {len(pts)} quadros    •    faixa sombreada [{a}, {b})"
                      f"    •    teste a {timing['upper_file_hz']} Hz de arquivo", loc="left")
    fig.savefig(out / "diagnostico.png")
    fig.clear()
