"""Focused synthetic checks for CP08B. Never opens field data."""
import argparse
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.special import ndtr

from .acquisition import Monitor
from .evm_evidence import _rms
from .experiment import _save_rows
from .measurement import locate
from .spectral import dominant, spectrum

TIME = np.arange(240)/120
WAVE = np.sin(2*np.pi*5*TIME)


def edge_metrics(measured, truth):
    metrics = dict(bias_px=None, rmse_px=None, rms_error_px=None, amplitude_error_px=None,
                   peak_hz=None, passed=False)
    if not np.isfinite(measured).all():
        return metrics
    centered = measured-measured.mean()
    rms_error = abs(_rms(centered)-_rms(truth))
    rmse = _rms(centered-truth)
    spec = spectrum(centered, 120)
    peak = dominant(spec, 30)
    error = abs(spec.amplitude[10]-np.max(np.abs(truth)))
    passed = rmse <= .10 and rms_error <= .05
    if truth.any():
        passed = passed and error <= .05 and peak is not None and abs(peak.frequency-5) <= .25
    return dict(bias_px=np.mean(measured-truth), rmse_px=rmse, rms_error_px=rms_error,
                amplitude_error_px=error, peak_hz=peak.frequency if peak else None, passed=passed)


def edge_trial(case, amplitude, seed=None):
    angle = np.deg2rad({"rotated": 27, "mismatch": 8}.get(case, 0))
    normal = np.array([np.cos(angle), np.sin(angle)])
    y, x = np.indices((41, 41))-20
    u = x*normal[0]+y*normal[1]
    axis = np.array([1., 0.]) if case == "mismatch" else normal
    truth = amplitude*WAVE
    rng = np.random.default_rng(seed) if seed is not None else None
    noise = np.zeros_like(u)
    measured = np.full(len(truth), np.nan)
    failures = Counter()
    for i, d in enumerate(truth):
        step = ndtr((u-d)/(3 if case == "blur" else 1))
        frame = 40+120*step
        if case == "secondary":
            frame += 24*ndtr(u-6)
        elif case == "competition":
            frame = 40+80*step+80*ndtr(u-10)
        elif case == "shadow":
            frame -= (18+12*WAVE[i])*np.exp(-.5*((u-4)/2)**2)
        elif case == "contrast":
            frame += 36*WAVE[i]*step*np.exp(-.5*((u-2)/3)**2)
        elif case == "correlated":
            innovation = gaussian_filter(rng.normal(size=u.shape), 1)
            noise = .8*noise+.6*innovation*8
            frame += noise
        edge = locate(np.rint(frame).clip(0, 255).astype(np.uint8), axis, 1)
        if edge.valid:
            measured[i] = edge.position-axis @ [20, 20]
        else:
            failures[edge.reason] += 1
    metrics = edge_metrics(measured, truth)
    if case == "competition":
        metrics["passed"] = failures.total() == len(truth)
    return dict(case=case, peak_px=amplitude, seed=seed, valid=len(truth)-failures.total(),
                rejected=dict(failures), **metrics)


def edges():
    for amplitude in (.2, .7):
        for case in ("clean", "secondary", "shadow", "contrast", "blur", "rotated",
                     "mismatch", "competition"):
            yield edge_trial(case, amplitude)
        for seed in (0, 7, 19):
            yield edge_trial("correlated", amplitude, seed)
    yield edge_trial("shadow", 0)


def tone_row(case, signal, *, seed=None, expected=None, spacing=None, phase=None):
    s = spectrum(signal, 120)
    peak = dominant(s, 30)
    window = .5-.5*np.cos(2*np.pi*np.arange(240)/240)
    energy = np.sum(((signal-signal.mean())*window)**2)/np.sum(window**2)
    error = abs(s.psd.sum()*s.df/energy-1)
    passed = error <= 1e-5
    if expected is not None:
        passed = (passed and peak is not None and abs(peak.frequency-expected) <= .25
                  and abs(s.amplitude[peak.k]-1) <= 1e-6)
    return dict(case=case, seed=seed, spacing_bins=spacing, phase_rad=phase,
                expected_hz=expected, peak_hz=peak.frequency if peak else None,
                offset_bins=(peak.interpolated-peak.frequency)/s.df if peak else None,
                amplitude=s.amplitude[peak.k] if peak else None,
                band_rms=peak.rms_band if peak else None, energy_error=error, passed=passed)


def tones():
    def sine(f, phase=0):
        return np.sin(2*np.pi*f*TIME+phase)

    yield tone_row("separated", WAVE+.6*sine(13), expected=5)
    yield tone_row("harmonic", .4*WAVE+sine(10), expected=10)
    yield tone_row("weak", .02*WAVE+.7*sine(10)+sine(15), expected=15)
    for spacing in (1, 2):
        for phase in (0., np.pi):
            yield tone_row("close", WAVE+.9*sine(5+spacing/2, phase),
                           spacing=spacing, phase=phase)
    for seed in range(10):
        noise = np.random.default_rng(seed).normal(size=TIME.shape)
        noise *= _rms(WAVE)*10**(15/20)/_rms(noise)
        yield tone_row("low_snr", WAVE+noise, seed=seed)
        yield tone_row("noise", noise, seed=seed)


def run(output):
    from .cp08b_numeric import precision, spatial

    output.mkdir(parents=True)
    cv2.setNumThreads(1)
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        for name, cases in (("edges", edges()), ("tones", tones()),
                            ("precision", precision()), ("spatial", spatial(monitor))):
            rows = []
            for row in cases:
                rows.append(row)
                monitor.record(name)
            _save_rows(output/f"{name}.csv", rows)
            monitor.record(name, True)
            print(name, Counter(str(r["passed"]) for r in rows), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
