"""Bounded CP08B timing pilot. Compare current calls and a separate numerical oracle."""
import argparse
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import perf_counter

import cv2
import numpy as np

from . import evm
from .acquisition import Monitor, memory
from .cp08b_numeric import BAND, FPS, reference
from .experiment import _save_rows
from .video import write_json

GAINS = (0, 5, 10)
MODES = ("single", "shared")
CASES = (("even", (120, 32, 48), (1., 1., 1.), 0),
         ("odd", (181, 63, 81), (0., .5, 1.), 60))


def summarize(rows):
    """Trial zero supplies the oracle comparison. Every trial includes a digest."""
    expected = {(mode, i) for mode in MODES for i in range(6)}
    if len(rows) != len(expected) or {(r["mode"], r["trial"]) for r in rows} != expected:
        return dict(passed=False)
    passed = (len({r["digest"] for r in rows}) == 1
              and all(r["max_error"] <= 1e-5 for r in rows if not r["trial"]))
    result = {}
    for mode in MODES:
        trials = {r["trial"]: r for r in rows if r["mode"] == mode}
        times = [trials[i]["elapsed_s"] for i in range(1, 6)]
        center = median(times)
        growth = trials[3]["private_mib"]-trials[1]["private_mib"]
        passed = passed and growth <= 32
        result[mode] = dict(median_s=center, mad_s=median(abs(t-center) for t in times),
                            min_s=min(times), max_s=max(times), private_growth_mib=growth)
    return dict(**result, passed=bool(passed))


def trial(video, weights, pad, mode, number, monitor, correction):
    digest = sha256()
    options = dict(weights=weights, pad=pad, progress=monitor.record)
    error = 0. if number == 0 else None
    begin = perf_counter()
    if mode == "shared":
        outputs = evm.amplify_many(video, FPS, BAND, GAINS, **options)
    else:
        outputs = ((a, evm.amplify(video, FPS, BAND, a, **options), {}) for a in GAINS)
    for expected, (alpha, image, _) in zip(GAINS, outputs, strict=True):
        if alpha != expected or image.shape != video.shape or image.dtype != np.float32:
            raise ValueError("Output contract violated")
        digest.update(memoryview(image))
        if number == 0:
            error = max(error, float(np.max(np.abs(image-(video+alpha*correction)))))
        del image
    elapsed = perf_counter()-begin
    monitor.record(mode, True)
    free, rss, peak, private = memory()
    return dict(mode=mode, trial=number, elapsed_s=elapsed, free_mib=free, rss_mib=rss,
                peak_mib=peak, private_mib=private, digest=digest.hexdigest(), max_error=error)


def pilot(output):
    output.mkdir(parents=True)
    cv2.setNumThreads(1)
    results = {}
    rows = []
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        for name, shape, weights, pad in CASES:
            free, rss, _, _ = memory()
            cap = evm.check_capacity(shape, len(weights), pad, initial=monitor.initial,
                                     available=free, rss=rss, reserve=96)
            video = np.random.default_rng(19).random(shape, dtype=np.float32)
            correction = reference(video, weights, pad)
            monitor.record("reference", True)
            case_rows = []
            for i in range(6):
                for mode in (MODES[::-1] if i % 2 else MODES):
                    row = trial(video, weights, pad, mode, i, monitor, correction)
                    case_rows.append(dict(case=name, **row))
            rows.extend(case_rows)
            results[name] = dict(shape=shape, weights=weights, pad=pad, cap_mib=cap,
                                 work_mib=evm.work_bytes(shape, len(weights), pad)/2**20,
                                 **summarize(case_rows))
            del video, correction
    _save_rows(output/"trials.csv", rows)
    write_json(output/"summary.json", results)
    return all(case["passed"] for case in results.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    raise SystemExit(0 if pilot(parser.parse_args().output) else 1)
