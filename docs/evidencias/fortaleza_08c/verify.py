"""Check CP08C evidence without reprocessing field data. Optional argument is the private run."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUN = Path(sys.argv[1]) if len(sys.argv) == 2 else None


def read(rel, expected):
    path = HERE/rel
    with path.open(encoding="utf8", newline="") as stream:
        data = list(csv.DictReader(stream))
    assert len(data) == expected and all(None not in row and None not in row.values() for row in data)
    if RUN and "memory" not in rel:
        assert path.read_text() == (RUN/rel).read_text(), rel
    return data


def check_memory(stage):
    for root in [HERE]+([RUN] if RUN else []):
        with (root/stage/"memory.csv").open() as f:
            log = list(csv.DictReader(f))
        assert log[0]["id"] == "start" and log[-1]["id"] == "end"
        assert all(float(r["free_MiB"]) >= 512 and float(r["peak_MiB"]) <= float(r["cap_MiB"])
                   for r in log)


def check_synthetic():
    check_memory("synthetic")
    for name, n in (("identity", 2), ("tones", 3), ("grids", 18)):
        assert all(r["passed"] == "True" for r in read(f"synthetic/{name}.csv", n))
    records = read("synthetic/contrasts.csv", 72)
    for case in ("nominal", "still"):
        for path in ("sub", "direct", "projection"):
            current = {r["first"]+"_"+r["reference"]: r for r in records
                       if (r["case"], r["path"]) == (case, path)}
            assert len(current) == 12
            primary = current["B1056_C1056"]
            assert (primary["passed"] == "False") == (case == "nominal")
            for row in current.values():
                rms, delta = map(float, (row["correction_rms"], row["delta_rms"]))
                if rms <= 1e-5:
                    assert not row["relative"]
                    good = float(row["max_abs"]) <= 1e-5
                else:
                    np.testing.assert_allclose(float(row["relative"]), delta/rms, rtol=1e-12)
                    good = delta/rms <= .01
                assert good == (row["passed"] == "True")
                assert float(row["closure_max"]) < 1e-14
            if not RUN:
                continue
            with np.load(RUN/"synthetic"/f"{case}_{path}.npz", allow_pickle=False) as signed:
                assert set(signed.files) == set(current)
                parts = signed["B1056_A1056"]+signed["A1056_A888"]+signed["A888_C1056"]
                np.testing.assert_allclose(parts, signed["B1056_C1056"], atol=1e-14, rtol=0)
                for key, row in current.items():
                    x = signed[key]
                    assert x.shape == (240, 5, 17) and np.isfinite(x).all()
                    np.testing.assert_allclose(np.abs(x).max(), float(row["max_abs"]), rtol=1e-12)
                    for field, block in (("first30_rms", x[:30]), ("last30_rms", x[-30:]),
                                         ("center_rms", x[30:-30]), ("delta_rms", x)):
                        np.testing.assert_allclose(np.linalg.norm(block)/np.sqrt(block.size),
                                                   float(row[field]), rtol=1e-12)


def check_original():
    check_memory("preflight")
    supports = read("preflight/support.csv", 4)
    assert {(r["clip"], r["support"]) for r in supports} == {
        (c, s) for c in ("R7274", "R7273") for s in ("S", "L")}
    for r in supports:
        assert int(r["stop"])-int(r["start"]) == int(r["n"]) == {"S": 408, "L": 576}[r["support"]]
        assert all(r[k] == "True" for k in ("valid", "c1_24", "c1_30", "c1_40"))
        for alpha in (1, 5, 10):
            expected = 8*(1+alpha*.5)*float(r["ptp_px"])
            np.testing.assert_allclose(float(r[f"lambda_gt_px_{alpha}"]), expected, rtol=1e-12)
    for r in read("preflight/headers.csv", 4):
        assert not any(r[k] for k in ("capture_fps", "playback_fps", "edited_record", "physical_s"))
        assert r["rate"] == "1.0"
    traces = {(r["clip"], r["window"]): r for r in read("preflight/spectra.csv", 9)}
    a, b = (traces[c, "cauda"] for c in ("R7274", "R7273"))
    assert a["file_fps"] == b["file_fps"] == "240.0" and a["k"] == b["k"] == "20"
    assert all(float(row["A_peak_file_hz"]) == 20 for (c, _), row in traces.items() if c == "R7274")
    pairs = read("preflight/pairs.csv", 5)
    assert all(not p["applicable_floor_px"] and p["separated"] == "False" for p in pairs)
    ratio = float(a["A_band_px"])/max(float(a["F_band_px"]), float(b["A_band_px"]))
    np.testing.assert_allclose(ratio, float(next(p["ratio_without_floor"] for p in pairs
                                                if p["pair"] == "cauda_cauda")), rtol=1e-12)
    with (HERE.parent/"fortaleza_06_07/boundaries.csv").open() as f:
        old = {r["clip"]: float(r["relative"]) for r in csv.DictReader(f)
               if (r["window"], r["left"], r["right"], r["pad"]) == ("cauda", "120", "48", "240")}
    assert {k: round(100*v, 4) for k, v in old.items()} == {"R7274": 1.189, "R7273": 4.7388}


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) > 2:
        raise SystemExit("Run without -O and with at most one run directory.")
    check_synthetic()
    check_original()
    print("CP08C evidence consistent. Synthetic B/C exceeds 1%. Field comparison blocked.")
    print("Signed differences checked." if RUN else "Archived tables only.")
