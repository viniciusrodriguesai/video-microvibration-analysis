"""CP05. Compare temporal support on sealed ruler crops, with G3 still exploratory."""
import argparse
from pathlib import Path

import cv2
import numpy as np

from .acquisition import Monitor, memory
from .evm import amplify, check_capacity, clipping, spatial_halo
from .evm_evidence import GAINS, TOL, _rms
from .evm_validation import BAND, FPS
from .experiment import _inputs, _save_rows
from .measurement import locate
from .pyramid import laplacian, reconstruct
from .qualification import window
from .spectral import band_rms, spectrum
from .survey import patches
from .video import write_json

GUARDS = (15, 30, 45, 60, 90, 120, 180, 240)
WEIGHTS = (0., .5)
HALO = spatial_halo(len(WEIGHTS))
BOXES = {"A": (1328, 590, 64, 96), "F": (1634, 288, 56, 64)}


def impulse():
    n = 16384
    h = np.fft.irfft(BAND.response(n, FPS), n=n)
    distance = np.minimum(np.arange(n), n-np.arange(n))
    return {r: float(np.sum(h[distance > r]**2)/np.sum(h**2)) for r in GUARDS}


def spatial_response():
    """In-phase response of the active detail for unit additional gain."""
    response = {}
    for wavelength in (4, 8, 16, 32, 64):
        wave = np.cos(2*np.pi*np.arange(192)/wavelength)
        levels = laplacian(np.tile(wave[:, None], (1, 40)), len(WEIGHTS))
        details = [level*w for level, w in zip(levels, WEIGHTS)]
        mapped = reconstruct([*details, np.zeros_like(levels[-1])])[32:-32, 20]
        reference = wave[32:-32]
        response[wavelength] = float(mapped @ reference / (reference @ reference))
    return response


def screen(a, f, light, guard, right=None):
    right = guard if right is None else right
    if not (len(a) == len(f) == len(light) and min(guard, right) > 0
            and guard+right < len(a)):
        raise ValueError("Contexto inválido")
    shift = np.abs(light-np.median(light[guard:-right]))
    result = dict(invalid_target=int(np.sum(~np.isfinite(a))),
                  invalid_background=int(np.sum(~np.isfinite(f))),
                  light_alerts=int(np.sum((shift > 10) | ~np.isfinite(shift))))
    return dict(**result, valid=not any(result.values()))


def sensitivity(short, extended):
    if short.shape != extended.shape or not short.size:
        raise ValueError("Trechos úteis diferentes")
    delta = short-extended
    rms = _rms(extended)
    relative = _rms(delta)/rms if rms > TOL else None
    maximum = float(np.max(np.abs(delta)))
    return dict(relative=relative, max_abs=maximum, correction_rms=rms,
                passed=relative <= .01 if relative is not None else maximum <= TOL,
                edge_rms=_rms(np.concatenate((delta[:30], delta[-30:]))),
                center_rms=_rms(delta[30:-30]) if len(delta) > 60 else None)


def _track(frames, monitor):
    positions = np.empty(len(frames))
    for i, frame in enumerate(frames):
        positions[i] = locate(frame, (0, 1), -1).position
        monitor.record("track")
    return positions


def _context(folder, info, plan, pts, start, stop, monitor):
    margin = max(GUARDS)
    channels = {}
    for key in ("A", "F", "L"):
        source, box = plan["rois"][key][:2]
        raw = patches(folder, info, source, box)[start-margin:stop+margin]
        channels[key] = raw.mean(axis=(1, 2)) if key == "L" else _track(raw, monitor)
    rows = []
    grid_fps = window(pts, start-60, stop+60, info["duplicates"], 24)["fps"]
    for r in GUARDS:
        segment = slice(margin-r, margin+stop-start+r)
        a, f, light = (channels[k][segment] for k in ("A", "F", "L"))
        quality = screen(a, f, light, r)
        timing = window(pts, start-r, stop+r, info["duplicates"], 24)
        peak = float(np.max(np.abs(a-a.mean()))) if not quality["invalid_target"] else None
        times = np.asarray(pts[start-r:stop+r])/2400
        jitter = np.max(np.abs(times-times[0]-np.arange(len(times))/grid_fps))
        phase_error = float(2*np.pi*24*jitter)
        rows.append(dict(guard=r, **quality, c1=timing["eligible"] and phase_error <= .1,
                         grid_phase_rad=phase_error, fps=timing.get("fps"),
                         centered_peak_px=peak, min_light=float(light.min()),
                         peak_to_peak_px=float(np.ptp(a)) if peak is not None else None))
    return rows


