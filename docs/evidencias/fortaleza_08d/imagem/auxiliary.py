"""CP08D. Simulated shifts must pass before using auxiliary image measurements."""
from pathlib import Path
import sys

import cv2
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar
from scipy.special import ndtr

from src.acquisition import Monitor
from src.experiment import _save_rows
from src.ingest import sha256
from src.measurement import _profiles, locate
from src.spectral import dominant, spectrum
from src.video import write_json


def profile(frame, n):
    return _profiles(frame.astype(float), n)[0].mean(axis=1)


def register(profiles, sign, limit):
    """Subpixel ZNCC with a cubic interpolant of the median profile."""
    template = np.median(profiles, axis=0)
    x = np.arange(len(template))
    spline = CubicSpline(x, template)
    out = np.full((len(profiles), 2), np.nan)
    if sign * (template[-3:].mean() - template[:3].mean()) < 20:
        return out
    for i, a in enumerate(profiles):
        if sign * (a[-3:].mean() - a[:3].mean()) < 20:
            continue
        a = a - a.mean()
        a /= np.linalg.norm(a)

        def objective(dx):
            y = spline(np.clip(x - dx, 0, len(x) - 1))
            y -= y.mean()
            return -(a @ y) / max(np.linalg.norm(y), 1e-12)

        sol = minimize_scalar(objective, bounds=(-limit, limit), method="bounded")
        out[i, 1] = -sol.fun
        if sol.success and -sol.fun >= .90 and abs(sol.x) <= limit - .1:
            out[i, 0] = sol.x
    return out


class Features:
    """Fixed first-frame anchors. Return per-corner displacement, never fill losses."""
    def __init__(self, frame):
        self.ref = frame.copy()
        mask = np.zeros_like(frame)
        mask[14:-14, 14:-14] = 255
        points = cv2.goodFeaturesToTrack(frame, 20, .03, 10, mask=mask, blockSize=5)
        self.points = (np.empty((0, 2), np.float32) if points is None
                       else points.reshape(-1, 2))

    def step(self, frame):
        if not len(self.points):
            return np.empty((0, 2))
        options = dict(winSize=(21, 21), maxLevel=2,
                       criteria=(cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 30, .001))
        q, valid, _ = cv2.calcOpticalFlowPyrLK(self.ref, frame, self.points, None, **options)
        back, status, _ = cv2.calcOpticalFlowPyrLK(frame, self.ref, q, None, **options)
        ok = valid[:, 0] & status[:, 0]
        ok = ok.astype(bool) & (np.linalg.norm(back - self.points, axis=1) <= .5)
        ok &= ((q >= 10) & (q < np.array(frame.shape[::-1]) - 10)).all(axis=1)
        return np.where(ok[:, None], q - self.points, np.nan)


def aggregate(x):
    usable = np.isfinite(x).all(axis=1)
    return np.median(x[usable], axis=0) if usable.sum() >= 2 else np.full(2, np.nan)


def median(z):
    return np.median(z.real) + 1j * np.median(z.imag)


def similarity(centers, vectors, target):
    """Complex similarity of region medians, a descriptive test of common motion."""
    mask = np.isfinite(vectors).all(axis=1)
    if mask.sum() < 3:
        return np.full(7, np.nan)
    p = np.asarray(centers)[mask] @ [1., 1j]
    v = vectors[mask] @ [1., 1j]
    i, j = np.triu_indices(len(p), 1)
    good = np.abs(p[i] - p[j]) >= 100
    if good.sum() < 3:
        return np.full(7, np.nan)
    i, j = i[good], j[good]
    m = median((v[j] - v[i]) / (p[j] - p[i]))
    t = median(v - m * p)
    prediction = m * (target[0] + 1j * target[1]) + t
    return np.array([prediction.real, prediction.imag, np.angle(1 + m), abs(1 + m) - 1,
                     np.max(abs(v - median(v))), np.max(abs(v - (m * p + t))),
                     np.max(abs(v[:, None] - v[None, :]))])


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)))


