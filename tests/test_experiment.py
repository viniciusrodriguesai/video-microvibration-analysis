import numpy as np
import pytest

from src.experiment import analyze, interval_timing, read_sealed, run_pair
from src.ingest import sha256


def test_phase_budget_is_local_and_band_specific():
    pts = (10*np.arange(240)).tolist()
    pts[43] += 1
    t = interval_timing(pts, 0, 240, [])
    assert t["30"]["eligible"] and not t["40"]["eligible"]
    assert interval_timing(pts, 80, 200, [])["40"]["eligible"]
    assert not interval_timing(pts, 80, 200, [110])["30"]["eligible"]


def test_no_gap_filling_and_no_fft_on_failed_clock():
    pts = (10*np.arange(240)).tolist()
    t = interval_timing(pts, 0, 240, [])
    x = np.cos(np.arange(240)*np.pi/8)
    assert analyze(x, t["30"])[0]["peak"]["frequency"] == 15
    assert "interpolated" not in analyze(x, t["30"])[0]["peak"]
    x[47] = np.nan
    assert analyze(x, t["30"])[1] is None
    pts[100] += 10
    bad = interval_timing(pts, 0, 240, [])
    assert analyze(np.ones(240), bad["30"])[1] is None
    with pytest.raises(ValueError):
        analyze(x[:40], t["30"])


def test_reject_corrupted_selection_and_existing_output(tmp_path):
    selection = tmp_path/"selection.json"
    selection.write_text("{}")
    digest = sha256(selection)
    assert read_sealed(selection, digest) == {}
    selection.write_text('{"changed":true}')
    with pytest.raises(ValueError):
        read_sealed(selection, digest)
    with pytest.raises(FileExistsError):
        run_pair(tmp_path, tmp_path, digest, tmp_path)
    assert selection.read_text() == '{"changed":true}'
