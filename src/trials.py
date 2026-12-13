"""Small controlled image trials for CP02. Each row is a frame, not a replicate."""
from dataclasses import asdict, dataclass

import numpy as np
from scipy.special import ndtr

from .ingest import cadence
from .measurement import compensate, locate
from .spectral import band_rms, dominant, separated, spectrum
from .video import write_json


@dataclass(frozen=True)
class Case:
    name: str
    amplitude: float = .7
    frequency: float = 5
    fs: int = 120
    angle: float = 0
    sign: int = 1
    contrast: float = 140
    noise: float = 0
    seed: int = 7
    family: str = "gaussian"
    camera: float = 0
    flicker: float = 0
    drift: float = 0
    decay: float = 0


CASES = (
    Case("S1"),
    Case("S2", frequency=5.2, fs=240, angle=90, sign=-1, noise=1),
    Case("static", amplitude=0),
    *(Case(f"noise_{s}", amplitude=0, noise=2, seed=s) for s in (0, 7, 19)),
    *(Case(f"held_out_{s}", amplitude=0, noise=2, seed=s) for s in (23, 31, 47)),
    *(Case(f"control_{fs}", amplitude=0, noise=2, seed=fs+41, fs=fs) for fs in (120, 240)),
    Case("S3", amplitude=0, noise=2, flicker=5),
    Case("S4", amplitude=0, camera=.7, noise=1),
    Case("independent", camera=.7, frequency=8, noise=1),
    Case("oblique", angle=45, noise=2, sign=-1),
    Case("small", angle=90, amplitude=.2, noise=2),
    Case("area", family="area", amplitude=.2),
    Case("large", family="area", amplitude=3.2, sign=-1),
    Case("low_contrast", contrast=45, noise=2),
    Case("drift", drift=.4, noise=1),
    Case("damped", decay=1, noise=1),
)


def simulate(case: Case, monitor=None):
    """Generate target and independent background noise in consecutive 33×33 crops."""
    if not (0 < case.frequency < case.fs/2 and case.fs > 60):
        raise ValueError("Frequência sintética ou faixa inválida")
    radians = np.deg2rad(case.angle)
    n = np.array([np.cos(radians), np.sin(radians)]).round(14)
    y, x = np.mgrid[-16:17, -16:17]
    coordinate = x*n[0]+y*n[1]
    rng = np.random.default_rng(case.seed)
    t = np.arange(2*case.fs)/case.fs
    sine = np.sin(2*np.pi*case.frequency*t)
    relative = case.amplitude*sine*np.exp(-case.decay*t)+case.drift*t
    common = case.camera*np.sin(2*np.pi*5*t+.3)
    rows = []
    for i, (a, b) in enumerate(zip(relative+common, common)):
        if monitor:
            monitor.record(case.name)
        light = case.flicker*sine[i]
        observed = []
        for d in (a, b):
            # Independent optical edge spread or exact axial pixel coverage.
            z = coordinate-d
            if case.family == "gaussian":
                coverage = ndtr(z/1.25)
            elif case.family == "area" and 0 in n:
                coverage = np.clip(z+.5, 0, 1)
            else:
                raise ValueError("Família sintética incompatível com a normal")
            gray = 127+light+case.sign*case.contrast*(coverage-.5)
            pixels = np.clip(np.rint(gray+rng.normal(0, case.noise, z.shape)), 0, 255)
            m = locate(pixels.astype(np.uint8), n, case.sign, (-16, -16))
            observed.append(m.position if m.valid else np.nan)
        # Sample the fixed, homogeneous side of the background, away from the edge.
        rows.append([t[i], relative[i], *observed, common[i], pixels[coordinate < -10].mean()])
    return np.array(rows)


def trajectory(case, data):
    a, b = data[:, 2:4].T
    if not case.camera:
        return a
    # Both images are rendered with identical normals and known common translation.
    theta = np.deg2rad(case.angle)
    n = (np.cos(theta), np.sin(theta))
    return compensate(a, b, n, n, translation_verified=True)


