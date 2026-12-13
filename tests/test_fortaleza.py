import numpy as np
import pytest


@pytest.fixture
def published_grid():
    from src.consolidation import OLD, read

    rows = read(OLD/"gains.csv")
    for row in rows:
        row["linear"] = row["linear"] == "True"
        for key in ("alpha", "peak", "frequency", "wavelength", "gain", "frequency_hz",
                    "max_change", "clipping"):
            row[key] = float(row[key]) if row[key] else None
    return rows


def test_exact_synthetic_grid(published_grid):
    from collections import Counter
    from src.evm_validation import grid_failures

    assert not grid_failures(published_grid)
    assert Counter(r["status"] for r in published_grid) == {"pass": 58, "control": 10, "limit": 2}
    for row in published_grid:
        original = row["status"]
        row["status"] = "limit" if original != "limit" else "pass"
        assert grid_failures(published_grid), (row["name"], row["alpha"])
        row["status"] = original


def test_grid_rejects_missing_duplicate_unknown_and_swapped_controls(published_grid):
    from src.evm_validation import grid_failures

    rows = published_grid
    assert grid_failures(rows[:-1])
    assert grid_failures(rows + [rows[0]])
    assert grid_failures(rows[:-1] + [rows[-2]])
    assert grid_failures(rows[:-1] + [dict(rows[-1], name="extra")])
    rows[0]["status"], rows[-1]["status"] = "control", "pass"
    assert grid_failures(rows)


@pytest.mark.parametrize("alpha,change", [
    (5, dict(clipping=.001)), (10, dict(clipping=0)), (10, dict(clipping=1)),
    (5, dict(gain=None)), (5, dict(gain=1)), (10, dict(frequency_hz=12)),
    (10, dict(peak=2)), (5, dict(linear=True)), (10, dict(status="fail")),
])
def test_expected_limit_cannot_mask_another_failure(published_grid, alpha, change):
    from src.evm_validation import grid_failures

    row = next(r for r in published_grid if r["name"] == "large" and r["alpha"] == alpha)
    row.update(change)
    assert grid_failures(published_grid)


def test_known_translation_and_frequency_are_recovered_independently():
    from src.evm_validation import Case, render, measure

    case = Case("tone", 21.5, .2, 16)
    video, truth = render(case)
    row, trace = measure(case, video, video, truth, 0)
    assert row["frequency_hz"] == 21.5
    assert row["gain"] == pytest.approx(1)
    assert row["amplitude_error_px"] < 1e-5
    np.testing.assert_allclose(trace, truth[240:-240], atol=1e-5)


def test_static_noise_never_supplies_gain_denominator():
    from src.evm_validation import Case, render, measure

    case = Case("still", peak=0, noise=.01)
    frames, truth = render(case)
    row, _ = measure(case, frames, frames, truth, 5)
    assert row["gain"] is None and row["frequency_hz"] is None
    assert row["motion_rms_px"] > 0


def test_large_motion_cannot_pass_even_with_zero_gain_error():
    from src.evm_validation import Case, measure, render

    case = Case("large", peak=2, wavelength=16)
    frames, truth = render(case)
    row, _ = measure(case, frames, frames, truth, 0)
    assert not row["linear"]
    assert row["status"] == "limit"


def test_clipping_inside_linear_bound_is_a_failure_even_for_large_case():
    from src.evm_validation import Case, measure, render

    case = Case("large", peak=1)
    frames, truth = render(case)
    output, _ = render(Case("ideal", peak=2))
    output[240, 0, 0] = 1.01
    row, _ = measure(case, frames, output, truth, 1)
    assert row["linear"] and row["clipping"] > 0
    assert row["gain"] == pytest.approx(2, abs=1e-3)
    assert row["status"] == "fail"


def test_temporal_comparison_includes_entire_useful_interval():
    from src.ruler_study import sensitivity

    extended = np.ones((240, 2, 3))
    short = extended.copy()
    short[0] += .2
    assert sensitivity(short, extended)["relative"] == pytest.approx(.2/np.sqrt(240))
    assert not sensitivity(short, extended)["passed"]
    assert sensitivity(extended, extended)["passed"]
    with pytest.raises(ValueError):
        sensitivity(short[:-1], extended)
    assert sensitivity(np.zeros_like(short), np.zeros_like(short))["passed"]


def test_impulse_tail_decreases_without_changing_passband():
    from src.ruler_study import impulse

    response = impulse()
    assert response[30] > response[60] > response[120] > response[240] > 0


def test_context_excludes_occlusion_and_requires_valid_background():
    from src.ruler_study import screen

    a = np.ones(100)
    f = np.ones(100)
    light = np.full(100, 160.)
    assert screen(a, f, light, 10)["valid"]
    light[-1] = 100
    assert not screen(a, f, light, 10)["valid"]
    light[-1] = 160
    f[0] = np.nan
    assert not screen(a, f, light, 10)["valid"]


def test_movie_labels_fit_inside_frame():
    from src.evm_comparison import _frame

    panels = [(alpha, np.zeros((480, 128)), np.zeros(480), alpha+1) for alpha in (0, 5, 10)]
    frame = _frame(panels, 479)
    assert np.all(frame[:, -12:] == frame[0, 0])


def test_active_detail_suppresses_fine_and_coarse_textures():
    from src.ruler_study import spatial_response

    transfer = spatial_response()
    assert 0 < transfer[4] < transfer[8] < .5
    assert transfer[64] < transfer[32] < transfer[16] < transfer[8]
