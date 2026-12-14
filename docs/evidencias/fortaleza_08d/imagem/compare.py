"""CP08D image diagnostics. Use the sealed intervals, never impute or compensate."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
from scipy.signal.windows import hann

from src.acquisition import Monitor
from src.experiment import _inputs, _save_rows, interval_timing, read_sealed
from src.ingest import sha256
from src.measurement import locate, _profiles
from src.spectral import band_rms, dominant, matches_file_band, spectrum
from src.video import write_json
from ...fortaleza_08c.preflight import CP02, channels, records
from . import auxiliary as aux
from . import readback as rb

HERE = Path(__file__).parent
require = rb.require


def summarize(x, timing, k, ref=None):
    """C3 on a complete series only. Phase relative to the start of this interval."""
    x = np.asarray(x, dtype=float)
    require(timing["eligible"] and len(x) == timing["n"], "C1")
    lost = int((~np.isfinite(x)).sum())
    out = dict(lost=lost, rms=None, peak_k=None, peak_band=None, band=None,
               amplitude=None, phase_rad=None, centered_rmse=None, delta_band=None)
    if lost:
        return out
    s = spectrum(x, timing["fps"])
    upper = timing["upper_file_hz"]
    require(matches_file_band(s, len(x), s.fs, k, upper), "Banda inválida")
    peak = dominant(s, upper)
    z = np.fft.rfft((x-x.mean())*hann(s.n, sym=False))[k]
    out.update(rms=s.rms, peak_k=peak.k if peak else None,
               peak_band=peak.rms_band if peak else None, band=band_rms(s, k),
               amplitude=s.amplitude[k], phase_rad=np.angle(z) if abs(z) > 0 else None)
    if ref is not None and np.isfinite(ref).all():
        diff = spectrum(x-ref, s.fs)
        out.update(centered_rmse=diff.rms, delta_band=band_rms(diff, k))
    return out


def positions(frames, normal, sign, box):
    es = [locate(frame, normal, sign, box[:2]) for frame in frames]
    return np.array([e.position for e in es], float), es


def injection(frames, d, box, normal, sign):
    w, h = box[2:]
    for frame, shift in zip(frames, d, strict=True):
        transform = np.column_stack((np.eye(2), normal*shift))
        yield cv2.warpAffine(frame, transform, (w, h), flags=cv2.INTER_LANCZOS4,
                             borderMode=cv2.BORDER_REPLICATE)


def transfer(tables, case, frames, box, normal, sign, original):
    d = .2*np.sin(2*np.pi*np.arange(len(frames))/12)
    for frozen in (False, True):
        raw = np.broadcast_to(frames[0], frames.shape) if frozen else frames
        ref = original[0] if frozen else original
        moved, _ = positions(injection(raw, d, box, normal, sign), normal, sign, box)
        tables["transfer"].append(dict(**case, frozen=frozen, **aux.grade(moved-ref, d)))


def finite_median(values):
    y = np.asarray(values, dtype=float)
    return np.median(y[np.isfinite(y)]) if np.isfinite(y).any() else None


def compare_edges(tables, case, regions, tracks, timing, expected, measured, monitor):
    clip, n, k, stop = (case[f] for f in ("clip", "n", "k", "stop"))
    role = "A" if clip in rb.RULERS else "S"
    for key, (box, normal, sign, raw) in regions.items():
        frames = raw[stop-n:stop]
        all_values, all_edges = measured[key]
        main, edges = all_values[-n:], all_edges[-n:]
        if key in expected:
            np.testing.assert_array_equal(main, expected[key])
        else:
            old = expected["fan"][clip, key, n]
            require(int(old["lost"]) == np.isnan(main).sum(), "Perdas CP06")
            if not int(old["lost"]):
                met = summarize(main, timing, k)
                np.testing.assert_allclose([met["peak_k"], met["rms"], met["peak_band"]],
                                           [float(old[f]) for f in ("k", "rms", "peak_band_rms")],
                                           rtol=0, atol=1e-12)
        meta = dict(**case, channel=key)
        shifted = np.array([float(r[key+"_shift"] or "nan") for r in tracks])
        samples = np.array([_profiles(a.astype(float), normal)[0] for a in frames])
        zncc = aux.register(samples.mean(axis=2), sign, 8 if clip in rb.RULERS and key == "A" else 4)
        for name, values in (("C2", main), ("tangent", shifted), ("ZNCC", zncc[:, 0])):
            tables["edges"].append(dict(**meta, method=name, **summarize(values, timing, k, main)))
        for side, plateau in (("first", samples[:, :3]), ("last", samples[:, -3:])):
            light = plateau.mean(axis=(1, 2))
            stats = summarize(light, timing, k)
            tables["light"].append(dict(**meta, side=side, mean_gray=light.mean(),
                                        rms_gray=stats["rms"], band_gray=stats["band"],
                                        phase_rad=stats["phase_rad"],
                                        spatial_sd_median=np.median(plateau.std(axis=(1, 2))),
                                        width_median_px=finite_median([e.width_10_90 for e in edges]),
                                        width_count=sum(e.width_10_90 is not None for e in edges)))
        if key == role and n == 480:
            transfer(tables, meta, frames, box, normal, sign, main)
        monitor.record(clip+"_"+key, True)


def center(box):
    return np.array(box[:2])+(np.array(box[2:])-1)/2


def compare_points(tables, case, regions, tracks, timing):
    clip, k = case["clip"], case["k"]
    ruler = clip in rb.RULERS
    box, normal = regions["A" if ruler else "S"][:2]
    boxes = rb.POINTS[clip[0]]
    vectors = {}
    for label in boxes:
        v = np.array([[float(r[label+"_"+axis]) for axis in "xy"] for r in tracks])
        vectors[label] = v
        for axis, series in (("x", v[:, 0]), ("y", v[:, 1]), ("normal", v @ normal)):
            tables["points"].append(dict(**case, region=label, axis=axis,
                                         min_points=min(int(r[label+"_valid"]) for r in tracks),
                                         **summarize(series, timing, k)))
    refs = [key for key in boxes if key not in ("ponta", "etiqueta")]
    centers = [center(boxes[key]) for key in refs]
    motion = np.stack([vectors[key] for key in refs], axis=1)
    model = np.array([aux.similarity(centers, v, center(box)) for v in motion])
    predicted = summarize(model[:, :2] @ normal, timing, k)
    spread = []
    for v in motion:
        good = v[np.isfinite(v).all(axis=1)]
        if len(good) >= 2:
            spread.append(np.linalg.norm(good[:, None]-good, axis=2).max())
    tables["common"].append(dict(
        **case, references=len(refs), pairs_available_frames=len(spread),
        divergence_max_px=max(spread, default=None), lost=predicted["lost"],
        predicted_amplitude_px=predicted["amplitude"], predicted_band_px=predicted["band"],
        predicted_phase_rad=predicted["phase_rad"],
        rotation_abs_max_rad=None if predicted["lost"] else abs(model[:, 2]).max(),
        scale_change_abs_max=None if predicted["lost"] else abs(model[:, 3]).max(),
        translation_median_max_px=finite_median(model[:, 4]),
        similarity_median_max_px=finite_median(model[:, 5])))


def run(readback, out):
    out.mkdir(parents=True)
    cv2.setNumThreads(1)
    tables = defaultdict(list)
    with (out/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        fan = rb.prerequisites(HERE)
        anchor = json.loads((HERE.parent/"sinais/audit.json").read_text(encoding="utf8"))
        cp2 = read_sealed(CP02/"CP02.json", anchor["cp02"])
        audit = json.loads((readback/"readback.json").read_text(encoding="utf8"))
        require(audit["cp01"] == cp2["cp01"] == anchor["cp01"] == rb.SEAL and
                audit["source_sha256"] == sha256(Path(rb.__file__)) and
                audit["inventory_sha256"] == sha256(readback/"inventory.csv") and
                rb.rows(readback/"memory.csv")[-1]["id"] == "end", "Releitura sem vínculo")
        tags = {clip+"_"+name for clip in rb.STUDY for name in rb.STUDY[clip]}
        require(set(audit["windows"]) == tags, "Janelas incompletas")
        for folder, info, plan, pts, _ in _inputs(rb.REF, rb.CP, rb.SEAL, rb.STUDY):
            clip = info["id"]
            for name in rb.STUDY[clip]:
                tag = clip+"_"+name
                start, stop = plan["windows"][name][:2]
                saved = audit["windows"][tag]
                path = readback/(tag+".csv")
                require((start, stop, 480) == (saved["start"], saved["stop"], saved["frames"])
                        and saved["tracks_sha256"] == sha256(path), "Trajetórias divergentes")
                tracks = rb.validate_tracks(path, clip, start, stop, pts)
                regions = rb.edges(folder, info, plan, start, stop, fan)
                measured = {key: positions(raw[start:stop], normal, sign, box)
                            for key, (box, normal, sign, raw) in regions.items()}
                for n in ((480,) if tag == "R7273_central" else (480, 240)):
                    label = name if n == 480 else "cauda"
                    timing = interval_timing(pts, stop-n, stop, info["duplicates"])["30"]
                    if clip in rb.RULERS:
                        k = n//12
                        data = records(cp2["files"], clip, label, pts, stop-n, stop)
                        expected = dict(zip("AF", channels(data)[:2]))
                    else:
                        k = int(fan[clip, "S", n]["k"])
                        expected = {"fan": fan}
                    case = dict(clip=clip, window=label, start=stop-n, stop=stop, n=n,
                                k=k, file_hz=timing["fps"]*k/n)
                    compare_edges(tables, case, regions, tracks[-n:], timing, expected, measured, monitor)
                    compare_points(tables, case, regions, tracks[-n:], timing)
                    monitor.record(clip+"_"+label, True)
                print(tag, "ok", flush=True)
        counts = {k: len(v) for k, v in tables.items()}
        require(counts == dict(edges=102, light=68, transfer=14, points=147, common=13),
                "Matriz incompleta")
        for name, data in tables.items():
            _save_rows(out/(name+".csv"), data)
        monitor.record("end", True)
    write_json(out/"summary.json", dict(
        cp01=rb.SEAL, cp02=anchor["cp02"], cp06=anchor["cp06"],
        readback_sha256=sha256(readback/"readback.json"), source_sha256=sha256(Path(__file__)),
        rows=counts, tables={name: sha256(out/(name+".csv")) for name in tables},
        physical_scale=None, floor_transfer=None, compensated=False, field_evm=False))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
