"""Small independent controls for the CP08B evidence generators."""
import numpy as np
import pytest


def test_tracking_cannot_pass_a_partial_series_or_hide_static_bias():
    from src.cp08b import edge_metrics

    truth = .2*np.sin(2*np.pi*np.arange(240)/24)
    shifted = edge_metrics(truth+1, truth)
    assert shifted["passed"] and shifted["bias_px"] == pytest.approx(1)
    assert shifted["rmse_px"] < 1e-14
    truth[100] = np.nan
    partial = edge_metrics(truth, np.zeros(240))
    assert not partial["passed"] and partial["rmse_px"] is None


def test_competing_steps_and_matched_rotation_have_different_outcomes():
    from src.cp08b import edge_trial

    competing = edge_trial("competition", .2)
    assert competing["valid"] == 0 and competing["passed"]
    rotated = edge_trial("rotated", .2)
    assert rotated["valid"] == 240 and rotated["passed"]


def test_louder_harmonic_wins_even_with_a_nonzero_fundamental():
    from src.cp08b import tones

    rows = list(tones())
    assert len(rows) == 27
    assert all(r["passed"] for r in rows)
    strongest = next(r for r in rows if r["case"] == "harmonic")
    assert strongest["peak_hz"] == 10
    assert strongest["band_rms"] == pytest.approx(1/np.sqrt(2))
    assert sum(r["case"] == "noise" for r in rows) == 10


@pytest.mark.parametrize("degrees", [0, 27])
def test_spatial_fit_recovers_both_signed_components(degrees):
    from src.cp08b_numeric import fit_motion

    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    y, x = np.indices((32, 32))
    expected = np.array([[0, 0], [-.31, .73], [.5, -.4]])
    stack = []
    for dx, dy in expected:
        u = c*(x-dx)+s*(y-dy)
        v = -s*(x-dx)+c*(y-dy)
        stack.append(.4+.2*np.cos(2*np.pi*u/16)+.1*np.cos(2*np.pi*v/16))
    np.testing.assert_allclose(fit_motion(np.array(stack), degrees), expected, atol=1e-12)


def test_cancellation_below_floor_still_counts_local_zeros():
    from src.cp08b_numeric import precision_metrics

    direct = np.array([2e-9, -1e-9], np.float32)
    recovered = (np.float32(.75)+direct)-np.float32(.75)
    tiny = precision_metrics(direct, recovered, direct.astype(float))
    assert tiny["lost"] == 2 and tiny["sub_relative"] is None and tiny["passed"]
    measurable = precision_metrics(direct*1e5, recovered, direct.astype(float)*1e5)
    assert measurable["sub_relative"] == pytest.approx(1)
    assert not measurable["passed"]


def test_reference_has_half_amplitude_at_both_transition_midpoints():
    from src.cp08b_numeric import reference
    from src.pyramid import laplacian

    # One detail, no upsampling. Each input frequency has known transfer.
    phase = 2*np.pi*np.arange(120)/60
    frame = np.eye(9)
    wave = np.sin(3.5*phase)+np.sin(5*phase)+np.sin(6.5*phase)+np.sin(8*phase)
    stack = wave[:, None, None]*frame
    expected = .5*np.sin(3.5*phase)+np.sin(5*phase)+.5*np.sin(6.5*phase)
    np.testing.assert_allclose(reference(stack, (1,), 0),
                               expected[:, None, None]*laplacian(frame, 1)[0], atol=1e-12)


def test_benchmark_rejects_pixel_drift_even_if_median_is_faster():
    from src.cp08b_benchmark import summarize

    rows = [dict(mode=mode, trial=i, elapsed_s=i+1, private_mib=80, digest="a",
                 max_error=0.) for mode in ("shared", "single") for i in range(6)]
    result = summarize(rows)
    assert result["passed"] and result["shared"]["median_s"] == 4
    assert result["single"]["mad_s"] == 1
    rows[3]["digest"] = "b"
    assert not summarize(rows)["passed"]
    assert not summarize(rows[1:])["passed"]


def test_local_shadow_on_static_geometry_is_a_failed_control():
    from src.cp08b import edge_trial

    row = edge_trial("shadow", 0)
    assert row["valid"] == 240 and not row["passed"]
    assert row["rms_error_px"] > .05 and row["peak_hz"] == 5


def test_same_phase_protected_core_survives_recropping():
    from types import SimpleNamespace
    from src.cp08b_numeric import core_results, fit_motion, texture

    monitor = SimpleNamespace(record=lambda stage: None)
    video = texture(27)
    original = video[:, 48:80, 48:80]
    expected = .15*np.sin(np.pi*np.arange(120)/6)
    direction = np.array([.6, .8])
    np.testing.assert_allclose(fit_motion(original, 27), expected[:, None]*direction, atol=1e-5)
    enlarged = dict(core_results(video, 3, 7, 40, monitor))
    assert set(enlarged) == {5, 10}
    for alpha, core in core_results(video, 3, 7, 32, monitor):
        np.testing.assert_allclose(core, enlarged[alpha], atol=1e-5, rtol=0)
        trace = fit_motion(core, 27) @ direction
        gain = trace @ expected / (expected @ expected)
        assert abs(gain/(1+alpha)-1) <= .15


def test_odd_reflected_shared_outputs_against_spatial_first_reference():
    from src.cp08b_numeric import reference
    from src.evm import amplify_many
    from src.temporal import Band

    frames = np.random.default_rng(3).random((181, 9, 13), dtype=np.float32)
    delta = reference(frames, (0., .5, 1.), 60)
    results = amplify_many(frames, 60, Band(4, 6, 1), (5, 10), weights=(0., .5, 1.), pad=60)
    for gain, result, _ in results:
        np.testing.assert_allclose(result, frames+gain*delta, atol=1e-5, rtol=0)


def test_archived_grids_preserve_negatives_support_and_precision():
    import csv
    from itertools import product
    from pathlib import Path

    base = Path("docs/evidencias/fortaleza_08b/synthetic")

    def records(name):
        with (base/f"{name}.csv").open(encoding="utf8") as stream:
            return list(csv.DictReader(stream))

    edges = records("edges")
    assert len(edges) == 23 and sum(r["passed"] == "False" for r in edges) == 10
    spatial = records("spatial")
    keys = [(int(r["degrees"]), int(r["phase_y"]), int(r["phase_x"]),
             int(r["margin"]), int(r["alpha"])) for r in spatial]
    assert sorted(keys) == list(product([0, 27], range(8), range(8), [0, 32], [5, 10]))
    for r in spatial:
        if r["margin"] == "0":
            assert r["passed"] == "stress"
        else:
            assert r["passed"] == "True" and float(r["crop_max"]) <= 1e-5
            assert float(r["clipping"]) == 0 and abs(float(r["peak_hz"])-5) <= .25
            assert abs(float(r["gain"])/(1+int(r["alpha"]))-1) <= .15
    precision = records("precision")
    assert len(precision) == 24
    for r in precision:
        assert 0 <= int(r["lost"]) <= int(r["nonzero"]) <= int(r["samples"])
        for method in ("direct", "sub"):
            assert float(r[method+"_max"]) <= 1e-5
            if float(r["ref_rms"]) > 1e-5:
                assert float(r[method+"_relative"]) <= .01
            else:
                assert not r[method+"_relative"]
