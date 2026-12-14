"""C3. One-sided amplitude and power density for complete uniform records."""
from dataclasses import dataclass

import numpy as np
from scipy.fft import rfft, rfftfreq
from scipy.signal import detrend, find_peaks
from scipy.signal.windows import hann


@dataclass(frozen=True)
class Spectrum:
    freq: np.ndarray
    amplitude: np.ndarray
    psd: np.ndarray
    fs: float
    df: float
    coherent_gain: float
    rms: float
    ptp: float
    n: int


@dataclass(frozen=True)
class Peak:
    k: int
    frequency: float
    interpolated: float
    rms_band: float
    band_to_rest_db: float | None


def spectrum(samples, fs: float, *, linear: bool = False) -> Spectrum:
    """Remove mean or fitted line. Caller must verify cadence and continuity."""
    if np.ma.is_masked(samples):
        raise ValueError("Amostras ausentes")
    raw = np.asarray(samples)
    if (raw.ndim != 1 or raw.size < 8 or raw.dtype.kind not in "iuf"
            or not np.isfinite(raw).all() or not np.isfinite(fs) or fs <= 0):
        raise ValueError("Série real completa e taxa positiva finita necessárias")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            result = _estimate(raw.astype(float), fs, linear)
    except (FloatingPointError, OverflowError) as exc:
        raise ValueError("Espectro fora da faixa numérica") from exc
    if not (np.isfinite(result.freq).all() and np.isfinite(result.amplitude).all()
            and np.isfinite(result.psd).all() and np.isfinite([result.rms, result.ptp]).all()):
        raise ValueError("Espectro não finito")
    return result


def _estimate(x, fs, linear):
    n = x.size
    x -= x.mean()
    if linear:
        x = detrend(x)
    w = hann(n, sym=False)
    mag = np.abs(rfft(x*w))
    c = np.full(mag.size, 2.)
    c[0] = 1
    if n % 2 == 0:
        c[-1] = 1
    return Spectrum(rfftfreq(n, 1/fs), c*mag/w.sum(), c*mag**2/(fs*(w @ w)),
                    fs, fs/n, float(w.mean()), float(np.sqrt(x @ x/n)), float(np.ptp(x)), n)


def matches_file_band(s, n, fs, k, upper=30):
    """Verify the actual one-sided grid and all five bins under C1/C3."""
    return (s is not None and s.n == n and s.fs == fs and np.isfinite(fs) and fs > 0
            and s.df == fs/n
            and isinstance(k, (int, np.integer)) and 5 <= k < len(s.freq)-2
            and np.array_equal(s.freq, rfftfreq(n, 1/fs)) and s.freq[k+2] <= upper
            and s.psd.shape == s.freq.shape and np.isfinite(s.psd[k-2:k+3]).all()
            and (s.psd[k-2:k+3] >= 0).all())


def band_rms(s: Spectrum, k: int) -> float:
    """Integrate the window-weighted power in the same five bins for all channels."""
    if not 2 <= k < len(s.freq)-2:
        raise ValueError("Vizinhança espectral incompleta")
    return float(np.sqrt(s.psd[k-2:k+3].sum()*s.df))


def dominant(s: Spectrum, upper: float) -> Peak | None:
    """Strongest eligible local peak. This alone is not a detection."""
    if not 0 < upper < s.fs/2:
        raise ValueError("Faixa fora de (0, Nyquist)")
    a = s.amplitude
    indices = find_peaks(a, height=64*np.finfo(float).eps*max(1., a.max()))[0]
    stop = int(np.searchsorted(s.freq, upper, side="right"))
    indices = indices[(indices >= 5) & (indices+2 < stop)]
    if not indices.size:
        return None
    k = int(indices[np.argmax(a[indices])])
    left, center, right = a[k-1:k+2]
    offset = 2*(right-left)/(left+2*center+right)
    power = s.psd[k-2:k+3].sum()
    residual = s.psd[1:k-2].sum()+s.psd[k+3:stop].sum()
    ratio = float(10*np.log10(power/residual)) if residual > 0 and power > 0 else None
    return Peak(k, float(s.freq[k]), float((k+offset)*s.df), band_rms(s, k), ratio)


def separated(target, reference, control, floor) -> bool:
    """Necessary G3 contrast criterion. Missing evidence cannot pass."""
    values = (target, reference, control, floor)
    if any(v is None or not np.isfinite(v) or v < 0 for v in values):
        return False
    return bool(target > 3*max(reference, control, floor))
