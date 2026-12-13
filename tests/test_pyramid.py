import numpy as np
import pytest


@pytest.mark.parametrize("shape", [(128, 192), (127, 191)])
@pytest.mark.parametrize("pattern", ["constant", "impulse", "ramp", "noise"])
def test_signed_pyramid_reconstructs_odd_and_even_shapes(shape, pattern):
    from src.pyramid import gaussian, laplacian, reconstruct

    h, w = shape
    if pattern == "constant":
        image = np.full(shape, 0.375, np.float32)
    elif pattern == "impulse":
        image = np.zeros(shape, np.float32)
        image[0, 0] = image[-1, -1] = 1
    elif pattern == "ramp":
        image = np.broadcast_to(np.linspace(0, 1, w, dtype=np.float32), shape)
    else:
        image = np.random.default_rng(19).random(shape, dtype=np.float32)
    g = gaussian(image, 3)
    pyramid = laplacian(image, 3)
    assert len(g) == len(pyramid) == 4
    for i, (level, smooth) in enumerate(zip(pyramid, g)):
        assert level.shape == smooth.shape == tuple((s + 2**i - 1)//2**i for s in (h, w))
        assert level.dtype == np.float32
    np.testing.assert_array_equal(pyramid[-1], g[-1])
    if pattern == "constant":
        assert max(np.abs(level).max() for level in pyramid[:-1]) <= 1e-5
    else:
        assert pyramid[0].min() < -1e-4 and pyramid[0].max() > 1e-4
    np.testing.assert_allclose(reconstruct(pyramid), image, atol=1e-5, rtol=0)


def test_pyramid_rejects_impossible_depth_and_nonfinite_data():
    from src.pyramid import laplacian, reconstruct

    with pytest.raises(ValueError):
        laplacian(np.ones((3, 3), np.float32), 3)
    with pytest.raises(ValueError):
        laplacian(np.full((5, 5), np.nan, np.float32), 1)
    with pytest.raises(ValueError):
        reconstruct([np.ones((7, 9), np.float32), np.ones((2, 5), np.float32)])
