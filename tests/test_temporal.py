import numpy as np
import pytest


@pytest.mark.parametrize("n", [480, 481])
def test_temporal_axis_phase_even_and_odd(n):
    from src.temporal import Band, bandpass

    t = np.arange(n)/120
    signal = np.cos(2*np.pi*5*t + .2)
    stack = np.stack([signal, np.sin(2*np.pi*15*t), np.ones(n)], axis=1)
    result = bandpass(stack.astype(np.float32), 120, Band(4, 6, .5), pad=120)
    assert result.shape == stack.shape and result.dtype == np.float32
    center = slice(120, 360)
    coef = 2*np.mean(result[center, 0]*np.exp(-2j*np.pi*5*t[center]))
    assert .95 <= abs(coef) <= 1.05
    assert abs(np.angle(coef*np.exp(-.2j))) <= .05
    assert np.sqrt(2*np.mean(result[center, 1]**2)) <= .05
    assert np.abs(result[:, 2]).max() <= 1e-5


def test_raised_cosine_matches_analytical_transition():
    from src.temporal import Band

    response = Band(4, 6, .5).response(480, 120)
    np.testing.assert_allclose(response[[0, 14, 15, 16, 24, 25, 26]],
                               [0, 0, .5, 1, 1, .5, 0], rtol=0, atol=1e-12)


def test_reflection_reduces_wraparound_and_respects_reversal():
    from src.temporal import Band, bandpass

    signal = np.ones((480, 1), np.float32)
    signal[:14] = 0
    band = Band(4, 6, .5)
    direct = bandpass(signal, 120, band)
    padded = bandpass(signal, 120, band, pad=120)
    reversed_result = bandpass(signal[::-1], 120, band, pad=120)[::-1]
    assert np.linalg.norm(padded[-30:]) < .2*np.linalg.norm(direct[-30:])
    np.testing.assert_allclose(reversed_result, padded, atol=1e-5, rtol=0)


@pytest.mark.parametrize("config", [(0, 6, .5), (4, 60, .5), (6, 4, .5), (4, 6, 0),
                                    (np.nan, 6, .5)])
def test_invalid_temporal_bands_fail(config):
    from src.temporal import Band

    with pytest.raises(ValueError):
        Band(*config).response(480, 120)


def test_temporal_rejects_short_sequences_even_when_padded_and_missing_samples():
    from src.temporal import Band, bandpass

    band = Band(4, 6, .5)
    with pytest.raises(ValueError):
        bandpass(np.ones(120, np.float32), 120, band, pad=119)
    with pytest.raises(ValueError):
        bandpass(np.ones((2, 480), np.float32), 120, band)
    signal = np.ones((480, 2), np.float32)
    signal[9, 1] = np.nan
    with pytest.raises(ValueError):
        bandpass(signal, 120, band)


def test_batching_matches_full_fft_and_float64_reference():
    from src.temporal import Band, bandpass

    signal = np.random.default_rng(7).normal(size=(481, 9, 7)).astype(np.float32)
    band = Band(4, 6, .5)
    one = bandpass(signal, 120, band, pad=60, batch=11)
    whole = bandpass(signal, 120, band, pad=60, batch=999)
    reference = bandpass(signal.astype(np.float64), 120, band, pad=60, batch=999)
    np.testing.assert_allclose(one, whole, atol=1e-5, rtol=0)
    np.testing.assert_allclose(one, reference, atol=1e-5, rtol=0)


def test_real_temporal_guards_agree_for_a_smooth_burst():
    from src.temporal import Band, bandpass

    t = np.arange(-360, 360)/120
    signal = (np.exp(-.5*(t/.38)**2)*np.cos(2*np.pi*5.2*t+.3)).astype(np.float32)
    band = Band(4, 6, .5)
    extended = bandpass(signal, 120, band)[240:480]
    short = bandpass(signal[120:-120], 120, band)[120:360]
    assert np.linalg.norm(short-extended)/np.linalg.norm(extended) <= .01
