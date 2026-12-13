import numpy as np
import pytest
from scipy.signal import periodogram

from src.spectral import spectrum, dominant, band_rms, separated


@pytest.mark.parametrize("n", [239, 240, 481])
def test_parseval_periodic_hann_and_scipy(n):
    x = np.random.default_rng(7).normal(size=n)+20
    s = spectrum(x, 120)
    w = np.hanning(n+1)[:-1]
    assert s.coherent_gain == pytest.approx(.5)
    power = np.sum((w*(x-x.mean()))**2)/np.sum(w*w)
    assert s.psd.sum()*s.df == pytest.approx(power, rel=1e-5)
    f, p = periodogram(x, 120, window=w)
    np.testing.assert_allclose(s.freq, f)
    np.testing.assert_allclose(s.psd, p, atol=1e-15)
    factor = 2 if n % 2 else 1
    assert s.amplitude[-1] == pytest.approx(factor*abs(np.fft.rfft(w*(x-x.mean()))[-1])/w.sum())


def test_analytic_vector_c3():
    x = 20+.7*np.sin(2*np.pi*5*np.arange(240)/120)
    s = spectrum(x, 120)
    assert s.df == .5
    assert s.rms == pytest.approx(.7/np.sqrt(2))
    assert s.ptp == pytest.approx(1.4)
    assert s.amplitude[10] == pytest.approx(.7, abs=1e-6)
    assert s.psd[10] == pytest.approx(49/150)
    assert band_rms(s, 10)**2 == pytest.approx(.245)
    assert dominant(s, 30).k == 10


def test_dc_nyquist_last_and_alias():
    x = np.arange(240)
    assert spectrum((-1.)**x, 120).amplitude[-1] == pytest.approx(1)
    assert spectrum(np.cos(2*np.pi*x/240), 120).amplitude[0] == pytest.approx(.5)
    alias = spectrum(np.sin(2*np.pi*80*x/120), 120)
    assert dominant(alias, 50).frequency == 40
    with pytest.raises(ValueError):
        dominant(alias, 60)


@pytest.mark.parametrize("fs", [120, 240])
@pytest.mark.parametrize("f", [5.2, 5.25, 8.85])
def test_off_bin(fs, f):
    t = np.arange(2*fs)/fs
    s = spectrum(.7*np.sin(2*np.pi*f*t+.4), fs)
    peak = dominant(s, 30)
    assert abs(peak.frequency-f) <= s.df/2
    assert abs(peak.interpolated-f) < .05*s.df
    assert s.amplitude[peak.k] < .7


def test_no_detection_and_strict_separation():
    assert dominant(spectrum(np.ones(120), 120), 30) is None
    assert not separated(.3, .1, .01, .01)
    assert separated(.31, .1, .01, .01)
    assert not separated(.5, .1, .01, None)
    assert not separated(.5, np.nan, .01, .1)


def test_linear_trend_and_damping():
    t = np.arange(480)/240
    x = np.exp(-t)*np.sin(2*np.pi*8*t)
    s = spectrum(x+3*t, 240, linear=True)
    assert dominant(s, 30).frequency == 8
    assert s.rms < .5
    assert spectrum(3*t, 240, linear=True).rms < 1e-12


@pytest.mark.parametrize("x,fs", [([1]*7, 10), (np.ones(100), np.inf), (np.ones(100), 0),
                                   ([0]*40+[np.nan], 120), ([1j]*30, 20), (None, 20)])
def test_invalid_data(x, fs):
    with pytest.raises(ValueError):
        spectrum(x, fs)


def test_masked_gap():
    x = np.ma.array(np.sin(np.arange(120)))
    x[24] = np.ma.masked
    with pytest.raises(ValueError):
        spectrum(x, 120)
