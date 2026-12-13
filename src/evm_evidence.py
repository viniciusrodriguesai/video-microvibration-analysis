"""Reproduce the initial CP03 measurements and the sealed ruler preflight."""

import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np
import scipy
from scipy.fft import rfft

from .acquisition import Monitor, memory
from .evm import amplify, check_capacity, clipping, export, linearity, spatial_halo
from .experiment import _inputs, read_sealed
from .ingest import sha256
from .pyramid import laplacian, reconstruct
from .qualification import window
from .survey import patches
from .temporal import Band, bandpass
from .video import write_json


FPS = 120
BAND = Band(4, 6, .5)
GAINS = (0, 1, 2, 5, 10)
TOL = 1e-5


def _rms(values):
    return float(np.sqrt(np.mean(np.square(values, dtype=np.float64))))


def _tone(values):
    return 2*np.mean(values*np.exp(-2j*np.pi*5*np.arange(len(values))/FPS))


def _grating(wavelength=32, peak=.2, noise=0, flicker=0):
    t = np.arange(480)/FPS
    d = peak*np.sin(2*np.pi*5*t)
    contrast = .3 + flicker*np.sin(2*np.pi*5*t)
    phase = 2*np.pi*(np.arange(128)-d[:, None])/wavelength
    frames = np.repeat((.5+contrast[:, None]*np.cos(phase))[:, None, :], 9, axis=1)
    if noise:
        frames += noise*np.random.default_rng(7).standard_normal(frames.shape)
    return frames.astype(np.float32), d


def _phase(frames, wavelength):
    coefficient = frames.mean(axis=1) @ np.exp(-2j*np.pi*np.arange(frames.shape[-1])/wavelength)
    return -np.unwrap(np.angle(coefficient))*wavelength/(2*np.pi)


def _gain_case(frames, truth, wavelength, alpha, weights, monitor, avi=None):
    timings = {}
    result = amplify(frames, FPS, BAND, alpha, weights=weights, progress=monitor.record, timings=timings)
    before, after = (_phase(stack, wavelength) for stack in (frames, result))
    in_rms, out_rms = (float(abs(_tone(trace))/np.sqrt(2)) for trace in (before, after))
    content = clipping(result)
    peak = None
    if in_rms > .01 and not content["fraction"]:
        peak = int(np.argmax(abs(rfft(after-after.mean()))))*FPS/len(after)
    difference = result-frames
    if avi is not None:
        timings["export"] = export(avi, result, FPS, progress=monitor.record)
    return dict(wavelength_px=wavelength, input_peak_px=float(np.abs(truth).max()),
                alpha=alpha, ideal_total=1+alpha, alpha_levels=[alpha*w for w in weights],
                ideal_levels=[1+alpha*w for w in weights], apparent_gain=out_rms/in_rms if in_rms > .01 else None,
                input_rms_bin_px=in_rms, output_rms_bin_px=out_rms, output_peak_hz=peak,
                linearity_at_max_active_gain=linearity(truth, alpha*max(weights), wavelength),
                clipping=content, luminance_change_rms=_rms(difference),
                max_abs_change=float(np.abs(difference).max()), **timings)


def _filters():
    rng = np.random.default_rng(19)
    recon = {}
    for h, w in [(128, 192), (127, 191)]:
        for key, image in (("flat", np.full((h, w), .375, np.float32)),
                           ("ramp", np.tile(np.linspace(0, 1, w, dtype=np.float32), (h, 1))),
                           ("noise", rng.random((h, w), dtype=np.float32)),
                           ("impulse", np.pad(np.ones((1, 1), np.float32), ((0, h-1), (0, w-1))))):
            levels = laplacian(image, 3)
            recon[f"{h}x{w}_{key}"] = dict(error=float(np.abs(reconstruct(levels)-image).max()),
                                          detail_min=float(levels[0].min()),
                                          detail_max=float(levels[0].max()))
    responses = []
    for n in (480, 481):
        t = np.arange(n)/FPS
        q = np.stack([np.cos(2*np.pi*5*t+.2), np.sin(2*np.pi*15*t), np.ones(n)], axis=1)
        y = bandpass(q.astype(np.float32), FPS, BAND, pad=120)
        coefficient = _tone(y[120:360, 0])
        responses.append(dict(n=n, gain_5_hz=float(abs(coefficient)),
                              phase_error_rad=float(abs(np.angle(coefficient*np.exp(-.2j)))),
                              gain_15_hz=float(np.sqrt(2)*_rms(y[120:360, 1])),
                              constant_error=float(np.abs(y[:, 2]).max())))
    t = np.arange(-360, 360)/FPS
    burst = (np.exp(-.5*(t/.38)**2)*np.cos(2*np.pi*5.2*t+.3)).astype(np.float32)
    extended = bandpass(burst, FPS, BAND)[240:480]
    short = bandpass(burst[120:-120], FPS, BAND)[120:360]
    signal = rng.normal(size=(481, 9, 7)).astype(np.float32)
    a = bandpass(signal, FPS, BAND, pad=60, batch=11)
    b = bandpass(signal, FPS, BAND, pad=60, batch=999)
    ref = bandpass(signal.astype(np.float64), FPS, BAND, pad=60, batch=999)
    return dict(reconstruction=recon, responses=responses, burst_guard_relative_rms=_rms(short-extended)/_rms(extended),
                batch_max_abs=float(np.abs(a-b).max()), float32_max_abs=float(np.abs(a-ref).max()),
                fft_dtype=str(rfft(signal, axis=0).dtype))


