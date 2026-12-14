"""Selective readback. Keep tracks locally and never export frames."""
import csv
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import map_coordinates

from src.acquisition import Monitor
from src.experiment import _inputs, _save_rows, interval_timing, read_sealed
from src.field_study import FANS, geometry
from src.ingest import crop, sha256, unique_sources, verify_source
from src.measurement import locate
from src.survey import patches
from src.video import write_json
from . import auxiliary as aux

HERE = Path(__file__).parent
REF = Path("outputs/fortaleza_00a")
CP = Path("outputs/fortaleza_01")
SEAL = "3d4d19ee8de283e2a1f86208d98f00745de25a89172e1edc109d3c1f073f257e"
RULERS = tuple(f"R727{i}" for i in range(6))
STUDY = {"R7274": ("tardia",), "R7273": ("central", "tardia"),
         **{i: ("central",) for i in FANS}}
# Pinned on resumption, not at acquisition. No original end-of-run seal exists.
INTERRUPTED = {
    "R7273_central": "f982c95dd7bbc6203e5608e6b0868cad62c33afbe12ae6610c069044378f0738",
    "R7273_tardia": "3b5a2ac50536e2923b7408aa499db781d8d60048d4bc73272c8a03fbb3558cde",
}
LOG_HASH = "84826a3bb0ee2692290a67fd8bd0d0e8a55d7befb8769bd2ad7d8c56b2c1a636"
POINTS = {
    "R": dict(ponta=(1400, 540, 180, 180), fixacao=(615, 420, 230, 145),
              canto=(50, 700, 210, 200), detalhe=(1640, 260, 120, 140),
              batente=(1700, 710, 200, 300)),
    "V": dict(etiqueta=(840, 180, 280, 295), esquerda=(0, 605, 140, 430),
              direita=(1715, 80, 175, 960)),
}


def require(condition, context):
    if not condition:
        raise ValueError(context)


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def prerequisites(syn):
    require(digest(HERE/"protocolo.md") ==
            "34b8a0e4345202989b0a0931fcc2e46d574b055c5b00e578e470885f838eff73",
            "Protocolo divergente")
    table = HERE.parents[1]/"fortaleza_06_07/fan.csv"
    require(digest(table) == "4fc2377d2442e1f75bcf85544308852f1cc9c2956b1098ab4491334b013a1a09",
            "CP06 divergente")
    check = json.loads((syn/"check.json").read_text(encoding="utf8"))
    require(sha256(syn/"synthetic.csv") == check["synthetic_sha256"] and
            sha256(HERE/"auxiliary.py") == check["source_sha256"] and
            rows(syn/"memory.csv")[-1]["id"] == "end", "Ensaio incompleto")
    permitted = {"ZNCC_horizontal", "ZNCC_oblique", "ZNCC_vertical", "LK_x", "LK_y", "similarity"}
    nominal = [r for r in rows(syn/"synthetic.csv") if r["mode"] != "shadow"]
    require(check["permit"] == dict.fromkeys(permitted, True) and len(nominal) == 28 and
            all(r["passed"] == "True" for r in nominal), "Método sem validação sintética")
    return {(r["clip"], r["channel"], int(r["n"])): r for r in rows(table)}


