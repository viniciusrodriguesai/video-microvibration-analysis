"""Compare sequential EVM calculations on the same CP04 input, excluding codecs."""
import argparse
from hashlib import sha256
from pathlib import Path
from time import perf_counter, process_time

import cv2

from . import evm
from .acquisition import Monitor, memory
from .evm_validation import BAND, CASES, FPS, GAINS, WEIGHTS, render
from .experiment import _save_rows


def independent(video, progress):
    for alpha in GAINS:
        timing = {}
        yield alpha, evm.amplify(video, FPS, BAND, alpha, weights=WEIGHTS,
                                 progress=progress, timings=timing), timing


def benchmark(output, mode):
    output.mkdir(parents=True)
    rows = []
    with (output/"memory.csv").open("x", newline="") as fp:
        monitor = Monitor(fp)
        free, rss, _, _ = memory()
        evm.check_capacity((960, 9, 128), len(WEIGHTS), 0, initial=monitor.initial,
                           available=free, rss=rss)
        video, _ = render(CASES[0])
        for trial in range(4):
            wall, cpu = perf_counter(), process_time()
            digest = sha256()
            totals = dict(pyramid_s=0., fft_s=0., reconstruction_s=0.)
            results = (independent(video, monitor.record) if mode == "independent" else
                       evm.amplify_many(video, FPS, BAND, GAINS, weights=WEIGHTS,
                                        progress=monitor.record))
            for alpha, image, timing in results:
                digest.update(memoryview(image))
                for k in totals:
                    totals[k] += timing.get(k, 0.)
                del image
            elapsed, cpu_s = perf_counter()-wall, process_time()-cpu
            monitor.record(str(trial), True)
            _, _, peak, private = memory()
            rows.append(dict(mode=mode, trial=trial, elapsed_s=elapsed, cpu_s=cpu_s,
                             **totals, peak_MiB=peak, private_MiB=private,
                             sha256=digest.hexdigest()))
    _save_rows(output/"trials.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("mode", choices=("independent", "shared"))
    cv2.setNumThreads(1)
    benchmark(**vars(parser.parse_args()))