def _pilot(monitor):
    rng = np.random.default_rng(31)
    shape = (481, 63, 95)
    free, rss, _, _ = memory()
    check_capacity(shape, 3, 60, initial=monitor.initial, available=free, rss=rss, reserve=0)
    video = rng.random(shape, dtype=np.float32)
    passes = []
    for i in range(4):
        timings = {}
        result = amplify(video, FPS, BAND, 5, pad=60, progress=monitor.record, timings=timings)
        monitor.record(f"pilot_{i}", True)
        passes.append(dict(private_mib=memory()[3], output_probe=float(result[240, 31, 47]), **timings))
        del result
    return passes


def synthetic(output):
    output.mkdir(parents=True)
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        filters = _filters()
        pilot = _pilot(monitor)
        frames, truth = _grating()
        uniform = [_gain_case(frames, truth, 32, k, (1,)*4, monitor, output/f"alpha_{k}.avi") for k in GAINS]
        scales = []
        for wavelength in (4, 8, 16, 32):
            frames_small, d = _grating(wavelength, peak=.1)
            scales.append(_gain_case(frames_small, d, wavelength, 5, (0, .5, 1), monitor))
        controls = {}
        for name, params in dict(static=dict(peak=0), noise=dict(peak=0, noise=.007),
                                 spatial_flicker=dict(peak=0, flicker=.18),
                                 beyond_linear=dict(peak=3)).items():
            frames_case, d = _grating(**params)
            controls[name] = _gain_case(frames_case, d, 32, 10, (1,)*4, monitor)
        monitor.record("end", True)
    g4 = (max(r["error"] for r in filters["reconstruction"].values()) <= TOL
          and all(.95 <= r["gain_5_hz"] <= 1.05 and r["phase_error_rad"] <= .05
                  and r["gain_15_hz"] <= .05 and r["constant_error"] <= TOL for r in filters["responses"]))
    g5 = (uniform[0]["max_abs_change"] <= TOL and all(
        abs(r["apparent_gain"]/r["ideal_total"]-1) <= .15 and r["clipping"]["fraction"] == 0
        and r["linearity_at_max_active_gain"] and abs(r["output_peak_hz"]-5) <= .125 for r in uniform)
        and controls["static"]["max_abs_change"] <= TOL
        and controls["static"]["apparent_gain"] is None
        and controls["spatial_flicker"]["clipping"]["fraction"] > 0
        and not controls["beyond_linear"]["linearity_at_max_active_gain"]
        and filters["burst_guard_relative_rms"] <= .01 and filters["batch_max_abs"] <= TOL
        and filters["float32_max_abs"] <= TOL and pilot[-1]["private_mib"]-pilot[1]["private_mib"] <= 32)
    report = dict(g4=g4, g5=g5, filters=filters, uniform=uniform, scales=scales,
                  controls=controls, pilot=pilot, versions=dict(opencv=cv2.__version__,
                                                                numpy=np.__version__, scipy=scipy.__version__))
    write_json(output/"synthetic.json", report)
    return g4 and g5


