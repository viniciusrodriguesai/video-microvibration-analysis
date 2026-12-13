"""Cross-check the published checkpoints without decoding private footage."""
from collections import Counter
import json
from statistics import median

import pytest

from src.consolidation import BASE, NEW, OLD, comparison, read


def test_distinct_tones_and_gain_denominators():
    initial = json.loads((BASE/"fortaleza_03/results.json").read_text(encoding="utf8"))["synthetic"]
    gains = read(OLD/"gains.csv")
    assert Counter(r["status"] for r in gains) == {"pass": 58, "control": 10, "limit": 2}
    assert {(r["name"], r["alpha"]) for r in gains if r["status"] == "limit"} == {
        ("large", "5"), ("large", "10")}
    assert all(not r["gain"] and not r["frequency_hz"] for r in gains if r["status"] == "control")
    nominal = [r for r in gains if r["name"] == "nominal"]
    assert [r["alpha"] for r in nominal] == ["0", "1", "2", "5", "10"]
    for a, b in zip(initial["uniform"], nominal, strict=True):
        assert a["alpha"] == int(b["alpha"])
        assert a["output_peak_hz"] == 5
        assert float(b["frequency"]) == float(b["frequency_hz"]) == 20
        assert a["apparent_gain"] == pytest.approx(a["output_rms_bin_px"]/a["input_rms_bin_px"])
        assert float(b["gain"]) == pytest.approx(float(b["output_bin_rms_px"])/float(b["input_bin_rms_px"]))
    assert list(comparison()) == read(NEW/"comparison.csv")


def test_published_benchmark_excludes_warmup_and_preserves_pixels():
    rows = read(NEW/"benchmark.csv")
    assert len(rows) == 8 and len({r["sha256"] for r in rows}) == 1
    times = []
    for mode in ("independent", "shared"):
        trials = {int(r["trial"]): float(r["elapsed_s"]) for r in rows if r["mode"] == mode}
        assert trials.keys() == {0, 1, 2, 3}
        times.append(median(trials[i] for i in (1, 2, 3)))
    assert round(100*(1-times[1]/times[0]), 1) == 53.9
    assert round(times[0]/times[1], 2) == 2.17


def test_field_exclusions_are_preserved():
    clips = read(BASE/"fortaleza_01/auditoria/integridade.csv")
    assert len(clips) == len({r["sha256"] for r in clips}) == 10
    assert sum(int(r["frames"]) for r in clips) == 32533
    assert all(r["frames"] == r["pts_matched"] and r["match_00a"] == "True" for r in clips)
    ruler = [r for r in read(NEW/"boundaries.csv") if r["clip"] == "R7274"]
    assert Counter(r["passed"] for r in ruler) == {"False": 8, "": 8}
    assert all(float(r["relative"]) > .01 if r["eligible"] == "True" else not r["relative"]
               for r in ruler)
    fan = {(r["clip"], r["channel"]): r for r in read(NEW/"fan.csv") if r["n"] == "480"}
    assert fan["V7280", "A"]["lost"] == "480"
    for clip, k in (("V7282", "37"), ("V7283", "51")):
        assert fan[clip, "S"]["k"] == fan[clip, "P"]["k"] == k
    contrasts = read(NEW/"contrast.csv")
    assert len(contrasts) == 12 and all(r["G6"] == "False" for r in contrasts)
