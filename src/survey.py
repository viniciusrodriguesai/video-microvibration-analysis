"""Inspect sealed diagnostic patches without decoding a second time."""
import csv
import json
import time
from collections import Counter

import numpy as np

from .acquisition import Monitor, check_seal, reference
from .ingest import sha256
from .qualification import edge_quality, subbox, window
from .video import write_json


def read_log(path, pts):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != len(pts) or any(
        int(row["index"]) != i or int(row["pts2400"]) != pts[i]
        or float(row["file_s"]) != (pts[i]-pts[0])/2400 for i, row in enumerate(rows)
    ):
        raise ValueError("Log sem correspondência quadro/PTS")
    return rows


def patches(dest, info, key, box):
    parent = info["boxes"][key]
    w, h = parent[2:]
    data = np.memmap(dest / f"{key}.bin", np.uint8, "r").reshape(info["frames"], h, w)
    return subbox(data, parent, box)


def limits(values):
    return [float(min(values)), float(max(values))]


def roi_stats(records, edges):
    stats = dict(mean_range=limits([r["gray"] for r in records]),
                 spatial_sd_range=limits([r["spatial_sd"] for r in records]))
    if edges:
        failures = [r for r in records if not r["ok"]]
        good = [r for r in records if r["ok"]]
        stats.update(failures=len(failures), causes=dict(Counter(r["flags"] for r in failures)),
                     min_margin=min(r["margin"] for r in records),
                     min_contrast=min(r["contrast"] for r in records),
                     max_skew=max(r["skew"] for r in records),
                     index_range=limits([r["pixel"] for r in good]) if good else None)
    return stats


