"""One private scan of CP08D time evidence. Run from repository root."""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

from src.acquisition import Monitor
from src.experiment import _inputs, read_sealed
from src.ingest import sha256, unique_sources, verify_source
from src.qualification import window
from src.survey import read_log
from ...fortaleza_08c.preflight import CP01, REF, rows, seal
from .audit import inventory, require


CP01_SEAL = "3d4d19ee8de283e2a1f86208d98f00745de25a89172e1edc109d3c1f073f257e"
TARGET = Path("outputs/fortaleza_08d")


def save_csv(path, records):
    with path.open("x", encoding="utf8", newline="") as file:
        writer = csv.DictWriter(file, records[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def save_json(path, record):
    with path.open("x", encoding="utf8") as file:
        json.dump(record, file, ensure_ascii=False, indent=2, allow_nan=False)
        file.write("\n")


def matched(path, ident, monitor, origin=None):
    if origin:
        verify_source(path, origin)
    else:
        before = sha256(path)
    monitor.record(ident, True)
    try:
        return inventory(path, ident, monitor, origin is not None)
    finally:
        if origin:
            verify_source(path, origin)
        else:
            require(sha256(path) == before, "Changed variant")
        monitor.record(ident, True)


def timing(ident, pts, dup, prior):
    n = len(pts)
    a, b = (window(pts, 0, n, dup, limit) for limit in (30, 40))
    require(all(prior[k] == a[k] for k in ("n", "hist_ticks", "first_tick", "last_tick")
                if k in prior), "CP01 timings")
    # Exact integer numerator, then a single conversion to seconds.
    errors = [(x-pts[0])*(n-1)-i*(pts[-1]-pts[0]) for i, x in enumerate(pts)]
    max_error = max(map(abs, errors))/(2400*(n-1))
    for q in (a, b):
        require(q["phase_rad"] == math.tau*q["upper_file_hz"]*max_error, "Phase")
    return dict(id=ident, n=n, pts0=pts[0], pts_last=pts[-1], span_s=a["span_s"],
                grid_s=a["grid_s"], file_fps=a["fps"], nyquist_file_hz=a["fps"]/2,
                hist_ticks=json.dumps(a["hist_ticks"], sort_keys=True),
                median_ticks=a["median_ticks"], mean_ms=a["mean_ms"], sd_ms=a["sd_ms"],
                residual_rms_ms=a["rms_ms"], residual_max_ms=a["max_ms"], worst=a["worst"],
                phase30_rad=a["phase_rad"], phase40_rad=b["phase_rad"],
                alerts30=json.dumps(a["alerts"]), alerts40=json.dumps(b["alerts"]),
                c1_30=a["eligible"], c1_40=b["eligible"])


def alignment(dest, pts, info, dts, ct, log, prior):
    ident = info["id"]
    decode_index = sorted(range(len(ct)), key=ct.__getitem__)
    require([ct[i] for i in decode_index] == pts, "QuickTime versus FFmpeg")
    dup = [i for i, rec in enumerate(log) if int(rec["duplicate"])]
    mad = [float(r["mad_sample"]) for r in log[1:]]
    require(not log[0]["mad_sample"] and all(0 <= x <= 255 for x in mad)
            and dup == info["duplicates"] and [min(mad), max(mad)] == prior["mad_limits"]
            and statistics.median(mad) == prior["mad_median"], "CP01 frame differences")
    report = timing(ident, pts, dup, prior["timing"])
    report.update(duplicates=len(dup), mad_min=min(mad), mad_median=statistics.median(mad),
                  mad_max=max(mad), mad_min_index=mad.index(min(mad))+1,
                  mad_max_index=mad.index(max(mad))+1, mad_zero=mad.count(0))
    # This detailed crosswalk stays in the private run folder.
    with (dest/f"{ident}.csv").open("x", newline="") as stream:
        w = csv.writer(stream)
        w.writerow("display_index decode_index dts ctts ct pts00a pts01 duplicate mad".split())
        for j, i in enumerate(decode_index):
            w.writerow((j, i, dts[i], ct[i]-dts[i], ct[i], pts[j], log[j]["pts2400"],
                        log[j]["duplicate"], log[j]["mad_sample"]))
    return report


def matrix(source, video, quality, variant):
    ident = source["id"]
    conflict = "Sem contradição direta entre os registros examinados"
    if variant:
        conflict = (f"Hipótese de E idêntica refutada. {variant['samples']} amostras em "
                    f"{variant['movie_s']:.4f} s contra {video['samples']} em {video['movie_s']:.4f} s")
    return dict(id=ident, comprovada=(f"{video['model']} na etiqueta. {quality['n']} quadros. "
                f"{quality['file_fps']:.6f} quadros/s de arquivo por extremos. "
                f"Intenção de reprodução {video['playback_intent']}. "
                f"PTS coincidem nos três registros. {quality['duplicates']} repetições exatas consecutivas"),
                inferida=source["condicao_inferida"], confianca_00a=source["confianca"],
                provavel=(f"Modo de câmera lenta a {source['fps_nominal']} quadros/s nominais, "
                          "compatível com a cadência do arquivo e o modelo"),
                contraditoria=conflict, indisponivel=("Instantes e duração de exposição, retenção, "
                "cadência de captura verificada, histórico de edição, velocidade efetiva no app, "
                "duração física, escala temporal e incerteza física"),
                captura_fps=None, reproducao_fps=None, duracao_fisica_s=None, hz_cena=False)


def run(raw, dest):
    require(dest.resolve().parent == TARGET.resolve() and dest.name.startswith("tempo-"), "Output")
    dest.mkdir(parents=True)
    with (dest/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        require(seal(CP01) == CP01_SEAL, "Approval seal")
        index = read_sealed(CP01/"CP01.json", CP01_SEAL)["files"]
        sources = rows(REF/"manifesto.csv")
        unique_sources(sources)
        manifest = {r["id"]: r for r in sources}
        require(len(sources) == 10, "Unexpected corpus")
        folders = {raw/r["subpasta"] for r in sources}
        require(all(p.resolve().is_relative_to(raw.resolve()) for p in folders), "Source root")
        files = {p for folder in folders for p in folder.rglob("*") if p.is_file()}
        require(all(p.resolve().is_relative_to(raw.resolve()) for p in files), "External file")
        remaining = files.copy()
        result = dict(cp01=CP01_SEAL, manifesto=sha256(REF/"manifesto.csv"), files=len(files),
                      folders=len(folders), same_sha256=[], outside_manifest=0,
                      auxiliary=sum(p.suffix.lower() != ".mov" for p in files), hevc={})
        tables = {key: [] for key in ("video", "tracks", "timing", "variants", "matrix")}
        for folder, info, plan, pts, _ in _inputs(REF, CP01, CP01_SEAL, tuple(manifest)):
            ident = info["id"]
            print(ident, flush=True)
            rec = manifest[ident]
            path = raw/rec["subpasta"]/rec["arquivo"]
            remaining.remove(path)
            name = f"triagem_final/{ident}/resumo.json"
            prior = read_sealed(CP01/name, index[name])
            main, tracks, date = matched(path, ident, monitor, rec)
            props, dts, ct, nal = main
            require(all(info[k] is None for k in ("fps_capture", "fps_playback", "edited",
                                                   "physical_duration_s")), "New calibration record")
            require(props["playback_intent"] == 0 and (props["width"], props["height"]) == (1920, 1080),
                    "Video metadata")
            result["hevc"][ident] = nal
            log = read_log(folder/"frames.csv", pts)
            quality = alignment(dest, pts, info, dts, ct, log, prior)
            props.update(nominal=int(rec["fps_nominal"]), sha256_ok_before_after=True,
                         n_matched=len(pts), opencv_fps=info["fps_file"])
            tables["video"].append(props)
            tables["timing"].append(quality)
            tables["tracks"].extend(tracks)
            candidates = [p for p in files if p.name == "IMG_E"+ident[1:]+".MOV"]
            require(len(candidates) <= 1, "Multiple variants")
            variant = None
            if candidates:
                (alt,) = candidates
                remaining.remove(alt)
                (variant, _, _, _), tracks_e, date_e = matched(alt, "E"+ident[1:], monitor)
                tables["tracks"].extend(tracks_e)
                tables["variants"].append(dict(original=ident, **variant, same_date_tag=date == date_e,
                    count_difference=variant["samples"]-len(pts),
                    duration_difference_s=variant["movie_s"]-props["movie_s"]))
            tables["matrix"].append(matrix(rec, props, quality, variant))
            monitor.record(ident, True)
        for file in sorted(remaining):
            same = [r for r in sources if r["arquivo"] == file.name]
            if same:
                verify_source(file, same[0])
                result["same_sha256"].append(same[0]["id"])
            elif file.suffix.lower() == ".mov":
                result["outside_manifest"] += 1
            monitor.record("other", True)
        result["matched"] = sum(r["n_matched"] for r in tables["video"])
        for key, records in tables.items():
            save_csv(dest/(key+".csv"), records)
        save_json(dest/"audit.json", result)
        monitor.record("end", True)
        print(result["matched"], "matched", len(tables["tracks"]), "tracks")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