def edges(folder, info, plan, start, stop, history):
    clip = info["id"]
    result = {}
    for key in ("AF" if clip in RULERS else "ASF"):
        source, box, axis, sign, *_ = plan["rois"][key]
        normal = np.array([0., 1.]) if axis == "y" else np.array([1., 0.])
        if clip in FANS:
            if key in "AS":
                source = "housing" if key == "A" else "post"
                parent = info["boxes"][source]
                middle = patches(folder, info, source, parent)[(start + stop)//2]
                (x, y, w, h), normal = geometry(middle, source)
                box = [parent[0]+int(x), parent[1]+int(y), w, h]
                sign = 1
            for n in (240, 480):
                old = history[clip, key, n]
                require(list(map(int, old["box"].split())) == box and
                        (int(old["start"]), int(old["stop"])) == (stop-n, stop) and
                        np.allclose(normal, [float(old["nx"]), float(old["ny"])],
                                    rtol=0, atol=1e-12), f"Geometria CP06 {clip}-{key}")
            require(sign == (-1 if key == "F" else 1), "Polaridade CP06")
        else:
            expected = [1328, 626, 64, 30] if key == "A" else [1640, 300, 38, 26]
            require(box == expected and (axis, sign) == ("y", -1), "Geometria CP02")
        result[key] = (box, normal, sign, patches(folder, info, source, box))
    return result


def tangent(frame, box, normal):
    x, y, w, h = box
    dx, dy = 2 * np.array([-normal[1], normal[0]])
    if dy == 0:
        dx = abs(dx)
    origin = np.array([x+dx, y+dy])
    if dx.is_integer() and dy.is_integer():
        return crop(frame, [int(origin[0]), int(origin[1]), w, h]), origin
    ox, oy = np.floor(origin).astype(int).tolist()
    tile = crop(frame, [ox, oy, w+1, h+1]).astype(float)
    v, u = np.indices((h, w))
    return map_coordinates(tile, [v+(origin[1]-oy), u+(origin[0]-ox)], order=1), origin


def read_window(path, info, pts, start, stop, regions, monitor, dest):
    clip = info["id"]
    boxes = POINTS[clip[0]]
    trackers, records = {}, []
    capture = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    try:
        require(capture.isOpened() and capture.get(cv2.CAP_PROP_FRAME_COUNT) == len(pts)
                and capture.get(cv2.CAP_PROP_ORIENTATION_META) == 0
                and capture.get(cv2.CAP_PROP_FPS) == info["fps_file"]
                and int(capture.get(cv2.CAP_PROP_FOURCC)).to_bytes(4, "little") == b"hevc",
                f"Metadados {clip}")
        # Seek before the window. Identify the actual first sample by exact PTS,
        # then demand a consecutive match, including every pre-roll frame.
        require(capture.set(cv2.CAP_PROP_POS_FRAMES, start-24), "Posicionamento")
        i = first = None
        max_error = 0.
        while i is None or i < stop:
            monitor.record(clip)
            require(capture.grab(), f"Decodificação {clip}")
            tick = capture.get(cv2.CAP_PROP_POS_MSEC) * 2.4
            if i is None:
                require(pts.count(round(tick)) == 1, "Âncora de PTS ambígua")
                i = first = pts.index(round(tick))
                require(i <= start, "Busca posterior ao início")
            require(math.isclose(tick, pts[i], rel_tol=0, abs_tol=1e-6), f"PTS {clip}-{i}")
            max_error = max(max_error, abs(tick-pts[i]))
            if i >= start:
                ok, image = capture.retrieve()
                require(ok and image.shape == (1080, 1920, 3) and image.dtype == np.uint8,
                        f"Dimensões {clip}-{i}")
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                row = dict(frame=i, pts2400=pts[i])
                for key, (box, normal, sign, sealed) in regions.items():
                    require(np.array_equal(crop(gray, box), sealed[i]), f"Pixels {clip}-{i}-{key}")
                    tile, origin = tangent(gray, box, normal)
                    edge = locate(tile, normal, sign, origin)
                    row[key+"_shift"] = edge.position
                    row[key+"_reason"] = edge.reason
                for key, box in boxes.items():
                    tile = crop(gray, box)
                    if i == start:
                        trackers[key] = aux.Features(tile)
                    vectors = trackers[key].step(tile)
                    dx, dy = aux.aggregate(vectors)
                    row[key+"_x"], row[key+"_y"] = dx, dy
                    row[key+"_valid"] = int(np.isfinite(vectors).all(axis=1).sum())
                records.append(row)
            i += 1
    finally:
        capture.release()
    require(len(records) == stop-start == 480, f"Extensão {clip}")
    _save_rows(dest, records)
    pixels = len(records)*sum(b[2]*b[3] for b, *_ in regions.values())
    return dict(start=start, stop=stop, first_grab=first, max_pts_error_ticks=max_error,
                frames=len(records), pixels_equal=pixels, tracks_sha256=sha256(dest),
                points={key: len(t.points) for key, t in trackers.items()})


def validate_tracks(path, clip, start, stop, pts):
    records = rows(path)
    require(len(records) == stop-start == 480, "Extensão incompleta")
    for i, row in enumerate(records, start):
        require((int(row["frame"]), int(row["pts2400"])) == (i, pts[i]), "Grade CP01")
        for key in ("AF" if clip in RULERS else "ASF"):
            value = row[key+"_shift"]
            require((value == "" and bool(row[key+"_reason"])) or
                    (not row[key+"_reason"] and math.isfinite(float(value))), "Validade C2")
        for key in POINTS[clip[0]]:
            count = int(row[key+"_valid"])
            v = [float(row[key+suffix]) for suffix in ("_x", "_y")]
            require(0 <= count <= 20 and all((math.isfinite if count >= 2 else math.isnan)(x)
                                             for x in v), "Validade LK")
    return records


def recover(previous, tag, dest, start, stop, pts, regions):
    log = previous/"memory.csv"
    path = previous/dest.name
    require(sha256(log) == LOG_HASH and sha256(path) == INTERRUPTED[tag], "Tentativa alterada")
    markers = [r["id"] for r in rows(log)]
    require(markers.count(tag) == 1 and markers.index("R7273_sealed") < markers.index(tag),
            "Sem registro de fechamento")
    validate_tracks(path, "R7273", start, stop, pts)
    shutil.copyfile(path, dest)
    require(sha256(dest) == INTERRUPTED[tag], "Cópia alterada")
    # read_window only wrote the CSV after all PTS and pixel comparisons.
    # Neither the pre-roll nor the maximum sub-tick error was persisted.
    return dict(start=start, stop=stop, frames=stop-start, first_grab=None,
                max_pts_error_ticks=None, points=None, resumed=True,
                pixels_equal=(stop-start)*sum(b[2]*b[3] for b, *_ in regions.values()),
                tracks_sha256=INTERRUPTED[tag])


def reuse_closed(previous, tag, dest, start, stop, pts, regions):
    """Resume after a technical stop. Require the per-window receipt as well as CP01."""
    clip = tag.split("_")[0]
    log = [r["id"] for r in rows(previous/"memory.csv")]
    require(log.count(tag) == 1 and log.index(clip+"_sealed") < log.index(tag),
            "Janela não fechada")
    receipt = json.loads((previous/(tag+".json")).read_text(encoding="utf8"))
    path = previous/dest.name
    expected = (stop-start)*sum(b[2]*b[3] for b, *_ in regions.values())
    require((receipt["start"], receipt["stop"], receipt["frames"], receipt["pixels_equal"])
            == (start, stop, 480, expected) and sha256(path) == receipt["tracks_sha256"],
            "Selo de janela divergente")
    if tag in INTERRUPTED and receipt["first_grab"] is None:
        require(receipt["tracks_sha256"] == INTERRUPTED[tag], "Janela inicial divergente")
    else:
        require(0 <= receipt["first_grab"] <= start and
                0 <= receipt["max_pts_error_ticks"] <= 1e-6, "Âncora PTS inválida")
    validate_tracks(path, clip, start, stop, pts)
    shutil.copyfile(path, dest)
    require(sha256(dest) == receipt["tracks_sha256"], "Cópia alterada")
    return dict(receipt, resumed=True)


def run(raw, syn, out, previous=None):
    cv2.setNumThreads(1)
    out.mkdir(parents=True)
    with (out/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        history = prerequisites(syn)
        seal = read_sealed(CP/"CP01.json", SEAL)["files"]
        manifest = CP/"triagem_final/manifesto.csv"
        require(sha256(manifest) == seal["triagem_final/manifesto.csv"], "Decisões CP01")
        decisions = {r["id"]: r for r in rows(manifest)}
        original_rows = rows(REF/"manifesto.csv")
        unique_sources(original_rows)
        sources = {r["id"]: r for r in original_rows}
        require(set(sources) == set(decisions) == set(RULERS+FANS), "Inventário")
        inventory, audit = [], {}
        for folder, info, plan, pts, screen in _inputs(REF, CP, SEAL, RULERS+FANS):
            clip = info["id"]
            source, former = sources[clip], decisions[clip]
            require(former["sha256"] == info["sha256"] and former["pts_sha256"] == plan["pts_sha256"]
                    and info["samples"] == [0, len(pts)//2, len(pts)-1], "Amostras CP01")
            inventory.append(dict(clip=clip, cp01=former["decision"], interval=former["interval"],
                                  cp01_screen=former["passes_screen"],
                                  samples=" ".join(map(str, info["samples"])), pts=len(pts),
                                  read_windows=len(STUDY.get(clip, []))))
            monitor.record(clip+"_sealed", True)
            if clip not in STUDY:
                continue
            path = (raw/source["subpasta"]/source["arquivo"]).resolve()
            require(path.is_relative_to(raw.resolve()), "Fora da raiz")
            verify_source(path, source)
            for name in STUDY[clip]:
                start, stop = plan["windows"][name][:2]
                require(stop-start == 480 and screen[name]["eligible"] and
                        (clip in FANS or screen[name]["candidate"]), "Janela")
                timing = interval_timing(pts, start, stop, info["duplicates"])
                require(timing["30"]["eligible"], "C1")
                if name == "tardia":
                    require(plan["windows"]["cauda"][:2] == [stop-240, stop], "Cauda CP02")
                regions = edges(folder, info, plan, start, stop, history)
                tag = clip+"_"+name
                dest = out/(tag+".csv")
                if previous is not None and (previous/(tag+".json")).is_file():
                    audit[tag] = reuse_closed(previous, tag, dest, start, stop, pts, regions)
                elif previous is not None and tag in INTERRUPTED:
                    audit[tag] = recover(previous, tag, dest, start, stop, pts, regions)
                else:
                    audit[tag] = read_window(path, info, pts, start, stop, regions, monitor, dest)
                    validate_tracks(dest, clip, start, stop, pts)
                    audit[tag]["resumed"] = False
                write_json(out/(tag+".json"), audit[tag])
                monitor.record(tag, True)
                stream.flush()
                print(tag, len(regions), "ok", flush=True)
            verify_source(path, source)
            monitor.record(clip+"_verified", True)
        _save_rows(out/"inventory.csv", inventory)
        monitor.record("end", True)
    write_json(out/"readback.json", dict(cp01=SEAL, windows=audit,
                                        inventory_sha256=sha256(out/"inventory.csv"),
                                        source_sha256=sha256(Path(__file__))))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
