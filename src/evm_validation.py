"""CP04. Known translations, temporal transfer and negative controls."""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np

from .acquisition import Monitor, memory
from .evm import amplify_many, check_capacity, clipping, linearity
from .evm_evidence import GAINS, _phase, _rms
from .experiment import _save_rows
from .spectral import band_rms, spectrum
from .temporal import Band
from .video import write_json

FPS = 240
BAND = Band(18, 22, 2)
CENTER = slice(240, -240)
WEIGHTS = (1.,)*4


@dataclass(frozen=True)
class Case:
    name: str
    frequency: float = 20
    peak: float = .2
    wavelength: int = 32
    noise: float = 0
    decay: float = 0
    seed: int = 7


CASES = (
    Case("nominal"), Case("lower", 18), Case("upper", 22), Case("off_bin", 20.2),
    Case("transition", 17), Case("stop", 12), Case("small", peak=.05),
    Case("fine", peak=.1, wavelength=16), Case("near_limit", peak=.35),
    Case("noisy", noise=2/255), Case("damped", peak=.35, decay=.55),
    Case("large", peak=1), Case("still", peak=0),
    Case("static_noise", peak=0, noise=2/255, seed=19),
)

# Freeze the CP04 oracle independently of the cases and gains being iterated.
MOTION = ("nominal", "lower", "upper", "off_bin", "transition", "stop", "small",
          "fine", "near_limit", "noisy", "damped", "large")
CONTROLS = ("still", "static_noise")
EXPECTED = {(name, alpha): "control" if name in CONTROLS else "pass"
            for name in MOTION + CONTROLS for alpha in (0, 1, 2, 5, 10)}
EXPECTED["large", 5] = EXPECTED["large", 10] = "limit"


def _expected_limit(row):
    """Check the two recorded nonlinear signatures, never certify their gain."""
    alpha = row["alpha"]
    # Frozen CP04 regression count for the retained 480 x 9 x 128 samples.
    clipping_fraction = 108360 / (480*9*128) if alpha == 10 else 0
    return (row["peak"] == 1 and row["wavelength"] == 32 and row["frequency"] == 20
            and row["clipping"] == clipping_fraction
            and row["frequency_hz"] is not None and abs(row["frequency_hz"]-20) <= .25
            and row["gain"] is not None and 1 < row["gain"] < (1-.15)*(1+alpha))


def grid_failures(rows):
    """Require a bijection with the expected outcomes, including negative cases."""
    counts = Counter((r["name"], r["alpha"]) for r in rows)
    failures = [dict(name=name, alpha=alpha, count=counts[name, alpha], expected_count=1)
                for name, alpha in EXPECTED if counts[name, alpha] != 1]
    for row in rows:
        expected = EXPECTED.get((row["name"], row["alpha"]))
        if (expected is None or row["status"] != expected
                or row["linear"] != (expected != "limit")
                or (row["alpha"] == 0 and row["max_change"] != 0)
                or (expected == "limit" and not _expected_limit(row))
                or (expected != "limit" and row["clipping"] != 0)):
            failures.append(dict(row, expected_status=expected))
    return failures


def render(case):
    t = np.arange(960)/FPS
    d = case.peak*np.exp(-case.decay*t)*np.sin(2*np.pi*case.frequency*t)
    rows = .5 + .3*np.cos(2*np.pi*(np.arange(128)-d[:, None])/case.wavelength)
    frames = np.repeat(rows[:, None, :].astype(np.float32), 9, axis=1)
    if case.noise:
        rng = np.random.default_rng(case.seed)
        frames += case.noise*rng.standard_normal(frames.shape, dtype=np.float32)
    return frames, d


def transfer(f):
    if 18 <= f <= 22:
        return 1.
    if f <= 16 or f >= 24:
        return 0.
    return float((1-np.cos(np.pi*min(f-16, 24-f)/2))/2)


def measure(case, video, result, truth, alpha):
    original = video[CENTER]
    output = result[CENTER]
    before, after = (_phase(stack, case.wavelength) for stack in (original, output))
    k = round(case.frequency*len(before)/FPS)
    source, target = (spectrum(x, FPS) for x in (before, after))
    in_rms, out_rms = band_rms(source, k), band_rms(target, k)
    expected = 1+alpha*transfer(case.frequency)
    reference = truth[CENTER]*expected
    ideal = spectrum(reference, FPS)
    peak = float(target.freq[np.argmax(target.amplitude[1:])+1]) if case.peak else None
    gain = out_rms/in_rms if case.peak and in_rms > .01 else None
    bounded = linearity(truth, alpha, case.wavelength)
    clipped = clipping(output)["fraction"]
    change = float(np.max(np.abs(output-original)))
    # Ideal translated luminance, before quantization, including harmonic distortion.
    model = .5+.3*np.cos(2*np.pi*(np.arange(128)-reference[:, None])/case.wavelength)
    error = _rms(output-model[:, None, :])
    if not bounded:
        status = "limit"
    elif clipped:
        status = "fail"
    elif not case.peak:
        status = "control" if (out_rms <= .01 and (case.noise or change <= 1e-5)) else "fail"
    elif gain is None or abs(gain/expected-1) > .15 or abs(peak-case.frequency) > target.df/2:
        status = "fail"
    else:
        status = "pass"
    row = dict(**asdict(case), alpha=alpha, ideal_total=1+alpha, expected_at_frequency=expected,
               linear=bounded, gain=gain, frequency_hz=peak, amplitude_error_px=float(abs(
                   target.amplitude[k]-ideal.amplitude[k])), input_bin_rms_px=in_rms,
               output_bin_rms_px=out_rms, motion_rms_px=target.rms, trace_rmse_px=_rms(after-reference),
               image_rmse=error, clipping=clipped, max_change=change, status=status)
    return row, after


def validate(output):
    output.mkdir(parents=True)
    rows = []
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        free, rss, _, _ = memory()
        check_capacity((960, 9, 128), len(WEIGHTS), 0, initial=monitor.initial, available=free, rss=rss)
        for case in CASES:
            video, truth = render(case)
            for alpha, result, _ in amplify_many(video, FPS, BAND, GAINS, weights=WEIGHTS,
                                                 progress=monitor.record):
                row, trace = measure(case, video, result, truth, alpha)
                rows.append(row)
                if case.name == "nominal" and alpha in (0, 5, 10):
                    np.savez(output/f"alpha_{alpha}.npz", pixels=result[CENTER, 4], trace=trace,
                             truth=truth[CENTER])
                del result
                monitor.record(case.name, True)
            del video
        monitor.record("end", True)
    if rows:
        _save_rows(output/"gains.csv", rows)
    failures = grid_failures(rows)
    write_json(output/"validation.json", dict(rows=len(rows), counts=Counter(r["status"] for r in rows),
                                             failures=failures, fps=FPS, mode="synthetic_validation",
                                             band=asdict(BAND), weights=WEIGHTS, passed=not failures))
    return not failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    cv2.setNumThreads(1)
    raise SystemExit(0 if validate(parser.parse_args().output) else 1)
