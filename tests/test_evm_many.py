import numpy as np
import pytest


@pytest.mark.parametrize("weights,pad", [((0., .5), 0), ((1., 0., .33), 120), ((0.,), 0)])
def test_shared_coefficients_are_filtered_once_and_pictures_are_independent(monkeypatch, weights, pad):
    from src import evm
    from src.evm_validation import BAND, FPS

    video = np.random.default_rng(7).random((245, 13, 17), dtype=np.float32)
    original = video.copy()
    gains = (5, 0, 1, 2, 10)
    options = dict(weights=weights, pad=pad, batch=64)
    expected = [evm.amplify(video, FPS, BAND, g, **options) for g in gains]
    calls = []
    filter_level = evm.bandpass

    def counted(*args, **kwargs):
        calls.append(1)
        return filter_level(*args, **kwargs)

    monkeypatch.setattr(evm, "bandpass", counted)
    results = list(evm.amplify_many(video, FPS, BAND, gains, **options))
    assert len(calls) == np.count_nonzero(weights)
    assert [a for a, _, _ in results] == list(gains)
    for (_, image, _), reference in zip(results, expected):
        np.testing.assert_array_equal(image, reference)
        image.fill(0)
    np.testing.assert_array_equal(video, original)


@pytest.mark.parametrize("gains", [(), (0, -1), (1, np.nan)])
def test_validate_all_gains_before_first_output(gains):
    from src.evm import amplify_many
    from src.evm_validation import BAND, FPS

    with pytest.raises(ValueError):
        next(amplify_many(np.zeros((240, 9, 9), np.float32), FPS, BAND, gains))
