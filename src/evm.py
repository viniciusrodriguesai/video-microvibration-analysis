"""Linear Eulerian magnification of normalized luminance crops."""

from math import isfinite, prod
from operator import index
from time import perf_counter

import cv2
import numpy as np

from .acquisition import Monitor, budget_check, memory
from .ingest import crop
from .pyramid import laplacian, shapes, upsample
from .temporal import Band, bandpass, plan
from .video import open_video, positive_metadata, write_json


DEFAULT_WEIGHTS = (0., .5, 1.)
DEFAULT_BATCH = 512


def configuration(shape, fps, band, alpha, weights, pad, batch):
    if (not isfinite(alpha) or not 0 <= alpha <= np.finfo(np.float32).max or not weights
            or not all(isfinite(w) and 0 <= w <= 1 for w in weights)):
        raise ValueError("Ganho adicional ou pesos espaciais inválidos")
    n, height, width = shape
    dimensions = shapes((height, width), len(weights))
    plan(n, fps, band, pad, batch)
    return dimensions


def work_bytes(shape, depth, pad, batch=DEFAULT_BATCH):
    """Conservative float32 working allocation, excluding process and video backends."""
    # Convert fixed-width integer dimensions before multiplying byte counts.
    n, h, w = map(index, shape)
    pad, batch = index(pad), index(batch)
    if not 0 <= pad < n or batch < 1:
        raise ValueError("Margem temporal ou lote inválido")
    sizes = shapes((h, w), depth)
    pyramid = sum(n*prod(size)*4 for size in sizes)
    samples = n+2*pad
    fft = min(batch, h*w)*(samples*4*3 + (samples//2+1)*8*2)
    return pyramid + 3*n*h*w*4 + fft


def check_capacity(shape, depth, pad, *, initial, available, rss, reserve=32):
    """Budget in MiB, with extra headroom for the decoder or encoder."""
    budget_check(initial, available, rss)
    if not isfinite(reserve) or reserve < 0:
        raise ValueError("Reserva de memória inválida")
    additional = work_bytes(shape, depth, pad)/2**20 + reserve
    return budget_check(initial, available-additional, rss+additional)


def spatial_halo(depth):
    """Bound the analysis plus synthesis support of a five-tap pyramid."""
    return 4*(2**depth-1)


def amplify(video, fps, band, alpha, *, weights=DEFAULT_WEIGHTS, pad=0,
            batch=DEFAULT_BATCH, progress=None, timings=None):
    """Reconstruct the weighted bandpass correction, then add it to the original."""
    _, image, stats = next(amplify_many(video, fps, band, (alpha,), weights=weights,
                                        pad=pad, batch=batch, progress=progress))
    if timings is not None:
        timings.update(stats)
    return image


def amplify_many(video, fps, band, gains, *, weights=DEFAULT_WEIGHTS, pad=0,
                 batch=DEFAULT_BATCH, progress=None):
    """Yield one independent stack at a time. Charge setup to the first active gain."""
    if np.ma.is_masked(video) or video.ndim != 3 or video.dtype != np.float32:
        raise ValueError("EVM requer pilha luminosa float32 de forma (tempo, altura, largura)")
    weights = tuple(weights)
    gains = tuple(gains)
    if not gains:
        raise ValueError("Lista de ganhos vazia")
    for alpha in gains:
        dimensions = configuration(video.shape, fps, band, alpha, weights, pad, batch)
    for frame in video:
        if not (0 <= frame.min() and frame.max() <= 1):
            raise ValueError("Luminância inválida ou fora de [0, 1]")
        if progress:
            progress("input")
    active = {i: weight for i, weight in enumerate(weights) if weight}
    remaining = sum(bool(a) for a in gains)
    details = None
    for alpha in gains:
        if not alpha or not active:
            yield alpha, video.copy(), {}
            continue
        timing = dict(pyramid_s=0., fft_s=0.)
        if details is None:
            details = _filtered_details(video, dimensions, active, fps, band, pad,
                                        batch, progress, timing)
        remaining -= 1
        begin = perf_counter()
        image = _synthesize(video, dimensions, active, details, alpha, remaining, progress)
        timing["reconstruction_s"] = perf_counter()-begin
        yield alpha, image, timing
        del image


def _filtered_details(video, dimensions, active, fps, band, pad, batch, progress, timing):
    begin = perf_counter()
    details = {i: np.empty((len(video), *dimensions[i]), np.float32) for i in active}
    for t, frame in enumerate(video):
        pyramid = laplacian(frame, max(active)+1)
        for i, level in details.items():
            level[t] = pyramid[i]
        if progress:
            progress("pyramid")
    timing["pyramid_s"] = perf_counter()-begin
    begin = perf_counter()
    for i in reversed(active):
        details[i] = bandpass(details.pop(i), fps, band, pad=pad, batch=batch, progress=progress)
    timing["fft_s"] = perf_counter()-begin
    return details


def _synthesize(video, dimensions, active, details, alpha, remaining, progress):
    # Keep float32 multiplication before upsampling. On the final use the
    # filtered level itself can serve as the reconstruction buffer.
    expanded = None
    for i in range(max(active), -1, -1):
        delta = None
        if i in details:
            scale = np.float32(alpha*active[i])
            if remaining:
                delta = details[i]*scale
            else:
                delta = details.pop(i)
                delta *= scale
        if expanded is not None:
            if delta is None:
                delta = np.empty((len(video), *dimensions[i]), np.float32)
            for t, frame in enumerate(expanded):
                up = upsample(frame, dimensions[i])
                if i in active:
                    delta[t] += up
                else:
                    delta[t] = up
                if progress:
                    progress("reconstruction")
        expanded = delta
    for base, correction in zip(video, expanded):
        correction += base
        if not np.isfinite(correction).all():
            raise ValueError("Ganho produziu luminância não finita")
        if progress:
            progress("reconstruction")
    return expanded


def linearity(displacement, alpha, wavelength):
    """Wu's approximate bound for a known sinusoidal spatial component."""
    d = np.asarray(displacement)
    if (np.ma.is_masked(displacement) or not d.size or d.dtype.kind not in "iuf"
            or not np.isfinite(d).all()
            or not (isfinite(alpha) and alpha >= 0 and isfinite(wavelength) and wavelength > 0)):
        raise ValueError("Excursão, ganho ou comprimento de onda inválido")
    # Take the absolute value after conversion, including the signed integer minimum.
    peak = float(np.max(np.abs(d.astype(np.float64, copy=False))))
    return peak < wavelength/(8*(1+alpha))


def clipping(video):
    """Count out-of-range pixels before any saturation or quantization."""
    if (np.ma.is_masked(video) or video.ndim != 3 or not video.size
            or video.dtype.kind not in "iuf"):
        raise ValueError("Pilha de luminância inválida")
    below = above = 0
    minimum, maximum = np.inf, -np.inf
    for frame in video:
        lo, hi = float(frame.min()), float(frame.max())
        if not (isfinite(lo) and isfinite(hi)):
            raise ValueError("Luminância não finita na saída")
        minimum, maximum = min(minimum, lo), max(maximum, hi)
        below += int(np.count_nonzero(frame < 0))
        above += int(np.count_nonzero(frame > 1))
    return dict(below=below, above=above, total=video.size, fraction=(below+above)/video.size,
                minimum=minimum, maximum=maximum)


def _pixels(frame, bottom, right):
    pixels = np.rint(255*np.clip(frame, 0, 1)).astype(np.uint8)
    return np.pad(pixels, ((0, bottom), (0, right)), mode="edge") if bottom or right else pixels


def export(path, video, fps, *, progress=None):
    """Write and verify a lossless FFV1 grayscale AVI of one luminance crop."""
    if path.suffix.lower() != ".avi" or not (isfinite(fps) and fps > 0):
        raise ValueError("A exportação FFV1 requer AVI e cadência válida")
    diagnostics = clipping(video)
    n, h, w = video.shape
    bottom, right = h % 2, w % 2
    size = (w+right, h+bottom)
    begin = perf_counter()
    with path.open("xb"):
        pass
    try:
        writer = cv2.VideoWriter(str(path), cv2.CAP_FFMPEG, cv2.VideoWriter_fourcc(*"FFV1"),
                                 fps, size, False)
        try:
            if not writer.isOpened():
                raise OSError("Não foi possível abrir o codec FFV1")
            for frame in video:
                writer.write(_pixels(frame, bottom, right))
                if progress:
                    progress("encode")
        finally:
            writer.release()
        write_s = perf_counter()-begin
        begin = perf_counter()
        with open_video(path, sequential=True) as capture:
            encoded_fps = capture.get(cv2.CAP_PROP_FPS)
            if (not isfinite(encoded_fps) or encoded_fps <= 0
                    or abs(n/encoded_fps - n/fps) > 1/fps):
                raise OSError("Cadência divergente na releitura")
            for i, frame in enumerate(video):
                ok, decoded = capture.read()
                if (not ok or decoded.shape[:2][::-1] != size
                        or not np.array_equal(decoded, _pixels(frame, bottom, right)[..., None]
                                              .repeat(3, axis=2))):
                    raise OSError(f"Quadro FFV1 divergente na releitura: {i}")
                if progress:
                    progress("decode_check")
            if capture.read()[0]:
                raise OSError("Quadros excedentes na releitura")
    except BaseException:
        path.unlink()
        raise
    return dict(source_size=[w, h], encoded_size=list(size), frames=n, file_fps=encoded_fps,
                codec="FFV1", clipping=diagnostics, write_s=write_s, reread_s=perf_counter()-begin)


def _read_crop(path, roi, context, band, gains, weights, pad, monitor):
    begin = perf_counter()
    start, stop = context
    x, y, width, height = roi
    with open_video(path, sequential=True) as capture:
        fps = positive_metadata(capture.get(cv2.CAP_PROP_FPS))
        length = capture.get(cv2.CAP_PROP_FRAME_COUNT)
        frame_w, frame_h = (capture.get(prop) for prop in
                            (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT))
        if (fps is None or not 0 <= start < stop <= length
                or not (width > 0 and height > 0 and 0 <= x <= frame_w-width
                        and 0 <= y <= frame_h-height)):
            raise ValueError("Metadados, recorte ou intervalo inválidos")
        shape = (stop-start, height, width)
        free, rss, _, _ = memory()
        check_capacity(shape, len(weights), pad, initial=monitor.initial, available=free, rss=rss)
        for alpha in gains:
            configuration(shape, fps, band, alpha, weights, pad, DEFAULT_BATCH)
        stack = np.empty(shape, np.float32)
        timestamps = np.empty(shape[0], np.float64)
        for i in range(start):
            if not capture.grab():
                raise ValueError(f"Falha na leitura do prefixo no quadro {i}")
            monitor.record("skip")
        for i in range(stop-start):
            ok, frame = capture.read()
            if not ok or frame.shape[:2] != (frame_h, frame_w):
                raise ValueError(f"Quadro ausente ou inválido: {i+start}")
            timestamps[i] = capture.get(cv2.CAP_PROP_POS_MSEC)/1000
            stack[i] = cv2.cvtColor(crop(frame, roi), cv2.COLOR_BGR2GRAY)
            stack[i] /= 255
            monitor.record("read")
        grid = np.arange(len(timestamps))/fps
        jitter = float(np.max(np.abs(timestamps-timestamps[0]-grid)))
        if (not np.isfinite(timestamps).all() or np.any(np.diff(timestamps) <= 0)
                or 2*np.pi*(band.high+band.transition)*jitter > .1):
            raise ValueError("PTS incompatíveis com a grade temporal do arquivo")
    return stack, fps, jitter, perf_counter()-begin


def run_video(source, output, roi, context, keep, band, gains, weights, pad, trim=0):
    """Read an explicit bounded crop once and write one gain at a time."""
    if (not context[0] <= keep[0] < keep[1] <= context[1] or trim < 0
            or min(roi[2:]) <= 2*trim or not gains or len(set(gains)) != len(gains)):
        raise ValueError("Intervalo útil, margem espacial ou lista de ganhos inválidos")
    cv2.setNumThreads(1)
    output.mkdir(parents=True)
    runs = []
    with (output/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        stack, fps, jitter, read_s = _read_crop(source, roi, context, band, gains, weights, pad, monitor)
        monitor.record("read_complete", True)
        useful = slice(keep[0]-context[0], keep[1]-context[0])
        rows = slice(trim, roi[3]-trim)
        cols = slice(trim, roi[2]-trim)
        results = amplify_many(stack, fps, band, gains, weights=weights, pad=pad,
                               progress=monitor.record)
        for alpha, video, timings in results:
            name = f"gain_{len(runs):02d}.avi"
            monitor.record("amplified", True)
            encoded = export(output/name, video[useful, rows, cols], fps, progress=monitor.record)
            levels = [alpha*w for w in weights]
            runs.append(dict(file=name, alpha=alpha, alpha_levels=levels,
                             amplification_enabled=any(levels), ideal_nominal_total=1+alpha,
                             ideal_plateau_levels=[1+level for level in levels], residual_gain=1,
                             measured_gain=None, **encoded, **timings))
            del video
        monitor.record("end", True)
    write_json(output/"evm.json", dict(mode="exploratory", quantitative_validation="not_performed",
                                      frequency_unit="file_hz", alpha_role="configured_additional_gain",
                                      roi=roi, frames_context=context, frames_kept=keep,
                                      trim=trim, halo_bound=spatial_halo(len(weights)), file_fps=fps,
                                      maximum_timestamp_error_s=jitter, band=vars(band),
                                      reflection_frames=pad, weights=weights, read_s=read_s, runs=runs))
