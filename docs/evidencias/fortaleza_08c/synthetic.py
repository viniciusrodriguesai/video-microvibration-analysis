"""CP08C synthetic evidence only. Run as a module from the repository root."""
import sys
from pathlib import Path

import cv2
import numpy as np

from src import evm
from src.acquisition import Monitor, memory
from src.cp08b_numeric import precision_metrics
from src.evm_evidence import TOL, _rms
from src.evm_validation import Case, render
from src.experiment import _save_rows
from src.pyramid import laplacian, reconstruct, shapes
from src.ruler_study import BAND, FPS, HALO, WEIGHTS, sensitivity
from src.temporal import bandpass

# ID, length, left and right real guard, reflection. L coordinates [0,576).
GRIDS = (("A888", 888, 120, 48, 240), ("A1056", 1056, 120, 48, 240),
         ("B1056", 1056, 120, 48, 324), ("C1056", 1056, 240, 96, 240),
         ("D1056", 1056, 240, 96, 240), ("A1224", 1224, 120, 48, 240),
         ("B1224", 1224, 120, 48, 324), ("C1224", 1224, 240, 96, 240),
         ("D1224", 1224, 240, 96, 240))
PAIRS = (("B1056", "C1056"), ("A888", "C1056"), ("A1056", "A888"),
         *((s+"1224", s+"1056") for s in "ABC"),
         *((a+n, b+n) for n in ("1056", "1224")
           for a, b in ("BA", "AC", "DC")))
TRIM = np.s_[:, HALO:-HALO, HALO:-HALO]


def layout(grid):
    name, n, left, right, pad = grid
    real = np.arange(240-left, 480+right)
    occupied = np.pad(real, pad, mode="reflect")
    if name.startswith("D"):
        occupied[pad:pad+576] = np.pad(np.arange(120, 528), (120, 48), mode="reflect")
    z = (n-len(occupied))//2
    idx = np.pad(occupied, z, constant_values=-1)
    first = z+pad+left
    core = slice(first, first+240)
    # Verify against a separately constructed coordinate map, including seams.
    source = np.arange(n)-first+240
    lo, hi = real[0], real[-1]
    expected = np.where(source < lo, 2*lo-source, np.where(source > hi, 2*hi-source, source))
    if name.startswith("D"):
        expected[(source >= 0) & (source < 120)] = 240-source[(source >= 0) & (source < 120)]
        expected[(source >= 528) & (source < 576)] = 1054-source[(source >= 528) & (source < 576)]
    expected[(source < lo-pad) | (source > hi+pad)] = -1
    np.testing.assert_array_equal(idx, expected)
    np.testing.assert_array_equal(idx[core], np.arange(240, 480))
    return idx, core, z


