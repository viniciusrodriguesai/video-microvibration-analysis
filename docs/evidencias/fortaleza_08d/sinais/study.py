"""Read-only CP01/CP02 replay and auxiliary spectral tests. Run from project root."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
from scipy.signal import find_peaks

from docs.evidencias.fortaleza_08c.preflight import (
    CP01, CP02, LABELS, REF, channels, records, rows, seal,
)
from src.acquisition import Monitor
from src.experiment import _inputs, _save_rows, read_sealed
from src.field_study import FANS
from src.ingest import sha256
from src.measurement import locate
from src.qualification import window
from src.spectral import band_rms, dominant, spectrum
from src.survey import patches

from .metrics import BLOCK, acf, check, cross, fit, projections, psd_check, short_time, synthetic

HERE = Path(__file__).resolve().parent
FAN = HERE.parents[1]/"fortaleza_06_07"/"fan.csv"


def fan_samples(folder, info, table, monitor):
    """Use archived geometry and normals. No search in the current data."""
    traces = {}
    for key, source in zip("ASFLPW", ("housing", "post", "ref", "light", "blades", "post")):
        r = table[info["id"], key, 480]
        box = tuple(map(int, r["box"].split()))
        raw = patches(folder, info, source, box)[int(r["start"]):int(r["stop"])]
        if key in "LPW":
            traces[key] = raw.mean(axis=(1, 2))
        else:
            normal = float(r["nx"]), float(r["ny"])
            values = np.empty(len(raw))
            for j, frame in enumerate(raw):
                values[j] = locate(frame, normal, -1 if key == "F" else 1, box[:2]).position
                monitor.record(key)
            traces[key] = values
        monitor.record(key, True)
    return traces


def inputs(monitor):
    cp1, cp2 = seal(CP01), seal(CP02)
    index = read_sealed(CP02/"CP02.json", cp2)
    name = "final/pair/results.json"
    arch = read_sealed(CP02/name, index["files"][name])
    check(index["cp01"] == arch["cp01"] == cp1, "Unlinked CP01 and CP02")
    for _, info, plan, pts, previous in _inputs(REF, CP01, cp1):
        ident = info["id"]
        for label in LABELS+(("central",) if ident == "R7273" else ()):
            check(previous[label]["candidate"], "CP01 exclusion")
            lo, hi = plan["windows"][label][:2]
            data = records(index["files"], ident, label, pts, lo, hi)
            traces = dict(zip("AFL", channels(data)))
            old = arch["clips"][ident][label]["channels"]
            expected = {k: (v["invalid"], v["peak"]["k"], v["rms"], v["peak"]["rms_band"])
                        for k, v in old.items()}
            yield ident, label, lo, hi, pts, info["duplicates"], traces, expected
    table = {(r["clip"], r["channel"], int(r["n"])): r for r in rows(FAN)}
    check(len(table) == 48, "CP06 table size")
    for folder, info, plan, pts, _ in _inputs(REF, CP01, cp1, FANS):
        ident = info["id"]
        traces = fan_samples(folder, info, table, monitor)
        start, hi = plan["windows"]["central"][:2]
        check(hi-start == 480, "CP06 support")
        for label, n in (("central", 480), ("cauda", 240)):
            expected = {}
            for key in traces:
                r = table[ident, key, n]
                check((int(r["start"]), int(r["stop"])) == (hi-n, hi), "CP06 interval")
                expected[key] = (int(r["lost"]), *(float(r[k]) if r[k] else None
                                  for k in ("k", "rms", "peak_band_rms")))
            yield (ident, label, hi-n, hi, pts, info["duplicates"],
                   {k: x[-n:] for k, x in traces.items()}, expected)


def local_peaks(spec):
    a = spec.amplitude
    indices = find_peaks(a, height=64*np.finfo(float).eps*max(1., a.max()))[0]
    eligible = [k for k in indices if 5 <= k and k+2 < len(a) and spec.freq[k+2] <= 30]
    return sorted(eligible, key=lambda k: -a[k])


def describe(x, timing, pts, trimmed, spec, peak):
    fs = spec.fs
    maxima = local_peaks(spec)
    check(maxima and maxima[0] == peak.k, "C3 peak")
    s90 = spectrum(x[:trimmed["n"]], trimmed["fps"]) if trimmed["eligible"] else None
    p90 = dominant(s90, 30) if s90 else None
    linear = dominant(spectrum(x, fs, linear=True), 30)
    lag = round(len(x)/peak.k)
    t = (np.array(pts)-pts[0])/2400
    kernel = 2*np.hanning(len(x)+1)[:-1]*(x-x.mean())/(len(x)/2)
    z = kernel @ np.exp(-2j*np.pi*peak.frequency*t)
    nominal = kernel @ np.exp(-2j*np.pi*peak.k*np.arange(len(x))/len(x))
    out = dict(file_fps=fs, duration_file_s=len(x)/fs, df=spec.df, nyquist_file_hz=fs/2,
               phase30_rad=timing["phase_rad"], k=peak.k, cpf=peak.k/len(x),
               peak_file_hz=peak.frequency, rms=spec.rms, band=peak.rms_band,
               band_rest_db=peak.band_to_rest_db, lag=lag, acf=acf(x)[lag],
               pts_complex_abs_delta=abs(z-nominal), linear_file_hz=linear.frequency if linear else None,
               c1_90=trimmed["eligible"], df_90=s90.df if s90 else None,
               peak_90_file_hz=p90.frequency if p90 else None,
               rms_90=s90.rms if s90 else None, band_90=p90.rms_band if p90 else None,
               **psd_check(x, spec))
    for rank in range(3):
        k = maxima[rank] if rank < len(maxima) else None
        out[f"k{rank+1}"] = k
        out[f"amplitude{rank+1}"] = spec.amplitude[k] if k else None
    for label, ratio in (("half", .5), ("third", 1/3), ("double", 2), ("triple", 3)):
        center = peak.k*ratio
        inside = 5 <= center and (center+2)*spec.df <= 30
        near = next((i for i in maxima if abs(i-center) <= 1), None) if inside else None
        out[label+"_eligible"] = inside
        out[label+"_k"] = near
        out[label+"_amplitude_ratio"] = spec.amplitude[near]/spec.amplitude[peak.k] if near else None
    return out


def synch(tables, case, signals, rate, cycles):
    target = "A" if case["clip"].startswith("R") else "S"
    if target not in signals:
        return
    x = signals[target]
    for cpf in cycles:
        z = projections(x, cpf)
        for key, y in signals.items():
            if key == target:
                continue
            u = projections(y, cpf)
            common = dict(**case, x=target, y=key, y_unit="gray" if key in "LPW" else "px",
                          cpf=cpf, file_hz=cpf*rate)
            coh, phase = cross(z, u)
            leave = []
            for j, (a, b) in enumerate(zip(z, u)):
                angle = np.angle(np.conj(a)*b) if a and b else None
                removed = cross(np.delete(z, j), np.delete(u, j))[0] if len(z) > 2 else None
                if removed is not None:
                    leave.append(removed)
                tables["blocks"].append(dict(**common, block=j, start=case["lo"]+j*BLOCK,
                                            x_peak_px=abs(a), y_peak=abs(b),
                                            phase_y_minus_x_rad=angle, coherence_without=removed))
            corr = np.corrcoef(x, y)[0, 1] if x.std() and y.std() else None
            tables["cross"].append(dict(**common, blocks=len(z), corr_zero=corr,
                                         coherence=coh, phase_y_minus_x_rad=phase,
                                         leave_min=min(leave, default=None),
                                         leave_max=max(leave, default=None)))


def evaluate(tables, ident, label, lo, hi, pts, duplicates, traces, expected):
    timing = window(pts, lo, hi, duplicates, 30)
    trimmed = window(pts, lo, lo+(hi-lo)*9//10, duplicates, 30)
    segments = [window(pts, i, i+BLOCK, duplicates, 30) for i in range(lo, hi, BLOCK)]
    case = dict(clip=ident, window=label, lo=lo, hi=hi, n=hi-lo)
    valid = {}
    for key, x in traces.items():
        base = dict(**case, channel=key, unit="gray" if key in "LPW" else "px")
        lost = int(np.sum(~np.isfinite(x)))
        check(len(x) == hi-lo and lost == expected[key][0], "Lost samples")
        blocked = bool(lost) or not timing["eligible"]
        tables["screen"].append(dict(**base, c1=timing["eligible"], lost=lost,
                                     blocked=blocked, c1_blocks=all(q["eligible"] for q in segments),
                                     max_block_phase30_rad=max(q["phase_rad"] for q in segments)))
        if blocked:
            check(expected[key][1] is None, "Unexpected veto")
            continue
        fs = timing["fps"]
        spec = spectrum(x, fs)
        peak = dominant(spec, 30)
        check(peak is not None and peak.k == expected[key][1], "Historical peak")
        np.testing.assert_allclose([spec.rms, band_rms(spec, peak.k)], expected[key][2:],
                                   atol=1e-12, rtol=1e-12)
        result = describe(x, timing, pts[lo:hi], trimmed, spec, peak)
        for k in np.flatnonzero(spec.freq <= 30):
            tables["spectra"].append(dict(**base, k=k, file_hz=spec.freq[k],
                                          amplitude=spec.amplitude[k], psd=spec.psd[k]))
        if ident.startswith("R") and key == "A":
            for damped in (False, True):
                tables["fit"].append(dict(**base, **fit(x, fs, damped)))
        if all(q["eligible"] for q in segments):
            valid[key] = x
            f, avg, blocks, err = short_time(x, fs)
            result["welch_err"] = err
            for k in np.flatnonzero(f <= 30):
                levels = {f"psd_{i}": s.psd[k] for i, s in enumerate(blocks)}
                tables["stft"].append(dict(**base, k=k, file_hz=f[k], welch_psd=avg[k],
                                           **{f"psd_{i}": levels.get(f"psd_{i}") for i in range(5)}))
        tables["metrics"].append(dict(**base, **result))
    cpf = (1/12,) if ident.startswith("R") else (31/480, 37/480, 51/480)
    if valid:
        synch(tables, case, valid, timing["fps"], cpf)


def run(out, synthetic_only=False):
    cv2.setNumThreads(1)
    out.mkdir(parents=True)
    tables = defaultdict(list)
    with (out/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        with (out/"synthetic.json").open("x", encoding="utf8") as dest:
            json.dump(synthetic(), dest, indent=2, allow_nan=False)
        monitor.record("synthetic", True)
        if synthetic_only:
            return
        for values in inputs(monitor):
            evaluate(tables, *values)
            monitor.record(values[0], True)
        check(len(tables["screen"]) == 75, "Missing signals")
        for key, data in tables.items():
            _save_rows(out/(key+".csv"), data)
        report = dict(protocol=sha256(HERE/"protocolo.md"), cp01=seal(CP01), cp02=seal(CP02),
                      cp06=sha256(FAN), records={k: len(v) for k, v in tables.items()},
                      blocked=sum(r["blocked"] for r in tables["screen"]),
                      physical_hz=None, mechanical_detection=None, real_evm=False)
        with (out/"audit.json").open("x", encoding="utf8") as dest:
            json.dump(report, dest, indent=2, allow_nan=False)
        monitor.record("done", True)
    print(report)


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2:] == ["--synthetic-only"])
