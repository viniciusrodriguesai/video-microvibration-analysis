import numpy as np
import pytest


def band(step=20, at=6):
    image = np.full((14, 12), 100, dtype=np.uint8)
    image[at:] += step
    return image


@pytest.mark.parametrize("axis,sign", [("y", 1), ("y", -1), ("x", 1), ("x", -1)])
def test_edge_orientation_and_polarity(axis, sign):
    from src.qualification import edge_quality
    frame = band()
    if axis == "x":
        frame = frame.T
    if sign == -1:
        frame = 255-frame
    q = edge_quality(frame, axis, sign)
    assert q["ok"] and q["index"] == 6 and q["contrast"] == 20
    assert not edge_quality(frame, axis, -sign)["ok"]
    assert not edge_quality(frame, "xy".replace(axis, ""), sign)["ok"]


@pytest.mark.parametrize("step,at,accepted", [(0, 6, False), (19, 6, False), (20, 3, True),
                                                (30, 2, False), (30, 12, False)])
def test_contrast_and_margin(step, at, accepted):
    from src.qualification import edge_quality
    assert edge_quality(band(step, at), "y", 1)["ok"] == accepted


def test_double_edge_oblique_and_noise():
    from src.qualification import edge_quality
    frame = band(60)
    frame[10:] = 130
    assert not edge_quality(frame, "y", 1)["ok"]
    assert not edge_quality(np.tril(np.full((24, 24), 100, np.uint8)), "y", 1)["ok"]
    frame = band(20)
    frame[:, ::2] += 10
    assert not edge_quality(frame, "y", 1)["ok"]
    with pytest.raises(ValueError):
        edge_quality(frame, "45deg", 1)


def test_eligibility_is_local_and_exclusive():
    from src.qualification import window
    # One duplicate at index 4 invalidates only windows containing it.
    pts = [0, 10, 20, 30, 40, 51, 60]
    assert window(pts, 1, 4, [4])["eligible"]
    assert not window(pts, 1, 5, [4])["eligible"]
    assert not window([0, 10, 30, 40], 0, 4, [])["eligible"]
    assert not window(pts, 4, 7, [], upper=40)["eligible"]
    for a,b in [(-1, 2), (5, 5), (0, 8)]:
        with pytest.raises(ValueError):
            window(pts, a, b, [])


def test_roi_identity_and_derived_view():
    from src.qualification import subbox
    data = np.arange(2*8*12).reshape(2, 8, 12)
    box = [101, 203, 5, 4]
    assert subbox(data, [100, 200, 12, 8], box)[1, 0, 0] == 133
    with pytest.raises(ValueError):
        subbox(data, [100, 200, 12, 8], [99, 200, 5, 2])