def project(spatial, idx, core):
    """Real Fourier projection. Independent mask, no FFT. Zero slots do not contribute."""
    n = len(idx)
    k = np.arange(1, n//2)
    f = k*240/n
    keep = (16 < f) & (f < 24)
    ramp = np.minimum(1., np.minimum(f[keep]-16, 24-f[keep])/2)
    coeff = (1-np.cos(np.pi*ramp))/n
    theta = np.outer(np.arange(n)-core.start, k[keep]*2*np.pi/n)
    valid = idx >= 0
    kernel = sum((basis[core]*coeff) @ basis[valid].T
                 for basis in (np.cos(theta), np.sin(theta)))
    return np.einsum("ij,jkl->ikl", kernel, spatial[idx[valid]], optimize=True)


def tone_test(n):
    t = np.arange(n)
    waves = np.array([np.cos(2*np.pi*f*t/240) for f in (20, 40, 0)]).T
    y = bandpass(waves.astype(np.float32), FPS, BAND)
    amp = 2*np.mean(y[:, :2]*np.exp(-2j*np.pi*t[:, None]*np.array([20, 40])/240), axis=0)
    err = float(np.abs(y[:, 2]).max())
    return dict(n=n, pass_gain=abs(amp[0]), phase_rad=abs(np.angle(amp[0])),
                stop_gain=abs(amp[1]), dc_max=err,
                passed=.95 <= abs(amp[0]) <= 1.05 and abs(np.angle(amp[0])) <= .05
                and abs(amp[1]) <= .05 and err <= TOL)


def coefficients(video):
    details, spatial = [], []
    error = 0.
    for frame in video:
        levels = laplacian(frame, 2)
        error = max(error, np.max(np.abs(reconstruct(levels)-frame)))
        details.append(levels[1])
        a, b, c = laplacian(frame.astype(float), 2)
        spatial.append(reconstruct((a*0, b*.5, c*0)))
    return np.stack(details), np.stack(spatial)[TRIM], error


def trial(grid, video, details, spatial, case, monitor):
    name, n, left, right, pad = grid
    idx, core, z = layout(grid)
    occupied = np.zeros((n, *details.shape[1:]), dtype=np.float32)
    occupied[idx >= 0] = details[idx[idx >= 0]]
    filtered = bandpass(occupied, FPS, BAND, progress=monitor.record)[core].copy()
    stripes = bandpass(occupied, FPS, BAND, batch=17)[core]
    batch_max = np.max(np.abs(filtered-stripes))
    original = video[240:480]
    dims = shapes(original.shape[1:], 2)

    def synth(base):
        return evm._synthesize(base, dims, {1: .5}, {1: filtered.copy()}, 1, 0, None)

    direct = synth(np.zeros_like(original))[TRIM]
    sub = (synth(original)-original)[TRIM]
    ref = project(spatial, idx, core)
    native_max = None
    if z == 0 and not name.startswith("D"):
        frames = video[240-left:480+right]
        native = evm.amplify(frames, FPS, BAND, 1, weights=WEIGHTS, pad=pad,
                             progress=monitor.record)
        native_max = np.max(np.abs((native-frames)[left:-right][TRIM]-sub))
    metrics = precision_metrics(direct, sub, ref)
    ok = (metrics.pop("passed") and batch_max <= TOL
          and (native_max is None or native_max <= TOL))
    # Zero continuation of a nonzero static spatial coefficient creates two steps.
    static_max = np.max(np.abs(sub)) if case == "still" else None
    if case == "still" and z == 0:
        ok = ok and static_max <= TOL
    monitor.record(name, True)
    summary = dict(case=case, grid=name, n=n, zeros_each=z, first=core.start,
                   production_max=native_max, batch_max=batch_max, static_max=static_max,
                   **metrics, passed=ok)
    return summary, {"sub": sub, "direct": direct, "projection": ref}


def contrasts(out, case, outputs):
    rows = []
    for path in ("sub", "direct", "projection"):
        def diff(a, b):
            return outputs[a][path].astype(float)-outputs[b][path].astype(float)

        closure = (diff("B1056", "A1056")+diff("A1056", "A888")+diff("A888", "C1056")
                   - diff("B1056", "C1056"))
        max_residual = np.abs(closure).max()
        np.testing.assert_allclose(closure, 0, rtol=0, atol=1e-14)
        signed = {}
        for a, b in PAIRS:
            signed[a+"_"+b] = delta = diff(a, b)
            stats = sensitivity(outputs[a][path].astype(float), outputs[b][path].astype(float))
            rows.append(dict(case=case, path=path, first=a, reference=b, **stats,
                             first30_rms=_rms(delta[:30]), last30_rms=_rms(delta[-30:]),
                             delta_rms=_rms(delta), closure_max=max_residual))
        with (out/f"{case}_{path}.npz").open("xb") as stream:
            np.savez_compressed(stream, **signed)
    return rows


def run(out):
    if not (FPS == 240 and WEIGHTS == (0., .5) and HALO == 12
            and BAND == evm.Band(18, 22, 2) and TOL == 1e-5):
        raise ValueError("Protocol drift")
    cv2.setNumThreads(1)
    out.mkdir(parents=True)
    checks, pairs, identity = [], [], []
    with (out/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        free, rss, *_ = memory()
        evm.check_capacity((576, 29, 41), 2, 324, initial=monitor.initial,
                           available=free, rss=rss, reserve=92)
        tones = [tone_test(n) for n in (888, 1056, 1224)]
        for case in ("nominal", "still"):
            rows, _ = render(Case(case, peak=.2 if case == "nominal" else 0.))
            video = np.repeat(rows[:576, :1, :41], 29, axis=1)
            zero = evm.amplify(video, FPS, BAND, 0, weights=WEIGHTS, pad=240)
            error = np.abs(zero-video).max()
            details, spatial, rec = coefficients(video)
            identity.append(dict(case=case, alpha0_max=error, reconstruction_max=rec,
                                 passed=max(error, rec) <= TOL))
            outputs = {}
            for grid in GRIDS:
                row, outputs[grid[0]] = trial(grid, video, details, spatial, case, monitor)
                checks.append(row)
            pairs.extend(contrasts(out, case, outputs))
        for filename, data in (("tones", tones), ("identity", identity), ("grids", checks),
                               ("contrasts", pairs)):
            _save_rows(out/(filename+".csv"), data)
        monitor.record("end", True)
    if not all(row["passed"] for row in tones+identity+checks):
        raise ValueError("Numerical prerequisite failed. Inspect tables.")
    print(len(checks), "grid checks,", len(pairs), "synthetic contrasts. No field input.")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
