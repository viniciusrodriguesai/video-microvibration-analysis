"""Integer edge visibility diagnostics only. No subpixel estimator or FFT."""
import numpy as np

from .ingest import cadence, crop


def window(pts, start, stop, duplicates, upper=30):
    if not 0 <= start < stop <= len(pts):
        raise ValueError("Intervalo fora dos quadros")
    q = cadence(pts[start:stop], upper)
    repeated = [i for i in duplicates if start <= i < stop]
    if repeated:
        q["alerts"]["repeticao_conteudo"] = [i-start for i in repeated]
        q["eligible"] = False
    q.update(start=start, stop=stop, first_tick=pts[start], last_tick=pts[stop-1])
    return q


def subbox(data, parent, box):
    x, y, w, h = box
    return crop(data.transpose(1, 2, 0), [x-parent[0], y-parent[1], w, h]).transpose(2, 0, 1)


def edge_quality(frame, axis, sign):
    """Screen a single step. Integer indices count samples before half-height."""
    if axis not in ("x", "y") or sign not in (-1, 1) or frame.ndim != 2 or min(frame.shape) < 6:
        raise ValueError("Orientação ou perfil não suportado")
    samples = frame if axis == "y" else frame.T
    profile = sign * samples.mean(axis=1)
    low, high = profile[:3].mean(), profile[-3:].mean()
    contrast = high - low
    opposition = (np.maximum.accumulate(profile)-profile).max()
    noise = max(samples[:3].std(), samples[-3:].std())
    mid = (low+high)/2
    index = int((profile >= mid).argmax())
    margin = min(index, len(profile)-index)
    # Large skew across the tangent means the axial average hides obliquity.
    third = samples.shape[1]//3
    left = (sign*samples[:, :third].mean(axis=1) >= mid).argmax()
    right = (sign*samples[:, -third:].mean(axis=1) >= mid).argmax()
    skew = abs(int(left)-int(right))
    flags = []
    if contrast < max(20, 5*noise):
        flags.append("contraste")
    if opposition >= .5*contrast:
        flags.append("oposta")
    if margin < 3:
        flags.append("margem")
    if skew >= 3:
        flags.append("inclinacao")
    return dict(ok=not flags, index=index, margin=margin, contrast=float(contrast),
                noise=float(noise), opposition=float(opposition), skew=skew, flags="|".join(flags))