def grade(values, truth):
    n = len(truth)
    if n != len(values) or n % 12:
        raise ValueError("Unexpected nominal test grid")
    loss = int((~np.isfinite(values)).sum())
    row = dict(lost=loss, rmse_px=None, rms_error_px=None, amplitude_error_px=None,
               peak_k=None, passed=False)
    if loss:
        return row
    s = spectrum(values, 240.)
    v = spectrum(truth, 240.)
    peak = dominant(s, 30)
    err = rms(values - np.mean(values) - truth + np.mean(truth))
    amplitude_err = abs(s.amplitude[n // 12] - v.amplitude[n // 12])
    ok = err <= .10 and abs(s.rms - v.rms) <= .05 and amplitude_err <= .05
    if v.rms:
        ok = ok and peak is not None and peak.k == n // 12
    else:
        ok = s.rms <= .05
    row.update(rmse_px=err, rms_error_px=abs(s.rms - v.rms),
               amplitude_error_px=amplitude_err, peak_k=peak.k if peak else None, passed=bool(ok))
    return row


def u8(x):
    return np.rint(x).clip(0, 255).astype(np.uint8)


def synthetic_edges(monitor):
    phase = np.sin(2 * np.pi * np.arange(240) / 12)
    for name, h, w, n, sign in (("vertical", 30, 64, (0., 1.), -1),
                                ("horizontal", 12, 18, (1., 0.), 1),
                                ("oblique", 23, 23, (1., -.4), 1)):
        n = np.array(n) / np.linalg.norm(n)
        y, x = np.indices((h, w))
        z = (x - (w - 1) / 2) * n[0] + (y - (h - 1) / 2) * n[1]
        cases = [("motion", .2), ("motion", .7), ("static", 0.), ("shadow", 0.)]
        if name == "vertical":
            cases.append(("motion", 6.))
        for mode, amp in cases:
            rng = np.random.default_rng(8)
            profiles, c2 = [], []
            for a in phase:
                image = 128. + sign * 140. * (ndtr((z - amp * a) / 1.3) - .5)
                if mode == "static":
                    image += 5. * a + rng.normal(0., 2., (h, w))
                if mode == "shadow":
                    image -= 30. * (1 + a) * np.exp(-z * z / 8.)
                frame = u8(image)
                profiles.append(profile(frame, n))
                c2.append(locate(frame, n, sign).position)
            result = register(profiles, sign, 8 if name == "vertical" else 4)
            for method, values in (("C2", np.array(c2, float)), ("ZNCC", result[:, 0])):
                yield dict(method=method, axis=name, mode=mode, amplitude_px=amp,
                           **grade(values, amp * phase))
            monitor.record(name)


def synthetic_lk(monitor):
    phase = 2 * np.pi * np.arange(240) / 12
    y, x = np.indices((150, 185))

    def pattern(z):
        return np.tanh(3 * np.sin(z * np.pi / 20))

    for amp in (0., .2, .7, 6.):
        rng = np.random.default_rng(8)
        truth = np.column_stack([(amp if amp < 6 else 0.) * np.cos(phase),
                                 amp * np.sin(phase)])
        result = []
        for i, (dx, dy) in enumerate(truth):
            frame = 128. + 80. * pattern(x - dx) * pattern(y - dy)
            if not amp:
                frame += 5 * np.sin(phase[i]) + rng.normal(0, 2, frame.shape)
            if i == 0:
                tracker = Features(u8(frame))
            result.append(aggregate(tracker.step(u8(frame))))
            monitor.record("LK")
        for j, axis in enumerate("xy"):
            yield dict(method="LK", axis=axis, mode="motion" if amp else "static",
                       amplitude_px=amp if j or amp != 6 else 0.,
                       **grade(np.array(result)[:, j], truth[:, j]))


def robust_check():
    pts = np.array([[0, 0], [100, 1000], [1800, 950], [1820, 5], [1100, 60], [400, 330]])
    target = np.array([1360., 640.])
    m = 1.0002 * np.exp(.0007j) - 1

    def truth(p):
        d = m * (p @ [1., 1j]) + .22 - .32j
        return np.stack((d.real, d.imag), axis=-1)

    v = truth(pts)
    clean = similarity(pts, v, target)
    v[-1] += (8, -4)
    error = similarity(pts, v, target)
    return [float(np.linalg.norm(p[:2] - truth(target))) for p in (clean, error)]


def run(out):
    cv2.setNumThreads(1)
    out.mkdir(parents=True)
    with (out / "memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        rows = list(synthetic_edges(monitor)) + list(synthetic_lk(monitor))
        _save_rows(out / "synthetic.csv", rows)
        errors = robust_check()
        permit = {}
        for method in ("ZNCC", "LK"):
            selected = [r for r in rows if r["method"] == method and r["mode"] != "shadow"]
            for axis in sorted({r["axis"] for r in selected}):
                permit[f"{method}_{axis}"] = all(r["passed"] for r in selected if r["axis"] == axis)
        permit["similarity"] = max(errors) <= .05
        monitor.record("end", True)
    write_json(out / "check.json", dict(permit=permit, model_errors_px=errors,
                                        synthetic_sha256=sha256(out / "synthetic.csv"),
                                        source_sha256=sha256(Path(__file__))))
    print(permit)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
