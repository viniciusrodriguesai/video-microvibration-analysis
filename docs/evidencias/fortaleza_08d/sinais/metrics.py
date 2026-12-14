"""CP08D D1/D2. Diagnostic calculations, always in file time."""
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import find_peaks, periodogram, welch

from src.spectral import dominant, spectrum

BLOCK = 120


def check(condition, message):
    if not condition:
        raise ValueError(message)


def acf(x):
    centered = x - x.mean()
    cov = np.correlate(centered, centered, mode="full")[len(x)-1:]
    return cov/cov[0] if cov[0] > 0 else None


def projections(x, cpf):
    """Local Hann coefficients at the exact cycles/frame of interest."""
    chunks = x.reshape(-1, BLOCK)
    w = np.hanning(BLOCK+1)[:-1]
    kernel = 2*w*np.exp(-2j*np.pi*cpf*np.arange(BLOCK))/w.sum()
    return (chunks-chunks.mean(axis=1, keepdims=True)) @ kernel


def cross(z, u):
    xy = z.conj() @ u
    scale = (z.conj() @ z).real*(u.conj() @ u).real
    if scale == 0:
        return None, None
    return abs(xy)**2/scale, np.angle(xy) if abs(xy) else None


def psd_check(x, spec):
    w = np.hanning(len(x)+1)[:-1]
    _, scipy_psd = periodogram(x, spec.fs, window=w, detrend="constant", scaling="density")
    parseval = np.sum(((x-x.mean())*w)**2)/(w @ w)
    err = dict(periodogram_err=np.max(np.abs(scipy_psd-spec.psd)),
               parseval_err=abs(parseval-spec.psd.sum()*spec.df))
    check(max(err.values()) <= 1e-10, "PSD or Parseval")
    return err


def short_time(x, fs):
    blocks = [spectrum(chunk, fs) for chunk in x.reshape(-1, BLOCK)]
    f, avg = welch(x, fs, window=np.hanning(BLOCK+1)[:-1], nperseg=BLOCK,
                   noverlap=0, detrend="constant", scaling="density")
    err = np.max(np.abs(avg-np.mean([s.psd for s in blocks], axis=0)))
    check(err <= 1e-10, "Welch vs segmented PSD")
    return f, avg, blocks, err


def fit(x, fs, damped):
    """Local variable projection. Frequency and, optionally, beta are nonlinear."""
    t = np.arange(len(x))/fs
    line = np.column_stack([np.ones_like(t), t])

    def solve(matrix):
        coef = np.linalg.lstsq(matrix, x, rcond=None)[0]
        return matrix @ coef-x, coef

    def model(p):
        arg = 2*np.pi*p[0]*t
        env = np.exp(-p[1]*t) if damped else 1
        return solve(np.column_stack([line, env*np.cos(arg), env*np.sin(arg)]))

    n = 2 if damped else 1
    lower, upper = np.array([18., 0.])[:n], np.array([22., 5.])[:n]
    res = least_squares(lambda p: model(p)[0], [20., 1.][:n], bounds=(lower, upper))
    err, coeff = model(res.x)
    return dict(damped=damped, solver_ok=bool(res.success), evals=res.nfev,
                fit_file_hz=res.x[0], beta_per_file_s=res.x[1] if damped else 0.,
                bound_1e_5=bool(np.any(np.minimum(res.x-lower, upper-res.x) <= 1e-5)),
                amplitude_start_px=np.hypot(*coeff[-2:]),
                residual_px=np.sqrt(np.mean(err**2)),
                line_residual_px=np.sqrt(np.mean(solve(line)[0]**2)))


def synthetic():
    fs = 240.
    t = np.arange(480)/fs
    x = np.cos(2*np.pi*20*t)
    y = np.cos(2*np.pi*20*t+np.pi/3)
    z, u = [projections(s, 20/fs) for s in (x, y)]
    coh, phase = cross(z, u)
    opposite, _ = cross(z, u*np.array([1, -1, 1, -1]))
    c = acf(x)
    err = psd_check(x, spectrum(x, fs))
    err.update(welch_err=short_time(x, fs)[-1], phase_err_rad=abs(phase-np.pi/3),
               coherence_err=abs(coh-1), alternating_coherence=opposite,
               alias_err=np.max(np.abs(x-np.cos(2*np.pi*220*t))),
               acf_err=abs(c[12]-(480-12)/480))
    check(max(err.values()) <= 1e-10, "D1 identity")
    check(12 in find_peaks(c)[0], "ACF maximum")
    check(dominant(spectrum(np.ones_like(t), fs), 30) is None, "DC")
    mix = dominant(spectrum(x+.2*np.cos(2*np.pi*10*t), fs), 30)
    check(mix.frequency == 20, "Harmonic example")
    off = np.cos(2*np.pi*20.2*t)
    bias = abs(dominant(spectrum(off, fs), 30).interpolated-20.2)/.5
    check(bias <= .05, "Off-bin example")
    result = fit(off*np.exp(-1.2*t), fs, True)
    check(result["solver_ok"] and max(abs(result["fit_file_hz"]-20.2),
          abs(result["beta_per_file_s"]-1.2), result["residual_px"]) <= 1e-5, "Damped fit")
    return dict(**err, acf_max_lag=12, dc_peak=None, mixture_peak=mix.frequency,
                pure_interpolation_error_bins=bias, common_tone_coherence=coh,
                common_tone_phase_rad=phase, damped=result)
