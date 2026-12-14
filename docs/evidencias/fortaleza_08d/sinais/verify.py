"""Check D1/D2 aggregates independently of private frame data. Run from the root."""
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

from src.acquisition import budget_check

HERE = Path(__file__).resolve().parent
TABLES = dict(screen=75, spectra=3583, fit=18, stft=1168, metrics=73, blocks=406, cross=132)


def rows(folder, name):
    with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(valid, message):
    if not valid:
        raise ValueError(message)


def equal(x, y):
    require(math.isclose(float(x), float(y), rel_tol=1e-11, abs_tol=1e-12), (x, y))


def groups(table, *fields):
    result = defaultdict(list)
    for r in table:
        result[tuple(r[f] for f in ("clip", "window", *fields))].append(r)
    return result


def check_spectra(t):
    spectra = groups(t["spectra"], "channel")
    timed = groups(t["stft"], "channel")
    accepted = set()
    for key, (s,) in groups(t["screen"], "channel").items():
        veto = s["clip"] == "V7280" and s["channel"] == "A"
        require(s["c1"] == s["c1_blocks"] == "True" and s["blocked"] == str(veto), key)
        equal(s["lost"], s["n"] if veto else 0)
        if not veto:
            accepted.add(key)
    metrics = groups(t["metrics"], "channel")
    require(accepted == set(spectra) == set(timed) == set(metrics), "Incomplete spectra")
    result = []
    for key, (r,) in metrics.items():
        k, n, df = int(r["k"]), int(r["n"]), float(r["df"])
        equal(df*n, r["file_fps"])
        equal(k*df, r["peak_file_hz"])
        equal(k/n, r["cpf"])
        require(r["c1_90"] == "True" and 5 <= k <= len(spectra[key])-3, key)
        require(max(float(r[k]) for k in ("welch_err", "periodogram_err",
                                          "parseval_err")) <= 1e-10, key)
        power = []
        for i, point in enumerate(spectra[key]):
            equal(point["k"], i)
            equal(point["file_hz"], i*df)
            p = float(point["psd"])*df
            # Periodic Hann, ENBW 1.5 bins. None of the stored bins is Nyquist.
            equal(p, float(point["amplitude"])**2/(3 if i else 1.5))
            power.append(p)
        band = math.fsum(power[k-2:k+3])
        other = math.fsum(power[1:k-2] + power[k+3:])
        equal(math.sqrt(band), r["band"])
        equal(10*math.log10(band/other), r["band_rest_db"])
        for i, b in enumerate(timed[key]):
            equal(b["k"], i)
            equal(b["file_hz"], i*df*n/120)
            equal(b["welch_psd"], math.fsum(float(b[f"psd_{j}"]) for j in range(n//120))/(n//120))
        result.append(dict(clip=r["clip"], window=r["window"], channel=r["channel"],
                           unit=r["unit"], k=k, band_power=band, rest_power=other,
                           delta_hz_90=float(r["peak_90_file_hz"])-k*df,
                           delta_rms_90=float(r["rms_90"])-float(r["rms"])))
    return result


def check_cross(t):
    blocks = groups(t["blocks"], "x", "y", "cpf")
    full = groups(t["cross"], "x", "y", "cpf")
    require(set(blocks) == set(full), "Incomplete cross spectra")
    for key, (c,) in full.items():
        b = blocks[key]
        equal(len(b), c["blocks"])
        equal(120*len(b), c["n"])
        x, y, phi = [[float(v[field]) for v in b] for field in
                     ("x_peak_px", "y_peak", "phase_y_minus_x_rad")]
        leave = []
        for j in range(-1, len(b)):
            if j >= 0:
                equal(b[j]["start"], int(c["lo"])+120*j)
                if len(b) == 2:
                    require(not b[j]["coherence_without"], key)
                    continue
            keep = [i for i in range(len(b)) if i != j]
            real, imag = [math.fsum(x[i]*y[i]*fn(phi[i]) for i in keep)
                          for fn in (math.cos, math.sin)]
            scale = math.prod(math.fsum(z[i]**2 for i in keep) for z in (x, y))
            coh = (real**2+imag**2)/scale
            equal(coh, b[j]["coherence_without"] if j >= 0 else c["coherence"])
            if j >= 0:
                leave.append(coh)
            else:
                equal(math.atan2(imag, real), c["phase_y_minus_x_rad"])
        if leave:
            equal(min(leave), c["leave_min"])
            equal(max(leave), c["leave_max"])
        else:
            require(not c["leave_min"] and not c["leave_max"], key)


def verify(folder):
    audit = json.loads((folder/"audit.json").read_text())
    require(audit["records"] == TABLES and audit["blocked"] == 2, "Counts")
    for key, path in (("protocol", HERE/"protocolo.md"),
                      ("cp06", HERE.parents[1]/"fortaleza_06_07"/"fan.csv")):
        raw = path.read_bytes()
        require(audit[key] in {hashlib.sha256(b).hexdigest() for b in
                               (raw, raw.replace(b"\r\n", b"\n"))}, key)
    mem = rows(folder, "memory")
    require(mem[-1]["id"] == "done", "Incomplete run")
    for r in mem:
        equal(r["cap_MiB"], budget_check(float(mem[0]["free_MiB"]),
                                         float(r["free_MiB"]), float(r["peak_MiB"])))
    syn = json.loads((folder/"synthetic.json").read_text())
    require(max(v for key, v in syn.items() if "_err" in key and "bins" not in key) <= 1e-10
            and syn["alternating_coherence"] <= 1e-10 and syn["acf_max_lag"] == 12
            and syn["dc_peak"] is None and syn["mixture_peak"] == 20
            and syn["pure_interpolation_error_bins"] <= .05, "D1 controls")
    fit = syn["damped"]
    require(fit["solver_ok"] and max(abs(fit["fit_file_hz"]-20.2),
            abs(fit["beta_per_file_s"]-1.2), fit["residual_px"]) <= 1e-5, "D1 fit")
    t = {name: rows(folder, name) for name in TABLES}
    require({k: len(v) for k, v in t.items()} == TABLES, "Input counts")
    check_cross(t)
    for r in t["fit"]:
        require(r["solver_ok"] == "True" and 18 <= float(r["fit_file_hz"]) <= 22
                and 0 <= float(r["beta_per_file_s"]) <= 5, "Fit domain")
    return check_spectra(t)


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    result = verify(root)
    if len(sys.argv) == 3:
        with Path(sys.argv[2]).open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(result[0]))
            writer.writeheader()
            writer.writerows(result)
    else:
        expected = rows(HERE, "power")
        require(len(result) == len(expected), "Power rows")
        for r, e in zip(result, expected):
            for field, v in r.items():
                if isinstance(v, str):
                    require(v == e[field], field)
                else:
                    equal(v, e[field])
    print("D1 and D2 verified. 73 spectra, 132 cross comparisons, 2 exclusions.")
