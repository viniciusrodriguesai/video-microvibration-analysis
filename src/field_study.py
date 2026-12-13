"""CP06. Fixed geometry and timing diagnostics on sealed CP01 crops only."""
import argparse
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

from .acquisition import Monitor, memory
from .evm import check_capacity
from .experiment import _inputs, _save_rows
from .measurement import locate
from .qualification import window
from .ruler_study import BOXES, FPS, _correction, _track, screen, sensitivity
from .spectral import band_rms, dominant, matches_file_band, spectrum
from .survey import patches
from .video import write_json

FANS = ("V7280", "V7281", "V7282", "V7283")


def designs(start, stop):
    # Left support of 12 and 20 nominal cycles, right support of 8.
    # Supplemental 60/120 left diagnostic after the 144-frame tracking losses.
    # The alternative ends on the last 12-frame grid point with 240 clean
    # frames before 1542. Apply the same offset to the paired control.
    return ((start, stop, 60, 48), (start, stop, 72, 48), (start, stop, 120, 48),
            (start-144, stop-144, 120, 120))


def ruler(folder, info, plan, pts, monitor):
    free, rss, _, _ = memory()
    check_capacity((960, 96, 64), 2, FPS, initial=monitor.initial,
                   available=free, rss=rss, reserve=64)
    first, end = plan["windows"]["tardia"][:2]
    offset = first-384
    channels = {}
    for key in ("A", "F", "L"):
        data = patches(folder, info, *plan["rois"][key][:2])[offset:end+96]
        channels[key] = data.mean(axis=(1, 2)) if key == "L" else _track(data, monitor)
    raw = patches(folder, info, "target", BOXES["A"])
    for name in ("tardia", "cauda"):
        for start, stop, left, right in designs(*plan["windows"][name][:2]):
            grid = window(pts, start-60, stop+60, info["duplicates"], 24)
            fps = grid["fps"]
            checks = []
            for factor in (1, 2):
                lft, rgt = left*factor, right*factor
                lo, hi = start-lft, stop+rgt
                cut = slice(lo-offset, hi-offset)
                a, f, light = (channels[k][cut] for k in ("A", "F", "L"))
                assert len(a) == hi-lo
                quality = screen(a, f, light, lft, rgt)
                timing = window(pts, lo, hi, info["duplicates"], 24)
                t = (np.asarray(pts[lo:hi])-pts[lo])/2400
                phase = float(2*np.pi*24*np.max(np.abs(t-np.arange(len(t))/fps)))
                checks.append(dict(**quality, phase_rad=phase,
                                   c1=grid["eligible"] and timing["eligible"] and phase <= .1,
                                   ptp_px=float(np.ptp(a)) if np.isfinite(a).all() else None))
            eligible = all(q["valid"] and q["c1"] for q in checks)
            for pad in (0, FPS):
                stats = dict.fromkeys(("relative", "max_abs", "correction_rms", "passed",
                                       "edge_rms", "center_rms"))
                if eligible:
                    stats = sensitivity(*(_correction(raw, start, stop, left*i, pad, fps,
                                                      monitor, right*i) for i in (1, 2)))
                yield dict(clip=info["id"], window=name, start=start, stop=stop, fps=fps,
                           left=left, right=right, pad=pad, eligible=eligible,
                           **{f"{k}_{i}": v for i, q in enumerate(checks, 1) for k, v in q.items()},
                           **stats)
                monitor.record(name, True)


def geometry(frame, source):
    """Freeze a box on the outer silhouette using only the middle frame."""
    wall = np.median(frame[:, -10:], axis=1)
    mask = frame < wall[:, None]-30
    if not mask.any(axis=1).all():
        raise ValueError("Silhueta ausente")
    border = frame.shape[1]-1-mask[:, ::-1].argmax(axis=1)
    if source == "housing":
        # Short near-vertical section, outside the slits and rounded base.
        x = int(np.median(border[45:57]))
        box, normal = (x-7, 45, 18, 12), np.array([1., 0.])
    elif source == "post":
        slope, intercept = np.polyfit(np.arange(len(border)), border, 1)
        x = round(32*slope+intercept)
        box = (x-11, 21, 23, 23)
        normal = np.array([1., -slope])/np.hypot(1, slope)
    else:
        raise ValueError("Região desconhecida")
    x, y, w, h = box
    if not (0 <= x <= frame.shape[1]-w and 0 <= y <= frame.shape[0]-h):
        raise ValueError("Silhueta fora da caixa")
    return box, normal


def describe(trace, fps):
    result = dict(k=None, cycles_frame=None, rms=None, peak_band_rms=None, frequency_unit="file_hz")
    if fps is None or not np.isfinite(trace).all():
        return result
    spec = spectrum(trace, fps)
    result["rms"] = spec.rms
    peak = dominant(spec, 30)
    if peak:
        result.update(k=peak.k, cycles_frame=peak.k/len(trace), peak_band_rms=peak.rms_band)
    return result