def _excursion(cp, files, ident, name, start, stop):
    rel = f"final/pair/{ident}/{name}/signals.csv"
    path = cp/rel
    if sha256(path) != files[rel]:
        raise ValueError("Trajetória do CP02 divergente")
    with path.open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if [int(r["frame"]) for r in rows] != list(range(start, stop)):
        raise ValueError("Trajetória fora do contexto selado")
    values = np.array([float(r["A_position"] or "nan") for r in rows])
    if not np.isfinite(values).all() or not all(r["A_valid"] == "True" for r in rows):
        return dict(track_complete=False)
    peak, ptp = float(np.abs(values-values.mean()).max()), float(np.ptp(values))
    return dict(track_complete=True, centered_peak_px=peak, peak_to_peak_px=ptp,
                required_lambda_strictly_above_px={a: 8*(1+a*.5)*ptp for a in GAINS})


def _guard_delta(stack, guard, fps, band, halo, monitor):
    scaled = stack.astype(np.float32)/255
    result = amplify(scaled, fps, band, 1, weights=(0, .5), progress=monitor.record)
    region = (slice(guard, -guard), slice(halo, -halo), slice(halo, -halo))
    return result[region] - scaled[region]


def ruler(output, ref, cp01, seal01, cp02, seal02, synthetic_report):
    proof = json.loads(synthetic_report.read_text(encoding="utf8"))
    if not (proof["g4"] and proof["g5"]):
        raise ValueError("Triagem real requer os portões sintéticos aprovados")
    cp = read_sealed(cp02/"CP02.json", seal02)
    if cp["cp01"] != seal01.lower():
        raise ValueError("Checkpoints incompatíveis")
    output.mkdir(parents=True)
    results = {}
    band = Band(18, 22, 2)
    box = (1328, 590, 64, 96)
    halo = spatial_halo(2)
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        for folder, info, plan, pts, _ in _inputs(ref, cp01, seal01):
            ident = info["id"]
            raw = patches(folder, info, "target", box)
            summary = {}
            for name, useful, context in (("full", "tardia", "contexto"), ("tail", "cauda", "guarda_cauda")):
                start, stop = plan["windows"][useful][:2]
                if [start-60, stop+60] != plan["windows"][context][:2]:
                    raise ValueError("Guarda de 60 quadros diferente do plano selado")
                track = _excursion(cp02, cp["files"], ident, context, start-60, stop+60)
                tests = {r: window(pts, start-r, stop+r, info["duplicates"], 24) for r in (30, 60)}
                entry = dict(useful=[start, stop], excursion=track, timing=tests, eligible=False)
                c1_pass = all(check["eligible"] for check in tests.values())
                reasons = ["no_validated_wavelength_for_edge"]
                if not c1_pass:
                    reasons.append("cadence")
                if not track["track_complete"]:
                    reasons.append("tracking")
                if c1_pass and track["track_complete"]:
                    resident = memory()
                    check_capacity((stop-start+120, box[3], box[2]), 2, 0, initial=monitor.initial,
                                   available=resident[0], rss=resident[1], reserve=0)
                    fps = tests[60]["fps"]
                    a, b = (_guard_delta(raw[start-r:stop+r], r, fps, band, halo, monitor) for r in (30, 60))
                    component = _rms(b)
                    relative = _rms(a-b)/component if component > TOL else None
                    entry.update(file_fps=fps, correction_rms=component, guard_relative_rms=relative,
                                 guard_max_abs=float(np.abs(a-b).max()),
                                 guard_pass=(relative <= .01 if relative is not None
                                             else float(np.abs(a-b).max()) <= TOL))
                    if not entry["guard_pass"]:
                        reasons.append("temporal_guard_sensitivity")
                    del a, b
                entry["limits"] = reasons
                summary[name] = entry
                monitor.record(f"{ident}_{name}", True)
            results[ident] = summary
        monitor.record("end", True)
    write_json(output/"ruler.json", dict(exploratory_export=False, quantitative=False, band=vars(band),
                                         input_roi=box, excluded_border=halo, measured_gain=None,
                                         weights=[0, .5], spatial_model="broadband_edge", clips=results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("synthetic").add_argument("output", type=Path)
    real = subcommands.add_parser("ruler")
    for field in ("output", "reference", "cp01", "seal01", "cp02", "seal02", "synthetic_report"):
        real.add_argument(field, type=str if field.startswith("seal") else Path)
    args = parser.parse_args()
    cv2.setNumThreads(1)
    if args.command == "synthetic":
        return 0 if synthetic(args.output) else 1
    ruler(args.output, args.reference, args.cp01, args.seal01, args.cp02, args.seal02, args.synthetic_report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