def evaluate(case, data, floor, *, control):
    valid = np.isfinite(data).all(axis=1)
    result = dict(valid_fraction=float(valid.mean()), passed=False, detected=False)
    if not valid.all():
        return result
    _, truth, raw, ref, common, light = data.T
    trace = trajectory(case, data)
    error = trace-truth
    centered = error-error.mean()
    s = spectrum(trace, case.fs)
    p = dominant(s, 30)
    ref_band = band_rms(spectrum(ref, case.fs), p.k) if p else None
    if len(control) != len(trace):
        raise ValueError("Controle com duração incompatível")
    control_band = band_rms(spectrum(control, case.fs), p.k) if p else None
    detected = bool(p and separated(p.rms_band, ref_band, control_band, floor))
    light_peak = dominant(spectrum(light, case.fs), 30)
    expected = (spectrum(truth, case.fs).amplitude[p.k]
                if p and (case.decay or case.drift) else case.amplitude)
    amplitude_error = abs(s.amplitude[p.k]-expected) if p and case.amplitude else None
    frequency_error = abs(p.frequency-case.frequency) if p and case.amplitude else None
    result.update(
        bias_px=float(error.mean()), mae_px=float(np.mean(abs(error))),
        max_abs_px=float(abs(error).max()), rmse_px=float(np.sqrt(np.mean(centered**2))),
        rms_px=s.rms, raw_rms_px=float(raw.std()), reference_rms_px=float(ref.std()),
        rms_error_px=abs(s.rms-float(truth.std())), detected=detected,
        peak=asdict(p) if p else None, ref_band_px=ref_band, control_band_px=control_band,
        raw_rmse_px=float((raw-common-truth).std()), ref_rmse_px=float((ref-common).std()),
        amplitude_error_px=amplitude_error, frequency_error_hz=frequency_error,
        light_peak_hz=light_peak.frequency if light_peak else None,
    )
    ok = result["rmse_px"] <= .10 and (case.noise > 0 or result["rms_error_px"] <= .05)
    ok = ok and max(result["raw_rmse_px"], result["ref_rmse_px"]) <= .10
    if case.amplitude:
        ok = ok and detected and frequency_error <= s.df/2
        if not case.decay and not case.drift and case.frequency % s.df == 0:
            ok = ok and amplitude_error is not None and amplitude_error <= .05
    else:
        ok = ok and not detected and s.rms <= .05
        if case.flicker:
            ok = ok and light_peak is not None and light_peak.frequency == case.frequency
    result["passed"] = bool(ok)
    return result


def negative_checks():
    y, _ = np.indices((30, 32))
    n = (0, 1)
    return {
        "low_contrast": not locate(19*(y > 12), n, 1).valid,
        "lost": not locate(150*(y > 28), n, 1).valid,
        "double": not locate(100*(y > 8)+90*(y > 18), n, 1).valid,
        "nonfinite": not locate(np.full(y.shape, np.nan), n, 1).valid,
        "gap": not cadence([0, 10, 20, 40, 50], 30)["eligible"],
        "duplicate": not cadence([0, 10, 10, 20], 30)["eligible"],
        "alias_80_to_40": dominant(spectrum(np.sin(np.arange(240)*np.pi*4/3), 120), 50).frequency == 40,
    }


def run_trials(out, monitor):
    out.mkdir()
    write_json(out/"config.json", {"seconds": 2, "cases": [asdict(c) for c in CASES]})
    records = {c.name: simulate(c, monitor) for c in CASES}
    floor = max(float(d[:, 2].std()) for name, d in records.items() if name.startswith("noise_"))
    metrics = {}
    for case in CASES:
        d = records[case.name]
        control = records[f"control_{case.fs}"][:, 2]
        metrics[case.name] = evaluate(case, d, floor, control=control)
        header = "time_s,truth_px,raw_px,ref_px,common_px,light_gray"
        if np.isfinite(d).all():
            x = trajectory(case, d)
            s = spectrum(x, case.fs)
            np.savetxt(out/f"{case.name}_fft.csv", np.c_[s.freq, s.amplitude, s.psd],
                       delimiter=",", header="hz,amplitude_px,psd_px2_per_hz", comments="")
            if case.camera:
                d = np.c_[d, x]
                header += ",corrected_px"
        np.savetxt(out/f"{case.name}.csv", d, delimiter=",", header=header, comments="")
    negatives = negative_checks()
    positive = [metrics[c.name]["passed"] for c in CASES if c.amplitude]
    challenges = [c.name for c in CASES if not c.amplitude
                  and not c.name.startswith(("noise_", "control_"))]
    controls = [metrics[name]["detected"] for name in challenges]
    report = dict(conditions=metrics, rejection=negatives, noise_floor_px=floor,
                  hits=sum(positive), positives=len(positive), false_positives=sum(controls),
                  controls=len(controls), challenges=challenges, frame_pairs=sum(map(len, records.values())),
                  passed=all(negatives.values()) and all(m["passed"] for m in metrics.values()))
    monitor.record("end", True)
    write_json(out/"results.json", report)
    return report