def fan(folder, info, plan, pts, monitor):
    start, stop = plan["windows"]["central"][:2]
    for key, source in zip("ASFLPW", ("housing", "post", "ref", "light", "blades", "post")):
        parent = info["boxes"][source]
        # W is the wall beside the support, beyond the sloping edge.
        box = (parent[0]+150, parent[1]+16, 32, 32) if key == "W" else plan["rois"][key][1]
        n = np.array([1., 0.])
        if key in "AS":
            mid = patches(folder, info, source, parent)[(start+stop)//2]
            (x, y, w, h), n = geometry(mid, source)
            box = (parent[0]+x, parent[1]+y, w, h)
        raw = patches(folder, info, source, box)[start:stop]
        errors = np.full(len(raw), "", dtype="U16")
        intensity = key in "LPW"
        if intensity:
            values = raw.mean(axis=(1, 2))
        else:
            values = np.empty(len(raw))
            for i, frame in enumerate(raw):
                edge = locate(frame, n, -1 if key == "F" else 1, box[:2])
                values[i], errors[i] = edge.position, edge.reason
                monitor.record(key)
        for size in (480, 240):
            timing = window(pts, stop-size, stop, info["duplicates"], 30)
            fps = timing["fps"] if timing["eligible"] else None
            v = values[-size:]
            reasons = Counter(str(e) for e in errors[-size:] if e)
            row = dict(clip=info["id"], channel=key, unit="gray" if intensity else "px",
                       start=stop-size, stop=stop, n=size, fps=fps, box=" ".join(map(str, box)),
                       nx=None if intensity else n[0], ny=None if intensity else n[1],
                       lost=sum(reasons.values()), causes=str(dict(reasons)), **describe(v, fps))
            yield row, spectrum(v, fps) if fps and not reasons else None
        monitor.record(key, True)


def _fan_band(records, clip, channel, size, k, fps):
    row, spec = records.get((clip, channel, size), ({}, None))
    unit = "gray" if channel in "LPW" else "px"
    if (row.get("unit") != unit or row.get("frequency_unit") != "file_hz"
            or row.get("n") != size or row.get("fps") != fps
            or not matches_file_band(spec, size, fps, k)):
        return None
    return band_rms(spec, k)


def contrast(records):
    """Report the raw contrast only. Geometry and a transferable floor are unverified."""
    for (clip, key, size), (row, _) in records.items():
        if clip == FANS[0] or key not in ("A", "S") or row.get("k") is None:
            continue
        k = row["k"]

        def peak_cycles(n):
            other = records.get((clip, key, n), ({}, None))[0]
            index = other.get("k")
            if (_fan_band(records, clip, key, n, index, row.get("fps")) is not None
                    and other.get("cycles_frame") == index/n):
                return index/n
            return None

        tail, main = peak_cycles(240), peak_cycles(480)
        cycles = {240: tail, 480: main}.get(size)

        def at(channel, ident=clip):
            if cycles is None:
                return None
            return _fan_band(records, ident, channel, size, k, row["fps"])

        bg, ctl, target = at("F"), at(key, FANS[0]), at(key)
        yield dict(clip=clip, channel=key, n=size, k=k, cycles_frame=cycles,
                   target_px=target, background_px=bg, control_px=ctl,
                   light_gray=at("L"), blades_gray=at("P"), wall_gray=at("W"),
                   above_3x=None not in (target, bg, ctl) and target > 3*max(bg, ctl),
                   stable=tail is not None and main is not None and abs(tail-main) <= 1/240+1e-12,
                   comparison_unit="cycles_per_frame", diagnostic_only=True, detection=False, G6=False)


def run(output, reference, cp01, seal, study):
    output.mkdir(parents=True)
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        if study == "ruler":
            rows = [r for item in _inputs(reference, cp01, seal)
                    for r in ruler(*item[:4], monitor)]
            _save_rows(output/"boundaries.csv", rows)
        else:
            records = {(r["clip"], r["channel"], r["n"]): (r, s)
                       for item in _inputs(reference, cp01, seal, FANS)
                       for r, s in fan(*item[:4], monitor)}
            _save_rows(output/"fan.csv", [r for r, _ in records.values()])
            comparisons = list(contrast(records))
            if comparisons:
                _save_rows(output/"contrast.csv", comparisons)
        monitor.record("end", True)
    write_json(output/"study.json", dict(cp01=seal, study=study, G6=False,
                                         physical_clock=False, real_export=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("ruler", "fan"))
    for field in ("output", "reference", "cp01", "seal"):
        parser.add_argument(field, type=str if field == "seal" else Path)
    cv2.setNumThreads(1)
    run(**vars(parser.parse_args()))