def describe(dest, out, info, plan, pts, upper=30, monitor=None):
    from .visualization import diagnostics, overlays
    out.mkdir(parents=True)
    ident = info["id"]
    frames = read_log(dest / "frames.csv", pts)
    repeated = [i for i, r in enumerate(frames) if int(r["duplicate"])]
    if repeated != info["duplicates"]:
        raise ValueError("Log de repetições inconsistente")
    intervals, rois, series = {}, {}, {}
    for name, (a, b, purpose) in plan["windows"].items():
        intervals[name] = dict(window(pts, a, b, repeated, upper), id=f"{ident}-{a}-{b}",
                               purpose=purpose, start_s=(pts[a]-pts[0])/2400)
    main = intervals[plan["main"]]
    a, b = main["start"], main["stop"]
    inspect = set(info["samples"] + [a, (a+b)//2, b-1])
    mad = np.array([float(row["mad_sample"]) for row in frames[1:]])
    extrema = [int(mad.argmin()+1), int(mad.argmax()+1)]
    for i in extrema:
        inspect.update([i-1, i])
    fields = "id roi index gray spatial_sd ok pixel margin contrast noise opposition skew flags".split()
    with (out / "qualidade.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        for name, (key, box, axis, sign, purpose, caveat) in plan["rois"].items():
            measures = []
            data = patches(dest, info, key, box)
            origin = box[0] if axis == "x" else box[1]
            for i, frame in enumerate(data):
                if monitor:
                    monitor.record(ident)
                q = dict(id=ident, roi=f"{ident}-{name}", index=i, gray=float(frame.mean()),
                         spatial_sd=float(frame.std()))
                if axis:
                    quality = edge_quality(frame, axis, sign)
                    q["pixel"] = quality.pop("index") + origin
                    q.update(quality)
                writer.writerow(q)
                measures.append(q)
            series[name] = measures
            stats = {n: roi_stats(measures[v["start"]:v["stop"]], axis)
                     for n, v in intervals.items()}
            if axis:
                good = [r for r in measures[a:b] if r["ok"]]
                if good:
                    for func in min, max:
                        inspect.add(func(good, key=lambda r: r["pixel"])["index"])
                inspect.add(min(measures, key=lambda r: r["contrast"])["index"])
            rois[name] = dict(id=f"{ident}-{name}", source=ident, box=box, axis=axis, sign=sign,
                              purpose=purpose, limitation=caveat, windows=stats,
                              evidence=[f"{ident}/rois.png", f"{ident}/inspecao.png"],
                              status=("somente intensidade" if not axis else
                                      "reprovada no trecho" if stats[plan["main"]]["failures"]
                                      else "candidata geométrica"),
                              validity=main["id"], total=roi_stats(measures, axis))
            del data
    for name, segment in intervals.items():
        segment["candidate"] = bool(plan["required"]) and segment["eligible"] and all(
            rois[k]["windows"][name]["failures"] == 0 for k in plan["required"])
    coarse = None
    if "tip" in info["boxes"]:
        # Fixed vertical section, maximum downward contrast at a five-pixel baseline.
        # Only a gross excursion indicator, including hand/occlusion and other failures.
        x, y, w, h = info["boxes"]["target"]
        column = patches(dest, info, "target", [x+w//2, y, 2, h]).mean(axis=2)
        coarse = y+3+np.argmax(column[:, :-5]-column[:, 5:], axis=1)
        inspect.update([int(coarse.argmin()), int(coarse.argmax())])
        np.savetxt(out / "secao.csv", np.c_[np.arange(len(pts)), coarse], fmt="%d",
                   delimiter=",", header="index,y_aparente_px", comments="")
        del column
    timing = window(pts, 0, len(pts), repeated, upper)
    overlays(dest, out, info, plan, sorted(inspect))
    diagnostics(out, ident, pts, timing, mad, series, main, coarse)
    result = dict(id=ident, sha256=info["sha256"], main=plan["main"], timing=timing,
                  windows=intervals, rois=rois, inspected=sorted(inspect),
                  mad_limits=limits(mad), mad_extrema=extrema, mad_median=float(np.median(mad)))
    write_json(out / "resumo.json", result)
    return result


def checked_cache(cache, row, boxes, seals):
    ident = row["id"]
    folder = cache / ident
    if seals.get(ident) != sha256(folder / "complete.json"):
        raise ValueError("Leitura incompleta ou trocada")
    info = check_seal(folder, ident, row["sha256"].lower())
    if info["boxes"] != boxes:
        raise ValueError("Recortes divergentes")
    return info


def check_reference_files(ref, row, plan):
    for key, field in (("pts", "pts_sha256"), ("evidencia", "visual_sha256")):
        if sha256(ref / row[key]) != plan[field]:
            raise ValueError(f"Evidência divergente: {row[key]}")


def survey(raw, ref, config, cache, plan_file, output):
    output.mkdir(parents=True)
    inputs = [config, plan_file, cache / "complete.json"]
    settings, plans, batch = [json.loads(p.read_text(encoding="utf8")) for p in inputs]
    if batch["config"] != sha256(config) or set(plans) != set(settings["boxes"]):
        raise ValueError("Plano e lote incompatíveis")
    inventory = []
    with (output / "memory.csv").open("x", newline="") as log:
        monitor = Monitor(log)
        entries = reference(raw, ref, settings["boxes"], settings["reference_sha256"])
        for ident, (path, row, pts) in entries.items():
            plan = plans[ident]
            check_reference_files(ref, row, plan)
            info = checked_cache(cache, row, settings["boxes"][ident], batch["sources"])
            if (plan["sha256"].lower() != info["sha256"] or info["frames"] != len(pts)
                    or info["size"] != [1920, 1080] or info["rotation"] != 0):
                raise ValueError(f"Plano ou contagem divergente: {ident}")
            result = describe(cache / ident, output / ident, info, plan, pts, monitor=monitor)
            segment = result["windows"][result["main"]]
            inventory.append(dict(id=ident, arquivo=row["arquivo"], sha256=info["sha256"],
                bytes=info["bytes"], origem=row["origem_informada"], frames=info["frames"],
                reported=info["reported"], codec=info["codec"], size="1920x1080", rotation=0,
                nominal=row["fps_nominal"], fps_file_metadata=info["fps_file"],
                fps_file_pts=result["timing"].get("fps"), fps_capture=None, fps_playback=None,
                duration_file_estimate_s=info["duration_file_estimate_s"],
                physical_duration_s=None, edit_history="desconhecido", hz_cena="bloqueado",
                pts_unit="1/2400 s", pts_reference=row["pts"], pts_sha256=sha256(ref / row["pts"]),
                visual_reference=row["evidencia"], visual_sha256=sha256(ref / row["evidencia"]),
                inference=row["condicao_inferida"], confidence=row["confianca"],
                role=row["papel"], decision=plan["decision"], interval=segment["id"],
                passes_screen=segment["candidate"], details=f"{ident}/resumo.json",
                control=plan["control"], elapsed_read_s=info["elapsed_s"]))
            monitor.record(ident, True)
            print(ident, segment["id"], segment["candidate"], flush=True)
        with (output / "manifesto.csv").open("x", encoding="utf8", newline="") as stream:
            writer = csv.DictWriter(stream, inventory[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(inventory)
        write_json(output / "intervalos.json", plans)
        monitor.record("end", True)
    hashes = {p.relative_to(output).as_posix(): sha256(p) for p in output.rglob("*") if p.is_file()}
    write_json(output / "complete.json", dict(files=hashes, elapsed_s=time.perf_counter()-monitor.start,
               inputs=[sha256(p) for p in inputs], count=len(inventory)))
