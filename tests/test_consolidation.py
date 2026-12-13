import numpy as np
import pytest


def test_asymmetric_guard_uses_only_core_as_light_reference():
    from src.ruler_study import screen

    a = np.ones(30)
    light = np.full(30, 150.)
    light[15:25] = 159
    light[-1] = 140
    assert screen(a, a, light, 15, 5)["light_alerts"] == 1
    with pytest.raises(ValueError):
        screen(a, a, light, 15, 15)


def test_guards_double_without_crossing_intervention():
    from src.field_study import designs

    for start, stop, left, right in designs(960, 1440):
        assert stop-start == 480
        assert stop+2*right <= 1542
        assert start-2*left >= 576


def test_geometry_uses_outer_edge_and_post_normal():
    from src.field_study import geometry

    y, x = np.indices((64, 210))
    frame = np.where(x > 90+.39*y, 200, 50)
    box, n = geometry(frame, "post")
    assert abs(n @ [.39, 1]) < .03
    assert box[0]+box[2]//2 == pytest.approx(103, abs=2)
    housing = np.full((96, 88), 210.)
    housing[:, :40] = 50
    housing[:, 30:45] = 140
    box, n = geometry(housing, "housing")
    assert box[0] < 45 < box[0]+box[2]
    with pytest.raises(ValueError):
        geometry(np.ones_like(frame), "post")


def test_gap_or_bad_timing_blocks_entire_spectrum():
    from src.field_study import describe

    signal = np.sin(2*np.pi*np.arange(480)/12)
    assert describe(signal, 240)["k"] == 40
    assert describe(signal, None)["k"] is None
    signal[0] = np.nan
    assert describe(signal, 240)["k"] is None


def test_fan_contrast_cannot_certify_mechanical_motion():
    from src.field_study import contrast, describe
    from src.spectral import spectrum

    records = {}
    for size in (240, 480):
        for key in "SFLPW":
            trace = np.sin(2*np.pi*np.arange(size)/12) * (1 if key in "SP" else .01)
            records["V7283", key, size] = describe(trace, 240), spectrum(trace, 240)
        records["V7280", "S", size] = {}, spectrum(trace, 240)
    rows = list(contrast(records))
    assert len(rows) == 2 and all(r["above_3x"] and r["stable"] and not r["G6"] for r in rows)
    records["V7280", "S", 240] = {}, None
    assert not next(contrast(records))["above_3x"]


def test_report_keeps_tracking_losses_and_nonlinear_cases_separate():
    from src.consolidation import comparison

    rows = list(comparison())
    assert [int(r["alpha"]) for r in rows] == [0, 1, 2, 5, 10]
    assert all(r["large_status"] == "limit" for r in rows[-2:])
    assert rows[-1]["rejected_ruler_lost"] == "58"
    assert not rows[-1]["rejected_ruler_rms_px"]
    assert all(float(r["synthetic_hz"]) == 20 for r in rows)
