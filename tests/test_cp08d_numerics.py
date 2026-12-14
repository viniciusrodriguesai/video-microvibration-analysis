"""Independent anchors for the CP08D synthetic experiments."""
import numpy as np
import pytest


def test_impulse_singularities_and_symmetry():
    from docs.evidencias.fortaleza_08d.matematica.study import impulse
    n = np.arange(-61, 62)
    h = impulse(n)
    assert np.isfinite(h).all()
    assert h[61] == pytest.approx(.05)
    # For n=60 the raised cosine has a removable singularity.
    assert h[121] == pytest.approx(-1/120)
    np.testing.assert_array_equal(h, h[::-1])


def test_spatial_reference_is_not_identity():
    from docs.evidencias.fortaleza_08d.matematica.study import spatial
    a = np.zeros((37, 49))
    a[16, 24] = 1
    assert spatial(a)[16, 24] > 0
    assert abs(spatial(np.ones_like(a))[16, 24]) < 1e-12


def test_first_harmonic_and_large_motion_are_distinct():
    from docs.evidencias.fortaleza_08d.matematica.study import translation
    row = translation(1., 10)
    assert row["harmonic_error"] < 1e-10
    assert not row["within_guide"]
    assert row["image_rmse"] > .01
    assert translation(.2, 0)["image_rmse"] == 0
