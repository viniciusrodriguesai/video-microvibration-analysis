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


def ruler_pair(control_fs=240):
    results, spectra = {}, {}
    for clip, fs in (("R7274", 240), ("R7273", control_fs)):
        results[clip] = {}
        for name in ("tardia", "central", "cauda", "contexto", "guarda_cauda"):
            timing = dict(n=240, eligible=True, fps=fs, upper_file_hz=30)
            report, spec = analyze(np.sin(2*np.pi*np.arange(240)/12), timing)
            results[clip][name] = {"channels": {"A": report, "F": report.copy()}}
            spectra[clip, name] = {"A": spec, "F": spec}
    return results, spectra


def test_ruler_unequal_cadence_only_compares_cycles_per_frame():
    from src.experiment import _comparisons

    result = _comparisons(*ruler_pair(239.9))["tardia_tardia"]
    assert result["comparison_unit"] == "cycles_per_frame"
    assert result["cycles_per_frame"] == 20/240
    assert result["file_hz"] != result["control_file_hz"]
    assert not result["same_file_grid"] and not result["detection"]
    assert result["exploratory"] and not result["compensation"]
    equal = _comparisons(*ruler_pair())["tardia_tardia"]
    assert equal["same_file_grid"] and equal["comparison_unit"] == "file_hz"


@pytest.mark.parametrize("fault", ["odd", "shift", "unit", "clock", "peak", "channel_fs",
                                  "missing", "null", "missing_fps", "absent_result"])
def test_ruler_blocks_incompatible_spectra(fault):
    from src.experiment import _comparisons
    from src.spectral import spectrum

    results, spectra = ruler_pair()
    channel = results["R7273"]["tardia"]["channels"]["F"]
    control = spectra["R7273", "tardia"]
    if fault == "odd":
        control["A"] = control["F"] = spectrum(np.ones(241), 240)
    elif fault == "shift":
        control["F"].freq[21] += .01
    elif fault == "unit":
        channel["unit"] = "gray"
    elif fault == "clock":
        channel["frequency_unit"] = "physical_hz"
    elif fault == "peak":
        results["R7274"]["tardia"]["channels"]["A"]["peak"]["frequency"] += .1
    elif fault == "channel_fs":
        control["F"] = spectrum(np.ones(240), 120)
    elif fault == "null":
        spectra["R7274", "tardia"]["A"] = None
    elif fault == "missing_fps":
        del results["R7273"]["tardia"]["channels"]["A"]["fps"]
    elif fault == "absent_result":
        del results["R7273"]["tardia"]
    else:
        del spectra["R7273", "tardia"]
    result = _comparisons(results, spectra)["tardia_tardia"]
    assert result["blocked"] and "rms_band_px" not in result
