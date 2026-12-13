"""Offline, zero-phase filtering independently along each pixel's time axis."""

from dataclasses import dataclass
from operator import index

import numpy as np
from scipy.fft import irfft, rfft, rfftfreq


@dataclass(frozen=True)
class Band:
    low: float
    high: float
    transition: float

    def response(self, n, fps):
        start, stop = self.low-self.transition, self.high+self.transition
        if (not np.isfinite([fps, start, stop]).all()
                or not 0 < start < self.low < self.high < stop < fps/2):
            raise ValueError("Banda e transições devem estar entre DC e Nyquist")
        if n < 2 or fps/n > self.transition:
            raise ValueError("Sequência curta para resolver as transições")
        f = rfftfreq(n, 1/fps)
        rise, fall = (start < f) & (f < self.low), (self.high < f) & (f < stop)
        plateau = (self.low <= f) & (f <= self.high)
        if not (rise.any() and fall.any() and plateau.any()):
            raise ValueError("Malha temporal sem bins internos no platô ou nas transições")
        weight = plateau.astype(np.float64)
        weight[rise] = .5*(1-np.cos(np.pi*(f[rise]-start)/self.transition))
        weight[fall] = .5*(1-np.cos(np.pi*(stop-f[fall])/self.transition))
        return weight


def plan(n, fps, band, pad, batch):
    pad, batch = index(pad), index(batch)
    if not 0 <= pad < n or batch < 1:
        raise ValueError("Margem temporal ou lote inválido")
    response = band.response(n, fps)
    if pad:
        return band.response(n+2*pad, fps)
    return response


def bandpass(values, fps, band, *, pad=0, batch=512, progress=None):
    """Use the entire time axis in each batch. Pad by even reflection if requested."""
    if (np.ma.is_masked(values) or not values.ndim or not values.size
            or values.dtype not in (np.float32, np.float64)):
        raise ValueError("Filtro requer amostras reais, sem lacunas, de ponto flutuante")
    n = len(values)
    response = plan(n, fps, band, pad, batch).astype(values.dtype)
    source = np.asarray(values).reshape(n, -1)
    result = np.empty(source.shape, values.dtype)
    for first in range(0, source.shape[1], batch):
        block = source[:, first:first+batch].T
        if not np.isfinite(block).all():
            raise ValueError("Amostra temporal não finita")
        block = np.pad(block, ((0, 0), (pad, pad)), mode="reflect") if pad else np.ascontiguousarray(block)
        spectrum = rfft(block, axis=-1, workers=1)
        spectrum *= response
        filtered = irfft(spectrum, n=n+2*pad, axis=-1, workers=1)
        result[:, first:first+batch] = filtered[:, pad:pad+n].T
        if progress:
            progress("fft")
    return result.reshape(values.shape)
