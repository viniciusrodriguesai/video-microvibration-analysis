"""Exploratory CP02 comparison on the sealed CP01 ruler patches."""
import csv
import json
from dataclasses import asdict

import numpy as np

from .acquisition import Monitor, verify_pts
from .ingest import sha256
from .measurement import locate
from .qualification import window
from .spectral import band_rms, dominant, matches_file_band, spectrum
from .survey import check_reference_files, checked_cache, patches, read_log
from .video import write_json


def read_sealed(path, expected):
    if sha256(path) != expected.lower():
        raise ValueError(f"SHA-256 divergente em {path.name}")
    return json.loads(path.read_text(encoding="utf8"))


def interval_timing(pts, start, stop, duplicates):
    return {str(limit): window(pts, start, stop, duplicates, limit) for limit in (30, 40)}


def analyze(values, timing, *, unit="px"):
    """One channel, one complete interval. Never concatenate valid fragments."""
    if len(values) != timing["n"]:
        raise ValueError("Número de amostras diferente da janela")
    if not timing["eligible"]:
        return {"blocked": "C1"}, None
    if np.ma.is_masked(values) or not np.isfinite(values).all():
        return {"blocked": "lacuna"}, None
    fs, upper = timing["fps"], timing["upper_file_hz"]
    s = spectrum(values, fs)
    linear = spectrum(values, fs, linear=True)
    p = dominant(s, upper)
    alt = dominant(linear, upper)
    t = np.arange(len(values))/fs
    summary = dict(unit=unit, frequency_unit="file_hz", n=s.n, fps=fs,
                   rms=s.rms, ptp=s.ptp, df=s.df, mean=float(np.mean(values)),
                   slope_per_file_s=float(np.polyfit(t, values, 1)[0]),
                   peak=asdict(p) if p else None, cycles_per_frame=p.k/len(values) if p else None,
                   peak_amplitude=float(s.amplitude[p.k]) if p else None,
                   linear_rms=linear.rms, linear_peak_hz=alt.frequency if alt else None)
    if p:
        del summary["peak"]["interpolated"]
    return summary, s


def _inputs(ref, cp, seal, clips=("R7274", "R7273")):
    index = read_sealed(cp/"CP01.json", seal)["files"]

    def verified(name):
        return read_sealed(cp/name, index[name])

    cfg = verified("parametros_ventilador.json")
    plan = verified("selecao3.json")
    seals = verified("leitura6/complete.json")["sources"]
    manifest = ref/"manifesto.csv"
    if sha256(manifest) != cfg["reference_sha256"].lower():
        raise ValueError("Manifesto divergente")
    with manifest.open(encoding="utf-8-sig", newline="") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    for ident in clips:
        row, select = rows[ident], plan[ident]
        if select["sha256"].lower() != row["sha256"].lower():
            raise ValueError("Vídeo trocado")
        check_reference_files(ref, row, select)
        pts = list(map(int, (ref/row["pts"]).read_text(encoding="utf-8-sig").splitlines()))
        verify_pts(row, pts)
        cache = cp/"leitura6"
        info = checked_cache(cache, row, cfg["boxes"][ident], seals)
        read_log(cache/ident/"frames.csv", pts)
        previous = verified(f"triagem_final/{ident}/resumo.json")
        if len(pts) != info["frames"] or previous["sha256"] != info["sha256"]:
            raise ValueError("Referência do CP01 incompatível")
        yield cache/ident, info, select, pts, previous["windows"]


def _track(folder, info, rois, indices, monitor):
    channels = {}
    for key in ("A", "F", "L"):
        source, box, axis, sign, *_ = rois[key]
        if key != "L" and (axis, sign) != ("y", -1):
            raise ValueError("Geometria diferente do protocolo")
        channels[key] = patches(folder, info, source, box)
    records = {}
    for i in sorted(indices):
        monitor.record(info["id"]+"_track")
        row = dict(frame=i, L_gray=float(channels["L"][i].mean()))
        for key in ("A", "F"):
            _, box, _, sign, *_ = rois[key]
            edge = locate(channels[key][i], (0, 1), sign, box[:2])
            row.update({f"{key}_{k}": v for k, v in asdict(edge).items()})
            row[f"{key}_valid"] = edge.valid
        records[i] = row
    return records, channels


