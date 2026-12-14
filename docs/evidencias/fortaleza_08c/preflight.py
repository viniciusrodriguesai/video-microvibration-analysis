"""Audit original signals only. No real EVM, output gain or window search."""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

from src.acquisition import Monitor
from src.experiment import _inputs, _save_rows, _track, read_sealed
from src.ingest import sha256, verify_source
from src.qualification import window
from src.ruler_study import screen
from src.spectral import band_rms, dominant, matches_file_band, separated, spectrum

from .mov import describe

ROOT = Path("outputs")
CP01 = ROOT/"fortaleza_01"
CP02 = ROOT/"fortaleza_02"
REF = ROOT/"fortaleza_00a"
TAIL = {"R7274": (1200, 1440), "R7273": (2880, 3120)}
LABELS = ("tardia", "cauda", "contexto", "guarda_cauda")
CP06 = Path("docs/evidencias/fortaleza_06_07/boundaries.csv")


def seal(cp):
    import re
    return re.search("[0-9a-f]{64}", (cp/"aprovacao.md").read_text(encoding="utf8"))[0]


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sealed(files, name):
    path = CP02/name
    if sha256(path) != files[name]:
        raise ValueError("CP02 digest mismatch")
    return path


def records(files, clip, name, pts, lo, hi):
    data = rows(sealed(files, f"final/pair/{clip}/{name}/signals.csv"))
    if len(data) != hi-lo or any(int(row["frame"]) != i or int(row["pts2400"]) != pts[i]
                                 for i, row in enumerate(data, lo)):
        raise ValueError("Frame or timestamp mismatch")
    return data


def channels(data):
    def position(row, key):
        return float(row[key+"_position"]) if str(row[key+"_valid"]) == "True" else np.nan

    return (np.array([position(row, "A") for row in data]),
            np.array([position(row, "F") for row in data]),
            np.array([float(row["L_gray"]) for row in data]))


def supports(folder, info, plan, pts, context, monitor):
    clip = info["id"]
    start, stop = TAIL[clip]
    lo, hi = plan["windows"]["contexto"][:2]
    if (lo, hi) != (start-300, stop+60):
        raise ValueError("Unexpected CP02 context")
    # CP02 spans all of S and the first 540 samples of L. Only the last 36 need C2.
    more, _ = _track(folder, info, plan["rois"], range(hi, stop+96), monitor)
    data = context[60:]+list(more.values())
    np.testing.assert_array_equal([int(r["frame"]) for r in data], np.arange(start-240, stop+96))
    past, = [r for r in rows(CP06) if r["clip"] == clip and r["window"] == "cauda"
             and (r["left"], r["right"], r["pad"]) == ("120", "48", "240")]
    for i, (name, left, right) in enumerate((("S", 120, 48), ("L", 240, 96)), 1):
        a, b = start-left, stop+right
        traces = data[240-left:480+right]
        target, ref, light = channels(traces)
        quality = screen(target, ref, light, left, right)
        clocks = [window(pts, a, b, info["duplicates"], f) for f in (24, 30, 40)]
        grid = (np.asarray(pts[a:b])-pts[a])/2400-np.arange(b-a)/240
        phase = 2*np.pi*24*np.max(np.abs(grid))
        ptp = np.ptp(target)
        np.testing.assert_allclose(ptp, float(past[f"ptp_px_{i}"]), atol=1e-10, rtol=0)
        if any(str(v) != past[f"{k}_{i}"] for k, v in quality.items()):
            raise ValueError("CP06 screen mismatch")
        row = dict(clip=clip, support=name, start=a, stop=b, n=b-a, fps=clocks[0]["fps"],
                   phase24_grid=phase, phase30_fit=clocks[1]["phase_rad"],
                   phase40_fit=clocks[2]["phase_rad"], c1_24=phase <= .1 and clocks[0]["eligible"],
                   c1_30=clocks[1]["eligible"], c1_40=clocks[2]["eligible"], **quality,
                   peak_px=np.max(np.abs(target-target.mean())), ptp_px=ptp,
                   ref_ptp_px=np.ptp(ref), max_light_shift_gray=np.max(np.abs(
                       light-np.median(light[left:-right]))))
        for key in "AF":
            row[key+"_min_margin_px"] = min(int(t[key+"_margin"]) for t in traces)
            row[key+"_min_contrast"] = min(float(t[key+"_contrast"]) for t in traces)
        for alpha in (1, 5, 10):
            row[f"lambda_gt_px_{alpha}"] = 8*(1+.5*alpha)*ptp
        yield row


