import numpy as np
import pytest
from scipy.special import ndtr

from src.measurement import locate, compensate


def image(n, shift, polarity=1):
    y, x = np.indices((39, 45))
    distance = (x-22)*n[0] + (y-19)*n[1] - shift
    return 128 + polarity*140*(ndtr(distance/1.2)-.5)


@pytest.mark.parametrize("normal", [(1, 0), (0, 1), (1, 1), (-2, 1)])
@pytest.mark.parametrize("sign", [-1, 1])
def test_normal_signed_projection_and_time_reversal(normal, sign):
    n = np.array(normal)/np.linalg.norm(normal)
    offsets = [-3.2, -.18, 0, .25, 4.7]
    for displacement in offsets + offsets[::-1]:
        frame = image(n, displacement, sign)
        m = locate(frame, n, sign, (8, 10))
        assert m.valid and m.position == pytest.approx(n @ [30, 29]+displacement, abs=.06)
        assert not locate(frame, n, -sign).valid
        assert not locate(frame, (-n[1], n[0]), sign).valid


def test_moving_crop_origin():
    x = image((1, 0), .7)
    a = locate(x[:, 5:], (1, 0), 1, (5, 0))
    b = locate(x[:, :-3], (1, 0), 1)
    assert a.position == pytest.approx(b.position, abs=1e-6)


def step(at=8, height=100):
    return np.repeat((np.arange(24) >= at)[:, None], 18, axis=1)*height


@pytest.mark.parametrize("at,height,ok", [(2, 100, False), (3, 20, True), (9, 19, False),
                                           (22, 100, False), (9, 0, False)])
def test_loss_and_thresholds(at, height, ok):
    result = locate(step(at, height), (0, 1), 1)
    assert result.valid is ok
    assert (result.position is None) is (not ok)


@pytest.mark.parametrize("second", [-100, -50, 100])
def test_competing_edges(second):
    assert not locate(step()+step(16, second), (0, 1), 1).valid


def test_below_opposition_threshold_and_noise_limit():
    assert locate(step()+step(16, -49), (0, 1), 1).valid
    for noise, accepted in [(4, True), (5, False)]:
        f = step(height=20)+30+np.tile([noise, -noise], 9)
        assert locate(f, (0, 1), 1).valid is accepted


def test_bad_frames_and_geometry():
    for frame in [np.full((20, 20), np.nan), np.full((20, 20), np.inf), step(height=300)]:
        assert not locate(frame, (0, 1), 1).valid
    for normal in [(0, 0), (1, 1), (np.nan, 0)]:
        with pytest.raises(ValueError):
            locate(step(), normal, 1)


@pytest.mark.parametrize("amount,ok", [(49, True), (50, False)])
def test_reversal_before_main_transition(amount, ok):
    frame = amount-step(6, amount)+step(14, 100)
    assert locate(frame, (0, 1), 1).valid is ok


@pytest.mark.parametrize("delta,ok", [(2, True), (3, False)])
def test_middle_third_deformation(delta, ok):
    f = step()
    f[:, 6:12] = step(8+delta)[:, 6:12]
    assert locate(f, (0, 1), 1).valid is ok


def test_active_masks():
    frame = np.ma.array(step())
    frame[7, 1] = np.ma.masked
    assert not locate(frame, (0, 1), 1).valid
    x = np.ma.array([1., 2., 3.], mask=[0, 1, 0])
    with pytest.raises(ValueError):
        compensate(x, x, (0, 1), (0, 1), translation_verified=True)


def test_common_motion_requires_verified_geometry_and_equal_directions():
    x = np.sin(np.arange(120))
    y = np.cos(np.arange(120))
    n = (0, 1)
    np.testing.assert_allclose(compensate(x+y, x, n, n, translation_verified=True), y)
    with pytest.raises(ValueError):
        compensate(x, x, n, n)
    with pytest.raises(ValueError):
        compensate(x, x, n, (1, 0), translation_verified=True)
    with pytest.raises(ValueError):
        compensate(x, x[:-1], n, n, translation_verified=True)