def _save_rows(path, rows):
    with path.open("x", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def _window(out, rows, pts, timing):
    clock = timing["30"]
    signals = {}
    spectra = {}
    result = {"timing": timing, "channels": {}}
    for row in rows:
        i = row["frame"]
        row.update(pts2400=pts[i], file_s=pts[i]/2400, local_s=(pts[i]-clock["first_tick"])/2400)
    for key in ("A", "F", "L"):
        field = key+"_position" if key != "L" else "L_gray"
        x = np.array([row[field] for row in rows], dtype=float)
        unit = "gray" if key == "L" else "px"
        report, s = analyze(x, clock, unit=unit)
        report["invalid"] = int((~np.isfinite(x)).sum())
        result["channels"][key] = report
        signals[key] = x
        if s is None:
            continue
        spectra[key] = s
        for row, value in zip(rows, x-x.mean()):
            row[key+"_centered"] = value
        bins = s.freq <= clock["upper_file_hz"]
        np.savetxt(out/f"{key}_fft.csv", np.c_[s.freq, s.amplitude, s.psd][bins],
                   delimiter=",", comments="",
                   header=f"file_hz,amplitude_{unit},psd_{unit}2_per_file_hz")
    _save_rows(out/"signals.csv", rows)
    if "A" in spectra:
        for key in ("F", "L"):
            if key in spectra and spectra[key].rms > 0 and spectra["A"].rms > 0:
                result["corr_A_"+key] = float(np.corrcoef(signals["A"], signals[key])[0, 1])
    return result, spectra


def _paired_grid(channels, spectra, n, k):
    fps = channels.get("A", {}).get("fps")
    for key in ("A", "F"):
        row = channels.get(key, {})
        s = spectra.get(key)
        if (row.get("unit") != "px" or row.get("frequency_unit") != "file_hz"
                or row.get("n") != n or row.get("fps") != fps
                or not matches_file_band(s, n, fps, k) or row.get("df") != s.df):
            return False
    return True


def _comparisons(results, spectra):
    pairs = {}
    for name, other in [("tardia", "tardia"), ("tardia", "central"), ("cauda", "cauda"),
                        ("contexto", "contexto"), ("guarda_cauda", "guarda_cauda")]:
        left = results.get("R7274", {}).get(name, {}).get("channels", {})
        right = results.get("R7273", {}).get(other, {}).get("channels", {})
        target = left.get("A", {}).get("peak")
        a, b = spectra.get(("R7274", name), {}), spectra.get(("R7273", other), {})
        label = name+"_"+other
        if not target or any(d.get(key) is None for d in (a, b) for key in ("A", "F")):
            pairs[label] = {"blocked": "pico ou trajetória ausente"}
            continue
        k = target.get("k")
        n = a["A"].n
        if (not _paired_grid(left, a, n, k) or not _paired_grid(right, b, n, k)
                or target.get("frequency") != a["A"].freq[k] or left["A"].get("cycles_per_frame") != k/n):
            pairs[label] = {"blocked": "grade, frequência ou unidade incompatível"}
            continue
        # C1 permits equal k/N across files even if their fitted durations differ.
        same = a["A"].fs == b["A"].fs
        values = {side+"_"+ch: band_rms(d[ch], k)
                  for side, d in [("target", a), ("control", b)] for ch in ("A", "F")}
        pairs[label] = dict(k=k, file_hz=target["frequency"], rms_band_px=values,
                            control_file_hz=float(b["A"].freq[k]),
                            cycles_per_frame=k/n, same_file_grid=same,
                            comparison_unit="file_hz" if same else "cycles_per_frame",
                            target_duration_file_s=n/a["A"].fs, control_duration_file_s=n/b["A"].fs,
                            exploratory=True, compensation=False, detection=False, G6=False)
    return pairs


def run_pair(ref, cp, seal, out):
    """Analyze all eligible CP01 windows with one sequential pass over each union."""
    out.mkdir(parents=True)
    results, spectra = {}, {}
    with (out/"memory.csv").open("x", newline="") as stream:
        monitor = Monitor(stream)
        for folder, info, plan, pts, screen in _inputs(ref, cp, seal):
            ident = info["id"]
            monitor.record(ident+"_verified", True)
            entry = results[ident] = dict(plan=plan)
            indices = set()
            for name, (i, j, _) in plan["windows"].items():
                if screen[name]["candidate"]:
                    indices.update(range(i, j))
            entry["frames"] = len(indices)
            records, channels = _track(folder, info, plan["rois"], indices, monitor)
            monitor.record(ident+"_tracked", True)
            for name, (i, j, _) in plan["windows"].items():
                timing = interval_timing(pts, i, j, info["duplicates"])
                if not screen[name]["candidate"]:
                    entry[name] = {"blocked": "CP01", "timing": timing}
                    continue
                dest = out/ident/name
                dest.mkdir(parents=True)
                rows = [records[k].copy() for k in range(i, j)]
                entry[name], spectra[ident, name] = _window(dest, rows, pts, timing)
                monitor.record(ident+"_"+name, True)
            del channels
        pairs = _comparisons(results, spectra)
        monitor.record("end", True)
        write_json(out/"results.json", dict(cp01=seal, clips=results, comparisons=pairs))
