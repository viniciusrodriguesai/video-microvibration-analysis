"""Frozen CP08D E1/E2/G. No field input, no tuning or changes to production EVM."""
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.integrate import quad
from scipy.special import j1

from src.acquisition import Monitor, memory
from src.evm import amplify, check_capacity
from src.experiment import _save_rows
from src.pyramid import laplacian, reconstruct
from src.ruler_study import BAND, FPS, WEIGHTS, HALO, sensitivity
from src.temporal import bandpass
from src.video import write_json


def impulse(n):
    """Inverse DTFT of the two raised cosine bands in cycles/sample."""
    t = np.asarray(n, dtype=float)/240
    z = 4*t
    shape = np.divide(np.cos(np.pi*z/2), 1-z*z, where=np.abs(z) != 1,
                      out=np.full_like(t, np.pi/4))
    return .05*np.cos(2*np.pi*20*t)*np.sinc(6*t)*shape


def integrate(n):
    def integrand(f):
        ramp = min(1., (f-16)/2, (24-f)/2)
        return (1-np.cos(np.pi*ramp))*np.cos(2*np.pi*f*n/240)/240
    return quad(integrand, 16, 24, points=[18, 22], epsabs=1e-13, limit=200)[0]


def temporal(out):
    grid = np.arange(-65536, 65537)
    h = impulse(grid)
    points = [0, 1, 48, 59, 60, 61, 96, 120, 239, 240, 479, 480]
    quadrature = max(abs(impulse(i)-integrate(i)) for i in points)
    folded = []
    for n in (888, 1056, 1440, 1920):
        oracle = np.bincount(grid % n, h)
        unit = np.zeros(n)
        unit[0] = 1
        error = np.max(np.abs(oracle-bandpass(unit, FPS, BAND)))
        folded.append(dict(n=n, folded_error=error, quadrature_max=quadrature,
                           passed=max(error, quadrature) <= 1e-8))
    _save_rows(out/"impulso.csv", folded)
    tails = []
    for r in (48, 96, 120, 240, 480):
        tail = h[np.abs(grid) > r]
        n = np.arange(-r, r+1)
        taps = impulse(n)
        H = np.fft.rfft(np.bincount(n % 16384, taps, minlength=16384))
        pass_tone, stop_tone = np.exp(-2j*np.pi*np.outer([20, 40], n)/240) @ taps
        tails.append(dict(radius=r, energy_fraction=tail@tail/(h@h), tail_l1=abs(tail).sum(),
                          max_H_error=abs(H-BAND.response(16384, FPS)).max(),
                          dc_abs=abs(H[0]), gain20=abs(pass_tone), phase20_rad=np.angle(pass_tone),
                          gain40=abs(stop_tone)))
    _save_rows(out/"caudas.csv", tails)
    return all(row["passed"] for row in folded)


