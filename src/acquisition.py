"""Read-only local acquisition. Cache only diagnostic uint8 patches and three frames."""
import csv
import ctypes
import json
import math
import re
import shutil
import time
from contextlib import ExitStack

import cv2
import numpy as np

from .ingest import cadence, crop, sha256, unique_sources, verify_source
from .video import save_png, timed_frames, write_json


def budget_check(initial, available, peak):
    if not all(math.isfinite(x) and x >= 0 for x in (initial, available, peak)):
        raise MemoryError("Leitura de memória inválida ou capacidade insuficiente")
    cap = min(768, .45 * initial)
    if available < 512 or peak > cap:
        raise MemoryError("Orçamento de memória excedido")
    return cap


def memory():
    """Windows x64 MEMORYSTATUSEX and PROCESS_MEMORY_COUNTERS_EX, in MiB."""
    if ctypes.sizeof(ctypes.c_void_p) != 8 or not hasattr(ctypes, "windll"):
        raise OSError("Telemetria requer Windows x64")
    system = (ctypes.c_uint64 * 8)(64)
    process = (ctypes.c_uint64 * 10)(80)
    if not (ctypes.windll.kernel32.GlobalMemoryStatusEx(system)
            and ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), process, 80)):
        raise ctypes.WinError()
    return [x / 2**20 for x in (system[2], process[2], process[1], process[9])]


class Monitor:
    def __init__(self, stream):
        self.start = time.perf_counter()
        self.last = -1
        self.initial = memory()[0]
        self.log = csv.writer(stream)
        self.log.writerow(["id", "elapsed_s", "free_MiB", "rss_MiB", "peak_MiB", "private_MiB", "cap_MiB"])
        self.record("start", True)

    def record(self, ident, force=False):
        now = time.perf_counter() - self.start
        if force or now - self.last >= .25:
            free, rss, peak, private = memory()
            self.log.writerow([ident, now, free, rss, peak, private, min(768, .45*self.initial)])
            budget_check(self.initial, free, peak)
            self.last = now


