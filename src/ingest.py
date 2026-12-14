"""Fortaleza C1. File seconds only, no physical clock inference."""
import hashlib
import math
import re
from collections import Counter

import numpy as np


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_source(path, row):
    ident = row["id"]
    suffix = ident[1:]
    visual = "xt.png" if ident.startswith("R") else "pas.jpg"
    if (not re.fullmatch("[RV][0-9]{4}", ident)
            or path.name != row["arquivo"] or path.name != f"IMG_{suffix}.MOV"
            or row["evidencia"] != f"{suffix}-{visual}"
            or row["pts"] != f"{suffix}-pts2400.txt"
            or path.stat().st_size != int(row["bytes"])
            or sha256(path) != row["sha256"].lower()):
        raise ValueError(f"Identidade, evidência ou SHA-256 incompatível: {ident}")


def unique_sources(rows):
    for name in ("id", "sha256"):
        if not rows or len({row[name].lower() for row in rows}) != len(rows):
            raise ValueError(f"Manifesto vazio ou repetição de {name}")


def crop(frame, box):
    x, y, w, h = box
    height, width = frame.shape[:2]
    if (any(type(v) is not int for v in box) or min(x, y) < 0 or min(w, h) < 1
            or x + w > width or y + h > height):
        raise ValueError(f"ROI inválida: {box}")
    return frame[y:y+h, x:x+w]


def cadence(pts, upper):
    """Return integrity alarms separately from band-dependent usability."""
    if np.ma.is_masked(pts):
        raise ValueError("PTS ausentes")
    ticks = np.asarray(pts)
    if (ticks.ndim != 1 or ticks.size < 2 or ticks.dtype.kind not in "iu"
            or not math.isfinite(upper) or upper <= 0):
        raise ValueError("PTS inteiros e limite de análise positivo necessários")
    # Subtract before conversion. A large absolute time must not erase a tick.
    relative = [int(x)-int(ticks[0]) for x in ticks]
    if max(relative) - min(relative) > 2**53:
        raise ValueError("Duração fora da faixa exata de ticks")
    dt = np.diff(np.asarray(relative, dtype=np.int64))
    median = float(np.median(dt))
    alerts = {}
    for kind, mask in [("duplicado", dt == 0), ("inversao", dt < 0),
                       ("curto", (dt > 0) & (dt < .5 * median)), ("lacuna", dt > 1.5 * median)]:
        if mask.any():
            alerts[kind] = (1 + np.flatnonzero(mask)).tolist()
    result = dict(n=len(ticks), variable=bool(np.ptp(dt)), hist_ticks={str(k): v for k, v in Counter(dt).items()},
                  median_ticks=median, mean_ms=float(dt.mean()/2.4), sd_ms=float(dt.std()/2.4),
                  percentiles_ms=(np.percentile(dt, [0, 5, 50, 95, 100])/2.4).tolist(),
                  alerts=alerts, upper_file_hz=upper, eligible=False)
    if alerts:
        return result
    periods = len(ticks)-1
    h = relative[-1] / (2400 * periods)
    errors = [x*periods - i*relative[-1] for i, x in enumerate(relative)]
    residual = np.asarray(errors, dtype=float) / (2400 * periods)
    worst = int(np.argmax(np.abs(residual)))
    eps = float(abs(residual[worst]))
    phase = math.tau * upper * eps
    if phase > .1:
        alerts["fase"] = [worst]
    if upper >= .5/h:
        alerts["nyquist"] = []
    result.update(fps=1/h, span_s=relative[-1]/2400, grid_s=len(ticks)*h,
                  max_ms=eps*1000, rms_ms=float(np.sqrt(np.mean(residual**2))*1000),
                  worst=worst, phase_rad=phase, eligible=not alerts,
                  phase_ceiling_hz=.1/(math.tau*eps) if eps else None)
    return result
