"""Independent motion and arithmetic checks on bounded synthetic crops."""
import numpy as np

from . import evm
from .acquisition import memory
from .evm_evidence import _rms
from .pyramid import laplacian, reconstruct
from .spectral import band_rms, dominant, spectrum
from .temporal import Band

FPS = 60
BAND = Band(4, 6, 1)
WAVE = np.sin(2*np.pi*5*np.arange(120)/FPS)
DIRECTION = np.array([.6, .8])
WEIGHTS = (1.,)*3


def reference(stack, weights, pad):
    """Unit correction. Synthesize first, then project onto real Fourier bases.

    Shares OpenCV's spatial operators. No production FFT, mask or buffer reuse.
    """
    spatial = np.empty(stack.shape, np.float64)
    for i, frame in enumerate(stack):
        *details, residual = laplacian(frame.astype(float), len(weights))
        levels = [w*d for w, d in zip(weights, details, strict=True)]
        spatial[i] = reconstruct([*levels, np.zeros_like(residual)])
    frames = np.pad(np.arange(len(stack)), pad, mode="reflect")
    n = len(frames)
    bins = np.arange(1, n//2+1)
    f = bins*FPS/n
    keep = (3 < f) & (f < 7)
    phase = 2*np.pi*np.outer(np.arange(n), bins[keep])/n
    taper = np.minimum(1., np.minimum(f[keep]-3, 7-f[keep]))
    weights_f = (1-np.cos(np.pi*taper))/n
    kernel = sum((basis[pad:pad+len(stack)]*weights_f) @ basis.T
                 for basis in (np.cos(phase), np.sin(phase)))
    return (kernel @ spatial[frames].reshape(n, -1)).reshape(stack.shape)


def precision_metrics(direct, sub, ref):
    ref_rms = _rms(ref)
    result = dict(samples=ref.size, ref_rms=ref_rms, nonzero=np.count_nonzero(direct),
                  lost=np.count_nonzero((direct != 0) & (sub == 0)),
                  cancellation_max=np.max(np.abs(sub.astype(float)-direct)),
                  cancellation_rms=_rms(sub.astype(float)-direct))
    passed = True
    for name, estimate in (("direct", direct), ("sub", sub)):
        error = estimate-ref
        rms = _rms(error)
        relative = rms/ref_rms if ref_rms > 1e-5 else None
        peak = np.max(np.abs(error))
        result.update({name+"_rms": rms, name+"_max": peak, name+"_relative": relative})
        passed = passed and peak <= 1e-5 and (relative is None or relative <= .01)
    return dict(**result, passed=passed)


def precision():
    weights = (0., .5)
    y, x = np.indices((33, 41))
    border = np.minimum.reduce([y, x, 32-y, 40-x]) < 4
    for amplitude in (.15, .001, .000001, 0):
        u = .6*x+.8*y-amplitude*WAVE[:, None, None]
        video = (.65+.25*np.cos(2*np.pi*u/16)).astype(np.float32)
        sub = evm.amplify(video, FPS, BAND, 1, weights=weights)-video
        dimensions = evm.configuration(video.shape, FPS, BAND, 1, weights, 0, 512)
        active = {1: .5}
        details = evm._filtered_details(video, dimensions, active, FPS, BAND, 0, 512, None, {})
        direct = evm._synthesize(np.zeros_like(video), dimensions, active, details, 1, 0, None)
        ref = reference(video, weights, 0)
        for name, region in (("all", np.s_[:]), ("first", np.s_[:30]), ("last", np.s_[-30:]),
                             ("center", np.s_[30:-30]), ("border", np.s_[:, border]),
                             ("interior", np.s_[:, ~border])):
            yield dict(peak_px=amplitude, region=name,
                       **precision_metrics(direct[region], sub[region], ref[region]))


def wave_vectors(degrees):
    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    return 2*np.pi/16*np.array([[c, s], [-s, c]])


def fit_motion(stack, degrees):
    """Joint spatial regression, coordinates relative to the unmoved first frame."""
    y, x = np.indices(stack.shape[1:])
    vectors = wave_vectors(degrees)
    angles = vectors @ np.stack([x.ravel(), y.ravel()])
    design = np.vstack([np.ones(x.size), np.cos(angles), np.sin(angles)])
    coeff = np.linalg.lstsq(design.T, stack.reshape(len(stack), -1).T, rcond=None)[0]
    phase = np.unwrap(np.arctan2(coeff[3:], coeff[1:3]), axis=1)
    return np.linalg.solve(vectors, phase-phase[:, :1]).T


def texture(degrees):
    y, x = np.indices((128, 128))
    shift = .15*WAVE[:, None, None]
    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    dx, dy = x-.6*shift, y-.8*shift
    return (.5+.18*np.cos(np.pi*(c*dx+s*dy)/8+.3)
            +.14*np.cos(np.pi*(-s*dx+c*dy)/8-.7)).astype(np.float32)


def core_results(video, py, px, margin, monitor):
    # Fixed global [48,80) square. Increment margin by multiples of eight.
    y, x = margin+py, margin+px
    crop = video[:, 48-y:80+margin, 48-x:80+margin]
    for alpha, output, _ in evm.amplify_many(crop, FPS, BAND, (5, 10), weights=WEIGHTS,
                                             progress=monitor.record):
        yield alpha, output[:, y:y+32, x:x+32].copy()
        del output


def spatial(monitor):
    free, rss, _, _ = memory()
    evm.check_capacity((120, 128, 128), 3, 0, initial=monitor.initial, available=free,
                       rss=rss, reserve=128)
    for degrees in (0, 27):
        video = texture(degrees)
        truth = .15*WAVE
        motion = fit_motion(video[:, 48:80, 48:80], degrees)
        trace = motion @ DIRECTION
        source = spectrum(trace, FPS)
        before = band_rms(source, 10)
        rmse = np.sqrt(np.mean(np.sum((motion-truth[:, None]*DIRECTION)**2, axis=1)))
        rms_error = abs(source.rms-_rms(truth))
        amplitude_error = abs(source.amplitude[10]-.15)
        valid = rmse <= .1 and rms_error <= .05 and amplitude_error <= .05 and before > .01
        for py, px in np.ndindex(8, 8):
            larger = dict(core_results(video, py, px, 40, monitor))
            for margin in (0, 32):
                for alpha, core in core_results(video, py, px, margin, monitor):
                    delta = np.max(np.abs(core-larger[alpha]))
                    out = fit_motion(core, degrees)
                    spec = spectrum(out @ DIRECTION, FPS)
                    peak = dominant(spec, 25)
                    gain = band_rms(spec, 10)/before if before > .01 else None
                    transverse = out @ [-.8, .6]
                    clipped = evm.clipping(core)["fraction"]
                    ok = (valid and evm.linearity(truth, alpha, 16) and clipped == 0
                          and peak is not None and abs(peak.frequency-5) <= .25
                          and abs(gain/(1+alpha)-1) <= .15)
                    yield dict(degrees=degrees, phase_y=py, phase_x=px, margin=margin,
                               alpha=alpha, input_rmse_px=rmse, rms_error_px=rms_error,
                               amplitude_error_px=amplitude_error, input_band_px=before,
                               gain=gain, peak_hz=peak.frequency if peak else None,
                               transverse_rms_px=_rms(transverse-transverse.mean()),
                               clipping=clipped, crop_max=delta, gain_passed=ok,
                               passed=ok and delta <= 1e-5 if margin else "stress")
