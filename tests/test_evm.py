import cv2
import numpy as np
import pytest


def grating(wavelength=32, peak=.2, contrast=.3, noise=0, flicker=0):
    t = np.arange(480)/120
    d = peak*np.sin(2*np.pi*5*t)
    x = np.arange(128)
    row = .5 + contrast*np.cos(2*np.pi*(x[None, :] - d[:, None])/wavelength)
    row += flicker*np.sin(2*np.pi*5*t[:, None])
    video = np.repeat(row[:, None, :], 9, axis=1)
    video += noise*np.random.default_rng(7).normal(size=video.shape)
    return video.astype(np.float32), d


def apparent(video, wavelength):
    x = np.arange(video.shape[-1])
    coefficient = video.mean(axis=1) @ np.exp(-2j*np.pi*x/wavelength)
    return -np.angle(coefficient)*wavelength/(2*np.pi)


def tone(values):
    t = np.arange(len(values))/120
    return abs(2*np.mean(values*np.exp(-2j*np.pi*5*t)))


@pytest.mark.parametrize("remaining", [0, 1])
def test_zero_correction_through_filtered_pyramid(remaining):
    from src.evm import _filtered_details, _synthesize, configuration
    from src.temporal import Band

    video, _ = grating()
    original = video.copy()
    band = Band(4, 6, .5)
    sizes = configuration(video.shape, 120, band, 0, (0, .5, 1), 0, 128)
    active = {1: .5, 2: 1.}
    stages = set()
    details = _filtered_details(video, sizes, active, 120, band, 0, 128, stages.add, {})
    for level in active:
        trace = details[level][:, 0, 1]
        assert tone(trace) > 1e-5
        assert abs(trace.mean()) < 1e-5
    result = _synthesize(video, sizes, active, details, 0, remaining, stages.add)
    assert {"pyramid", "fft", "reconstruction"} <= stages
    np.testing.assert_array_equal(video, original)
    assert np.max(np.abs(result-original)) <= 1e-5


@pytest.mark.parametrize("alpha", [0, 1, 2, 5, 10])
def test_uniform_linear_gain_on_known_translation(alpha):
    from src.evm import amplify, clipping
    from src.temporal import Band

    video, d = grating()
    out = amplify(video, 120, Band(4, 6, .5), alpha, weights=(1,)*4)
    assert out.dtype == np.float32
    if alpha == 0:
        np.testing.assert_array_equal(out, video)
    assert abs(tone(apparent(video, 32)) - .2) <= 1e-5
    gain = tone(apparent(out, 32))/tone(d)
    assert abs(gain/(1+alpha)-1) <= .15
    assert np.argmax(abs(np.fft.rfft(apparent(out, 32)))) == 20
    assert clipping(out)["fraction"] == 0


def test_fine_texture_is_attenuated_more_than_coarse_texture():
    from src.evm import amplify
    from src.temporal import Band

    gains = []
    for wavelength in (4, 8, 32):
        video, d = grating(wavelength, peak=.1)
        out = amplify(video, 120, Band(4, 6, .5), 5)
        gains.append(tone(apparent(out, wavelength))/tone(d))
    assert 1 <= gains[0] < gains[1] < gains[2] < 6


def test_static_texture_is_preserved_and_noise_is_amplified_in_band():
    from src.evm import amplify, clipping
    from src.temporal import Band

    band = Band(4, 6, .5)
    static, _ = grating(peak=0)
    clean = amplify(static, 120, band, 10)
    np.testing.assert_allclose(clean, static, atol=1e-5, rtol=0)
    noisy, _ = grating(peak=0, noise=.007)
    result = amplify(noisy, 120, band, 10)
    assert np.std(result-static) > np.std(noisy-static)
    assert clipping(result)["fraction"] == 0


def test_flicker_causes_clipping_without_geometric_motion():
    from src.evm import amplify, clipping, linearity
    from src.temporal import Band

    video, d = grating(peak=0, contrast=.36)
    uniform, _ = grating(peak=0, contrast=.36, flicker=.12)
    # Spatially uniform flicker stays in the preserved residual.
    np.testing.assert_allclose(amplify(uniform, 120, Band(4, 6, .5), 10), uniform, atol=1e-5)
    video += .12 * np.sin(2*np.pi*5*np.arange(480)[:, None, None]/120) * np.cos(2*np.pi*np.arange(128)/32)
    before = clipping(video)
    after = clipping(amplify(video, 120, Band(4, 6, .5), 10))
    assert before["fraction"] == 0
    assert after["below"] > 0 and after["above"] > 0
    assert linearity(d, 10, 32)


def test_linearity_uses_peak_and_strict_boundary():
    from src.evm import linearity

    assert linearity([0, .2, -.2, 0], 10, 32)
    assert not linearity(np.r_[np.zeros(479), .5], 10, 32)
    assert not linearity([.5], 7, 32)


def test_linearity_handles_signed_minimum_without_overflow():
    from src.evm import linearity

    assert not linearity(np.array([-128, 0], dtype=np.int8), 10, 32)
    with pytest.raises(ValueError):
        linearity([.1j], 1, 32)


def test_large_translation_gain_departs_from_nominal():
    from src.evm import amplify, linearity
    from src.temporal import Band

    video, d = grating(peak=3)
    out = amplify(video, 120, Band(4, 6, .5), 10, weights=(1,)*4)
    assert not linearity(d, 10, 32)
    assert abs(tone(apparent(out, 32))/tone(d)/11-1) > .15


def test_flicker_evidence_does_not_assign_a_motion_frequency():
    from src.evm_evidence import _gain_case, _grating

    class Progress:
        record = staticmethod(lambda _: None)

    video, truth = _grating(peak=0, flicker=.18)
    observation = _gain_case(video, truth, 32, 10, (1,)*4, Progress())
    assert observation["clipping"]["fraction"] > 0
    assert observation["apparent_gain"] is None
    assert observation["output_peak_hz"] is None


@pytest.mark.parametrize("alpha,weights", [(-1, (1,)), (np.nan, (1,)), (0, (1.1,)), (0, ())])
def test_evm_rejects_invalid_configuration(alpha, weights):
    from src.evm import amplify
    from src.temporal import Band

    with pytest.raises(ValueError):
        amplify(np.ones((480, 9, 9), np.float32), 120, Band(4, 6, .5), alpha, weights=weights)


@pytest.mark.parametrize("bad", [np.nan, np.inf, -.1, 1.1])
def test_gain_zero_does_not_bypass_validation(bad):
    from src.evm import amplify
    from src.temporal import Band

    frames = np.ones((480, 9, 9), np.float32)
    frames[0, 0, 0] = bad
    with pytest.raises(ValueError):
        amplify(frames, 120, Band(4, 6, .5), 0)


def test_export_verifies_lossless_sequence_and_preserves_odd_crop(tmp_path):
    from src.evm import export

    path = tmp_path/"crop.avi"
    expected = np.arange(4*7*9, dtype=np.uint8).reshape(4, 7, 9)
    report = export(path, expected.astype(np.float32)/255, 120)
    assert report["source_size"] == [9, 7]
    assert report["encoded_size"] == [10, 8]
    capture = cv2.VideoCapture(str(path))
    try:
        for frame in expected:
            ok, actual = capture.read()
            assert ok
            np.testing.assert_array_equal(actual[:7, :9, 0], frame)
        assert not capture.read()[0]
    finally:
        capture.release()
    with pytest.raises(FileExistsError):
        export(path, expected.astype(np.float32)/255, 120)