def spatial(a):
    """Binomial D and U matrices, zero exterior, compare only protected pixels."""
    matrices = []
    for dim in a.shape:
        chain = []
        for _ in range(2):
            distance = abs(np.arange(dim)[None, :]-2*np.arange((dim+1)//2)[:, None])
            chain.append(np.array([6., 4., 1., 0.])[np.minimum(distance, 3)]/16)
            dim = (dim+1)//2
        matrices.append(chain)
    (y, v), (x, u) = matrices
    low = y @ a @ x.T
    detail = low - 4*v.T @ (v @ low @ u.T) @ u
    return 2*y.T @ detail @ x


def mapped(a):
    fine, coarse, residual = laplacian(a, 2)
    return reconstruct([0*fine, .5*coarse, 0*residual])


def spatial_checks(out):
    rows = []
    rng = np.random.default_rng(31)
    for h, w in ((37, 49), (38, 50)):
        shape = (h+24, w+24)
        spike = np.zeros(shape)
        spike[shape[0]//2, shape[1]//2] = 1.
        ramp = np.mean(np.indices(shape)/np.array(shape)[:, None, None], axis=0)
        for name, src in (("impulse", spike), ("ramp", ramp), ("noise", rng.random(shape))):
            for iy, ix in np.ndindex(4, 4):
                y, x = 8+iy, 8+ix
                a = src[y:y+h, x:x+w].astype(np.float32)
                keep = np.s_[12:-12, 12:-12]
                got = mapped(a)[keep]
                error = np.max(abs(spatial(a)[keep]-got))
                rec = abs(reconstruct(laplacian(a, 2))-a).max()

                def change(left):
                    b = src[y-8:y+h+8, x-left:x+w+8].astype(np.float32)
                    return np.max(abs(got-mapped(b)[20:-20, 12+left:-20]))

                aligned = change(8)
                rows.append(dict(height=h, width=w, case=name, iy=iy, ix=ix,
                                 oracle_error=error, reconstruction=rec, matched=aligned,
                                 shift_one=change(7), passed=max(error, rec, aligned) <= 1e-5))
    _save_rows(out/"espaco.csv", rows)
    return all(row["passed"] for row in rows)


def translation(peak, alpha):
    """Isolate the first temporal harmonic, before multiscale weighting."""
    x = np.arange(32)*2*np.pi/32
    sine = np.sin(2*np.pi*np.arange(240)/240)[:, None]
    z = peak*2*np.pi/32
    original = .5+.3*np.cos(x-z*sine)
    coefficient = 2*np.mean(original*sine, axis=0)
    amplified = original+alpha*coefficient*sine
    ideal = .5+.3*np.cos(x-(1+alpha)*z*sine)
    exact = .6*np.sin(x)*j1(z)
    err = max(abs(coefficient-exact))
    return dict(peak_px=peak, alpha=alpha, within_guide=(1+alpha)*peak < 4,
                harmonic_error=err, harmonic_ideal_error=max(abs(
                    (1+alpha)*coefficient-.6*np.sin(x)*j1((1+alpha)*z))),
                image_rmse=np.sqrt(np.mean((amplified-ideal)**2)), passed=err <= 1e-10)


CASES = [
    # case, frequency, phase, decay, amplitude, noise seed
    ("nominal", 20., 0., 0., .2, None), ("low", 18.25, np.pi/4, 0., .2, None),
    ("high", 21.75, np.pi/4, 0., .2, None), ("decay", 20., np.pi/4, .55, .2, None),
    ("noisy", 20., 0., 0., .2, 97), ("static", 20., 0., 0., 0., None),
    ("static_noise", 20., 0., 0., 0., 101),
]
SCHEMES = {
    "legacy": ((120, 48, 324), (240, 96, 240)),
    "constant": ((120, 48, 324), (240, 96, 240)),
    "prospective": ((240, 240, 360), (480, 480, 360)),
}


def correction(data, scheme, layout, monitor):
    left, right, pad = layout
    raw = data[480-left:720+right]
    if scheme == "constant":
        raw = np.pad(raw, ((pad, pad), (0, 0), (0, 0)), mode="edge")
        left, pad = left+pad, 0
    result = amplify(raw, FPS, BAND, 1, weights=WEIGHTS, pad=pad, progress=monitor.record)
    core = np.s_[left:left+240, HALO:-HALO, HALO:-HALO]
    return (result[core]-raw[core]).astype(float)


def contrasts(out, monitor):
    rows = []
    time = np.arange(1200)/FPS
    for name, f, phase, decay, peak, seed in CASES:
        d = peak*np.exp(-decay*time)*np.sin(2*np.pi*f*time+phase)
        a = .5+.3*np.cos(2*np.pi*(np.arange(41)-d[:, None])/32)
        video = np.repeat(a[:, None, :].astype(np.float32), 29, axis=1)
        if seed is not None:
            video += (.4/255)*np.random.default_rng(seed).standard_normal(video.shape, dtype=np.float32)
        for key, layouts in SCHEMES.items():
            small, large = (correction(video, key, layout, monitor) for layout in layouts)
            dif = small-large
            row = sensitivity(small, large)
            rows.append(dict(case=name, scheme=key, **row, first30=np.sqrt(np.mean(dif[:30]**2)),
                             last30=np.sqrt(np.mean(dif[-30:]**2))))
            monitor.record(name+"_"+key, True)
    _save_rows(out/"fronteiras.csv", rows)
    primary = [r for r in rows if r["scheme"] == "prospective"]
    return all(r["passed"] and (r["case"] == "static" or r["relative"] is not None)
               for r in primary)


def run(out):
    if FPS != 240 or WEIGHTS != (0., .5) or HALO != 12 or vars(BAND) != dict(low=18, high=22, transition=2):
        raise ValueError("Protocol drift")
    out.mkdir(parents=True)
    cv2.setNumThreads(1)
    with (out/"memory.csv").open("x", newline="") as file:
        monitor = Monitor(file)
        free, rss, *_ = memory()
        check_capacity((1200, 29, 41), 2, 360, initial=monitor.initial, available=free, rss=rss, reserve=64)
        temporal_ok = temporal(out)
        monitor.record("E1", True)
        spatial_ok = spatial_checks(out)
        monitor.record("C4", True)
        waves = [translation(p, a) for p in (0., .05, .2, .35, 1.) for a in (0, 5, 10)]
        _save_rows(out/"translacao.csv", waves)
        if not temporal_ok or not spatial_ok or not all(r["passed"] for r in waves):
            raise ValueError("Independent reference failed")
        primary = contrasts(out, monitor)
        monitor.record("end", True)
    write_json(out/"result.json", dict(analytic_checks=True, primary_passed=bool(primary),
                                       real_evm=False, scope="synthetic_only"))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
