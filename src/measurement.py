"""C2. One signed normal coordinate per frame, in original image pixels."""
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import map_coordinates


@dataclass(frozen=True)
class Edge:
    position: float | None
    reason: str = ""
    contrast: float | None = None
    noise: float | None = None
    margin: int | None = None
    width_10_90: int | None = None
    skew: int | None = None

    @property
    def valid(self) -> bool:
        return self.position is not None


def _coordinates(values):
    """Check before conversion, which would discard masks or imaginary parts."""
    if np.ma.is_masked(values) or np.asarray(values).dtype.kind not in "iuf":
        raise ValueError("Coordenadas reais completas necessárias")
    return np.asarray(values, dtype=float)


def _unit(normal):
    n = _coordinates(normal)
    if n.shape != (2,) or not np.isclose(n @ n, 1, rtol=0, atol=1e-8):
        raise ValueError("Normal unitária (x,y) necessária")
    return n


def _profiles(frame, n):
    """Rows advance along n, columns along a tangent. No extrapolation."""
    nx, ny = n
    h, w = frame.shape
    if nx == 0:
        return (frame if ny > 0 else frame[::-1]), (h-1)/2
    if ny == 0:
        return (frame.T if nx > 0 else frame.T[::-1]), (w-1)/2
    # Largest centered square with integer offsets inside the input rectangle.
    radius = int((min(w, h)-1)/(2*(abs(nx)+abs(ny))))
    u, v = np.mgrid[-radius:radius+1, -radius:radius+1]
    x = (w-1)/2 + nx*u - ny*v
    y = (h-1)/2 + ny*u + nx*v
    return map_coordinates(frame, (y, x), order=1, mode="nearest"), radius


def locate(frame, normal, polarity, origin=(0, 0)) -> Edge:
    """Gradient centroid of one edge. Invalid frames retain a reason and no position."""
    n = _unit(normal)
    origin = _coordinates(origin)
    if polarity not in (-1, 1) or origin.shape != (2,) or not np.isfinite(origin).all():
        raise ValueError("Origem ou polaridade inválida")
    if np.ma.is_masked(frame):
        return Edge(None, "mascara")
    raw = np.asarray(frame)
    if raw.ndim != 2 or min(raw.shape) < 6 or raw.dtype.kind not in "iuf":
        raise ValueError("Esperada ROI 2D numérica com pelo menos 6×6")
    if not np.isfinite(raw).all() or raw.min() < 0 or raw.max() > 255:
        return Edge(None, "intensidade")
    samples, center = _profiles(raw.astype(float, copy=False), n)
    if len(samples) < 6:
        return Edge(None, "suporte")
    p = polarity * samples.mean(axis=1)
    low = p[:3].mean()
    contrast = float(p[-3:].mean()-low)
    noise = float(max(samples[:3].std(), samples[-3:].std()))
    if contrast < max(20, 5*noise):
        return Edge(None, "contraste", contrast, noise)

    q = (p-low)/contrast
    left, mid, right = [int(np.argmax(q >= level)) for level in (.1, .5, .9)]
    margin = min(mid, len(q)-mid)
    third = samples.shape[1]//3
    strips = (samples[:, :third], samples[:, third:-third], samples[:, -third:])
    crossings = [polarity*a.mean(axis=1) >= low+contrast/2 for a in strips]
    skew = int(np.ptp([c.argmax() for c in crossings]))
    quality = (contrast, noise, margin, right-left, skew)
    if margin < 3:
        return Edge(None, "margem", *quality)
    if skew >= 3 or any(c.all() or not c.any() for c in crossings):
        return Edge(None, "orientacao", *quality)
    # Compare a reversal with the preceding rise, not with the net step.
    for oriented in (p, -p[::-1]):
        highest = np.maximum.accumulate(oriented)
        rise = highest-oriented[:3].mean()
        if np.any((rise >= .5*contrast) & (highest-oriented >= .5*rise)):
            return Edge(None, "oposta", *quality)
    spans = np.lib.stride_tricks.sliding_window_view(q, 4)
    if np.any((spans.min(1) >= .25) & (spans.max(1) <= .75) & (np.ptp(spans, axis=1) <= .05)):
        return Edge(None, "concorrente", *quality)

    # Fix endpoints, so the signed gradient sums to one by telescoping.
    q = np.clip(q, 0, 1)
    q[0], q[-1] = 0, 1
    centroid = np.diff(q) @ (np.arange(len(q)-1)+.5)
    h, w = raw.shape
    position = (origin + [(w-1)/2, (h-1)/2]) @ n + centroid-center
    return Edge(float(position), "", *quality)


def compensate(target, reference, normal, ref_normal, *, translation_verified=False):
    """Subtract aligned displacements only under a verified translation model."""
    if translation_verified is not True or not np.allclose(
        _unit(normal), _unit(ref_normal), rtol=0, atol=1e-8
    ):
        raise ValueError("Translação comum ou normais incompatíveis")
    a, b = _coordinates(target), _coordinates(reference)
    if a.ndim != 1 or not a.size or a.shape != b.shape or not np.isfinite([a, b]).all():
        raise ValueError("Trajetórias incompatíveis")
    return a-b