def _correction(raw, start, stop, guard, pad, fps, monitor, right=None):
    right = guard if right is None else right
    frames = raw[start-guard:stop+right].astype(np.float32)
    frames /= 255
    out = amplify(frames, fps, BAND, 1, weights=WEIGHTS, pad=pad, progress=monitor.record)
    core = (slice(guard, -right), slice(HALO, -HALO), slice(HALO, -HALO))
    return out[core]-frames[core]


def _compare(raw, start, stop, checks, monitor):
    rows = []
    # Same time grid for every guard in this window, as in CP03.
    fps = next(c["fps"] for c in checks if c["guard"] == 60)
    for pad in (0, FPS):
        previous = {}
        for check in checks:
            r = check["guard"]
            if not (check["valid"] and check["c1"]):
                continue
            current = _correction(raw, start, stop, r, pad, fps, monitor)
            if previous:
                partners = {max(previous)}
                if r % 2 == 0 and r//2 in previous:
                    partners.add(r//2)
                for shorter in sorted(partners):
                    rows.append(dict(pad=pad, smaller=shorter, larger=r,
                                     **sensitivity(previous[shorter], current)))
            previous = {g: a for g, a in previous.items() if g*2 > r and g*2 in GUARDS}
            previous[r] = current
            monitor.record("guard", True)
    return rows


def _stress(raw, box, roi, start, stop, fps, monitor):
    # Exact linear superposition before clipping. No high-gain real video is exported.
    original = raw[start:stop, HALO:-HALO, HALO:-HALO].astype(np.float32)/255
    response = _correction(raw, start, stop, 60, 0, fps, monitor)
    y = roi[1]-box[1]-HALO
    x = max(0, roi[0]-box[0]-HALO)
    region = (slice(None), slice(y, y+roi[3]), slice(x, x+roi[2]))
    rows = []
    for alpha in GAINS:
        image = original + alpha*response
        edge = image[region]
        trace = _track(np.clip(edge*255, 0, 255), monitor)
        failed = int(np.sum(~np.isfinite(trace)))
        rms = None
        if not failed:
            spec = spectrum(trace, fps)
            rms = band_rms(spec, round(20/spec.df))
        plateau = edge[:, :3].mean(axis=(1, 2))
        rows.append(dict(alpha=alpha, level_alpha=alpha*.5, apparent_gain=None, lost=failed,
                         band_rms_px=rms, clipping=clipping(image)["fraction"],
                         edge_clipping=clipping(edge)["fraction"],
                         plateau_sd_gray=float(255*plateau.std()),
                         correction_rms_gray=255*alpha*_rms(response)))
        del image, edge
    return rows


def run(output, reference, cp01, seal):
    output.mkdir(parents=True)
    checks, comparisons, stress = [], [], []
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        spatial = spatial_response()
        for folder, info, plan, pts, _ in _inputs(reference, cp01, seal):
            for name in ("tardia", "cauda"):
                start, stop = plan["windows"][name][:2]
                identity = dict(clip=info["id"], window=name, start=start, stop=stop)
                free, rss, _, _ = memory()
                check_capacity((stop-start+480, 96, 64), 2, FPS, initial=monitor.initial,
                               available=free, rss=rss, reserve=64)
                quality = _context(folder, info, plan, pts, start, stop, monitor)
                checks.extend({**identity, **row} for row in quality)
                baseline = next(row for row in quality if row["guard"] == 60)
                for key, box in BOXES.items():
                    source, roi = plan["rois"][key][:2]
                    raw = patches(folder, info, source, box)
                    if key == "A":
                        results = _compare(raw, start, stop, quality, monitor)
                        comparisons.extend({**identity, **row} for row in results)
                    if baseline["valid"] and baseline["c1"]:
                        rows = _stress(raw, box, roi, start, stop, baseline["fps"], monitor)
                        for row in rows:
                            required = 8*(1+row["level_alpha"])*baseline["peak_to_peak_px"]
                            stress.append(dict(**identity, channel=key, target_lambda_min_px=required, **row))
                    del raw
                monitor.record(name, True)
        monitor.record("end", True)
    _save_rows(output/"contexts.csv", checks)
    _save_rows(output/"guards.csv", comparisons)
    _save_rows(output/"stress.csv", stress)
    write_json(output/"ruler.json", dict(cp01=seal, weights=WEIGHTS, halo=HALO, crops=BOXES,
                                         spatial_projection=spatial,
                                         impulse_energy_outside=impulse(), band=vars(BAND),
                                         G6=False, blockers=["G3", "unverified_spatial_scale"],
                                         real_export=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("output", "reference", "cp01", "seal"):
        parser.add_argument(field, type=str if field == "seal" else Path)
    cv2.setNumThreads(1)
    run(**vars(parser.parse_args()))
