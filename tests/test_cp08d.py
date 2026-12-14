"""C1–C3 must fail closed when a numerical conversion would invent evidence."""
import numpy as np
import pytest

from src.ingest import cadence
from src.measurement import compensate, locate
from src.spectral import spectrum


def test_missing_pts_even_if_backing_ticks_are_regular():
    ticks = np.ma.array([0, 10, 20, 30], mask=[0, 1, 0, 0])
    assert cadence(ticks.data, 30)["eligible"]
    with pytest.raises(ValueError):
        cadence(ticks, 30)


@pytest.mark.parametrize("field", ["normal", "origin", "target", "reference"])
@pytest.mark.parametrize("invalid", [np.ma.array([0., 1.], mask=[1, 0]),
                                     np.array([2j, 1.])], ids=["masked", "complex"])
def test_invalid_coordinate_must_not_be_cast_away(field, invalid):
    frame = np.repeat([[40.] * 6 + [160.] * 6], 12, axis=0)
    n = (1., 0.)
    args = dict(normal=n, origin=(0., 0.), target=[0., 1.], reference=[0., 1.])
    args[field] = invalid
    with pytest.raises(ValueError):
        if field in ("normal", "origin"):
            # A 90° rotation of the test image keeps the hidden normal plausible.
            locate(frame.T if field == "normal" else frame, args["normal"], 1, args["origin"])
        else:
            compensate(args["target"], args["reference"], n, n, translation_verified=True)


def test_finite_values_with_unrepresentable_energy():
    with pytest.raises(ValueError):
        spectrum(np.tile([1e200, -1e200], 12), 120)


def test_real_position_and_motion_still_work():
    image = np.tile([20] * 10 + [120] * 10, (10, 1))
    n = (1, 0)
    assert locate(image, n, 1, (7, 3)).position == pytest.approx(16.5)
    t = np.arange(240)/120
    d = compensate(2 + .7*np.sin(10*np.pi*t), np.full(240, 2), n, n,
                   translation_verified=True)
    assert spectrum(d, 120).amplitude[10] == pytest.approx(.7, abs=1e-6)