def measured(clip, name, data, timing, k):
    if not timing["eligible"]:
        raise ValueError("C1 veto")
    n, fs = timing["n"], timing["fps"]
    row = dict(clip=clip, window=name, n=n, file_fps=fs, df=fs/n, k=k,
               cycles_frame=k/n, center_file_hz=k*fs/n)
    for ch, signal in zip("AFL", channels(data), strict=True):
        spec = spectrum(signal, fs)
        if not matches_file_band(spec, n, fs, k):
            raise ValueError("Incompatible C3 grid")
        peak = dominant(spec, 30)
        unit = "gray" if ch == "L" else "px"
        row[f"{ch}_peak_file_hz"] = peak.frequency if peak else None
        row[f"{ch}_rms_{unit}"] = spec.rms
        row[f"{ch}_band_{unit}"] = band_rms(spec, k)
    return row


def run(raw, out):
    cv2.setNumThreads(1)
    out.mkdir(parents=True)
    manifest = {r["id"]: r for r in rows(REF/"manifesto.csv")}
    cp1 = seal(CP01)
    index = read_sealed(CP02/"CP02.json", seal(CP02))
    files = index["files"]
    archive = read_sealed(CP02/"final/pair/results.json", files["final/pair/results.json"])
    if index["cp01"] != cp1 or archive["cp01"] != cp1:
        raise ValueError("Unlinked checkpoints")
    baseline = read_sealed(CP02/"final/synthetic/results.json", files["final/synthetic/results.json"])
    pairs = archive["comparisons"]
    meta, support, spectra, decision = [], [], {}, []
    with (out/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        for folder, info, plan, pts, previous in _inputs(REF, CP01, cp1):
            clip = info["id"]
            origin = manifest[clip]
            path = raw/origin["subpasta"]/origin["arquivo"]
            verify_source(path, origin)
            original, date = describe(path)
            variant, date_e = describe(raw/"videos"/f"IMG_E{clip[1:]}.MOV")
            if (original["samples"] != len(pts) or original["timescale"] != 2400
                    or tuple(plan["windows"]["cauda"][:2]) != TAIL[clip]):
                raise ValueError("Unexpected source or interval")
            for kind, report in (("selected", original), ("E_metadata_only", variant)):
                meta.append(dict(clip=clip, variant=kind, **report, same_date_tag=date == date_e,
                                 capture_fps=info["fps_capture"], playback_fps=info["fps_playback"],
                                 edited_record=info["edited"], physical_s=info["physical_duration_s"]))
            for name in LABELS+(("central",) if clip == "R7273" else ()):
                lo, hi = plan["windows"][name][:2]
                if not previous[name]["candidate"]:
                    raise ValueError("Excluded by CP01")
                data = records(files, clip, name, pts, lo, hi)
                if name == "contexto":
                    support.extend(supports(folder, info, plan, pts, data, monitor))
                other = "tardia" if name == "central" else name
                k = pairs[other+"_"+name]["k"]
                timing = window(pts, lo, hi, info["duplicates"], 30)
                result = measured(clip, name, data, timing, k)
                if clip == "R7274" and result["A_peak_file_hz"] != result["center_file_hz"]:
                    raise ValueError("Target bin differs from sealed result")
                spectra[clip, name] = result
            verify_source(path, origin)
            monitor.record(clip, True)
        for label, prior in pairs.items():
            # Allow underscores within the sealed name guarda_cauda.
            a, b = next((x, y) for x in LABELS for y in (*LABELS, "central") if x+"_"+y == label)
            t, c = spectra["R7274", a], spectra["R7273", b]
            if (t["n"], t["k"]) != (c["n"], c["k"]):
                raise ValueError("Not a common k/N")
            for side, row in (("target", t), ("control", c)):
                for ch in "AF":
                    np.testing.assert_allclose(row[ch+"_band_px"], prior["rms_band_px"][side+"_"+ch],
                                               rtol=1e-12, atol=0)
            signal, background, control = t["A_band_px"], t["F_band_px"], c["A_band_px"]
            ratio = signal/max(background, control)
            decision.append(dict(pair=label, same_file_grid=t["file_fps"] == c["file_fps"],
                                 ratio_without_floor=ratio, above_3x_without_floor=ratio > 3,
                                 synthetic_only_px=baseline["noise_floor_px"], applicable_floor_px=None,
                                 separated=separated(signal, background, control, None)))
        for name, data in (("headers", meta), ("support", support),
                           ("spectra", list(spectra.values())), ("pairs", decision)):
            _save_rows(out/(name+".csv"), data)
        monitor.record("end", True)
    print("Seals and five original contrasts checked. Missing transferable floor. No field EVM.")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
