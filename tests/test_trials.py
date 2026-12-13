import numpy as np
import pytest

from src.trials import Case, simulate, evaluate, negative_checks


@pytest.mark.parametrize("case", [
    Case("area", family="area", amplitude=.2),
    Case("oblique", angle=45, sign=-1, noise=1),
    Case("independent", camera=.7, frequency=8, noise=1),
])
def test_independent_truth_and_reproducibility(case):
    data = simulate(case)
    np.testing.assert_array_equal(data, simulate(case))
    result = evaluate(case, data, .02, control=np.zeros(len(data)))
    assert result["detected"] and result["passed"]
    assert result["rmse_px"] <= .10
    assert result["valid_fraction"] == 1


def test_no_relative_motion():
    case = Case("common", camera=.7, amplitude=0, noise=2)
    result = evaluate(case, simulate(case), .02, control=np.zeros(2*case.fs))
    assert result["passed"] and not result["detected"]
    assert result["rms_px"] <= .05 and result["raw_rms_px"] > .45


def test_reject_invalid_and_nonfinite():
    assert all(negative_checks().values())
    with pytest.raises(ValueError):
        simulate(Case("alias", frequency=80))
    case = Case("lost")
    data = simulate(case)
    data[20, 2] = np.nan
    assert not evaluate(case, data, .02, control=np.zeros(len(data)))["passed"]


def test_static_brightness_when_geometry_moves_and_raw_recovery():
    case = Case("global", camera=.7, amplitude=0)
    data = simulate(case)
    assert np.ptp(data[:, 5]) == 0
    data[:, 2:4] = 0
    assert not evaluate(case, data, .02, control=np.zeros(len(data)))["passed"]


def test_damped_amplitude_uses_same_window_on_truth():
    case = Case("damped", decay=1)
    result = evaluate(case, simulate(case), .02, control=np.zeros(2*case.fs))
    assert result["amplitude_error_px"] < .05


def test_separate_control_can_veto_a_peak():
    case = Case("own")
    data = simulate(case)
    assert not evaluate(case, data, .02, control=data[:, 2])["detected"]