def collect(path, dest, ident, pts, size, boxes, monitor=None):
    start = time.perf_counter()
    dest.mkdir(parents=True)
    if not boxes or any(not re.fullmatch("[a-z][a-z0-9_]*", k) for k in boxes):
        raise ValueError("Nome de recorte inválido")
    digest = sha256(path)
    samples = sorted({0, len(pts)//2, len(pts)-1})
    report = dict(id=ident, sha256=digest, frames=len(pts), size=size, boxes=boxes,
                  samples=samples, duplicates=[], fps_capture=None,
                  fps_playback=None, physical_duration_s=None, edited=None)
    previous = None
    with ExitStack() as stack:
        files = {k: stack.enter_context((dest / f"{k}.bin").open("xb")) for k in boxes}
        log = csv.writer(stack.enter_context((dest / "frames.csv").open("x", newline="")))
        log.writerow(["index", "pts2400", "file_s", "duplicate", "mad_sample"])
        for i, frame, duplicate in timed_frames(path, pts, size, report):
            if monitor:
                monitor.record(ident)
            if duplicate:
                report["duplicates"].append(i)
            if i in samples:
                save_png(dest / f"{i}.png", frame)
            # Sparse whole-scene changes for reviewing possible cuts or near repeats.
            sample = frame[::16, ::16].copy()
            mad = None if previous is None else float(cv2.absdiff(sample, previous).mean())
            log.writerow([i, pts[i], (pts[i]-pts[0])/2400, int(duplicate), mad])
            previous = sample
            for name, box in boxes.items():
                files[name].write(cv2.cvtColor(crop(frame, box), cv2.COLOR_BGR2GRAY).tobytes())
    if sha256(path) != digest:
        raise ValueError("Original alterado durante a leitura")
    report.update(elapsed_s=time.perf_counter()-start, bytes=path.stat().st_size,
                  duration_file_estimate_s=len(pts)/report["fps_file"])
    report["files"] = {p.name: sha256(p) for p in dest.iterdir()}
    if monitor:
        monitor.record(ident, True)
    write_json(dest / "complete.json", report)
    return report


def verify_pts(row, pts):
    timing = cadence(pts, 30)
    if (row["base_tempo"] != "1/2400" or len(pts) != int(row["n_pts"])
            or (pts[0], pts[-1]) != (int(row["pts_inicial"]), int(row["pts_final"]))
            or "fps" not in timing or int(row["fps_nominal"]) != round(timing["fps"])
            or not math.isclose(timing["fps"], float(row["fps_arquivo_extremos"]), abs_tol=1e-6, rel_tol=0)
            or not math.isclose(timing["max_ms"], float(row["residuo_max_ms"]), abs_tol=1e-6, rel_tol=0)
            or min(np.diff(pts)) != int(row["delta_min"]) or max(np.diff(pts)) != int(row["delta_max"])):
        raise ValueError("PTS inconsistentes com a referência")
    return timing


def reference(raw, ref, boxes, fingerprint):
    manifest = ref / "manifesto.csv"
    if sha256(manifest) != fingerprint.lower():
        raise ValueError("Manifesto divergente")
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    unique_sources(rows)
    if set(boxes) != {r["id"] for r in rows}:
        raise ValueError("IDs diferentes da configuração")
    entries = {}
    for row in rows:
        ident = row["id"]
        path = (raw / row["subpasta"] / row["arquivo"]).resolve()
        if not path.is_relative_to(raw.resolve()):
            raise ValueError("Origem fora da raiz")
        verify_source(path, row)
        if not (ref / row["evidencia"]).is_file():
            raise ValueError("Evidência ausente")
        pts = list(map(int, (ref / row["pts"]).read_text(encoding="utf-8-sig").splitlines()))
        verify_pts(row, pts)
        entries[ident] = path, row, pts
    return entries


def reusable(trials, ident, digest, pts, boxes):
    for trial in trials:
        dest = trial / ident
        if not (dest / "complete.json").is_file():
            continue
        report = check_seal(dest, ident, digest)
        with (dest / "frames.csv").open(newline="") as stream:
            actual = [int(row["pts2400"]) for row in csv.DictReader(stream)]
        if report["boxes"] != boxes or actual != pts or report["frames"] != len(pts):
            raise ValueError(f"Parâmetros de retomada divergentes: {ident}")
        return dest
    return None


def acquire(raw, ref, config, output, trials=()):
    output.mkdir(parents=True)
    settings = json.loads(config.read_text(encoding="utf-8"))
    boxes = settings["boxes"]
    with (output / "memory.csv").open("x", newline="") as log:
        monitor = Monitor(log)
        entries = reference(raw, ref, boxes, settings["reference_sha256"])
        results, reused = {}, []
        for ident, windows in boxes.items():
            path, row, pts = entries[ident]
            prior = reusable(trials, ident, row["sha256"].lower(), pts, windows)
            if prior:
                shutil.copytree(prior, output / ident)
                stats = check_seal(output / ident, ident, row["sha256"].lower())
                reused.append(ident)
                monitor.record(ident, True)
            else:
                stats = collect(path, output / ident, ident, pts, (1920, 1080), windows, monitor)
            if (stats["sha256"] != row["sha256"].lower() or stats["codec"] != "hevc"
                    or stats["rotation"] != 0 or round(stats["fps_file"]) != int(row["fps_nominal"])):
                raise ValueError(f"Metadados divergentes: {ident}")
            results[ident] = sha256(output / ident / "complete.json")
            print(ident, stats["frames"], round(stats["elapsed_s"], 2), stats["duplicates"], flush=True)
            log.flush()
        monitor.record("end", True)
    write_json(output / "complete.json", dict(sources=results, config=sha256(config),
               opencv=cv2.__version__, reused=reused, elapsed_s=time.perf_counter()-monitor.start))


def check_seal(dest, ident, digest):
    report = json.loads((dest / "complete.json").read_text(encoding="utf8"))
    expected = {"frames.csv", *(f"{k}.bin" for k in report["boxes"]),
                *(f"{i}.png" for i in report["samples"])}
    if (report["id"] != ident or report["sha256"] != digest or set(report["files"]) != expected
            or any(sha256(dest / name) != value for name, value in report["files"].items())):
        raise ValueError(f"Evidência divergente: {ident}")
    return report
