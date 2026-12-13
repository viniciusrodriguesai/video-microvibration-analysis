# CP08B · Prospective synthetic checks

13 December 2026. Freeze before any new measurements. Baseline 2d04a82. Keep
[C2/C3](contratos_cp02.md), [G2–G5](../planejamento_pdi/06_CRITERIOS_DE_APROVACAO.md)
and [T08](cp03.md). No new field processing. Report every condition, including
failures. A condition or a seeded realization is the unit. Phases, crops, gains,
frames and timing repeats are paired sensitivities. No inferential intervals.

* A09. Analytic Gaussian CDF step, rounded 8-bit, 41×41, 240 samples at 120 Hz,
  5 Hz, 0.2 and 0.7 px peak. Baseline, fixed secondary step (20% at +6 px),
  varying local shadow, local contrast modulation, blur (sigma 3), spatially
  and temporally correlated noise (seeds 0, 7, 19), 27° matched rotation and
  8° normal mismatch. Include a stationary shadow challenge and strong competing
  steps. Report valid counts, causes, raw signed bias, centered RMSE and RMS error.
  Require complete tracks, ≤0.10 px RMSE, ≤0.05 px RMS and bin amplitude errors
  and ≤0.25 Hz peak error for motion. Static residual ≤0.05 px RMS.
  Strong competition should reject every frame. No interpolation over gaps.
* A10. Two noncollinear cosine carriers per texture, aligned and rotated,
  wavelengths ≥16 px. Impose 0.15 px peak oblique translation at 5 Hz, 120
  samples at 60 Hz. Uniform three details, 4–6 Hz, 1 Hz transitions. Fit the
  spatial sine/cosine coefficients jointly on a fixed 32×32 core, invert the
  two wave vectors and compare signed displacement to analytic truth. Check
  input RMSE ≤0.10 px, RMS and peak amplitude errors ≤0.05 px. For α 5 and 10
  require input band RMS >0.01 px, relative gain error ≤15%, peak within half
  a bin, zero core clipping, linear bound. Test all 8×8 decimation origins.
  Compare tight crops and margins ≥28 px with larger same-phase supports.
  Require max absolute pixel difference ≤1e-5 for protected cores. Tight crops
  are stress diagnostics. Report transverse error and phase spread.
* A11. 240 samples at 120 Hz. Two separated tones, stronger second harmonic,
  weak fundamental with two harmonics, 1 and 2 bin separations with different
  phases, and −15 dB tone plus noise and paired noise alone (seeds 0–9).
  Check C3 integrated power within 1e-5 relative to direct Hann-weighted energy.
  For isolated components ≥5 bins apart require strongest bin within half a
  bin and amplitude within 1e-6. Report close-tone and noisy peak selections,
  offsets and five-bin RMS descriptively. Never label them detections or fundamentals.
* A19. Synthetic 5 Hz moving texture, 0.15, 0.001 and 0.000001 px plus static,
  α 1, weights (0, 0.5). Compare direct float32 correction and amplified minus
  original against float64 spatial operators and explicit temporal projection
  from the same rounded input. Record RMS, max, zeros lost and relative L2
  globally, at temporal ends, center and spatial border. Require finite results,
  absolute error ≤1e-5 and ≤1% relative where reference RMS exceeds 1e-5.
  Below that floor use absolute error only. Do not infer field stability.
* A12–15, A17–18. Check unsafe size arithmetic, nonfinite budgets, invalid
  luminance, failed export cleanup, destination collisions and unsupported
  telemetry. Reject before unsafe allocation or success. Fix only reproduced
  defects. Benchmark sequential and shared α 0/5/10 on seeded float32 crops
  120×32×48 (uniform, periodic) and 181×63×81 (sparse weights, reflection 60),
  one thread, no codec. Alternate order, one warmup then five pairs per shape.
  Require identical pixel hashes, compare to a separate float64 reconstruction
  within 1e-5, include timing median, range and MAD. Report estimates, sampled
  free memory, process peak and private growth (trial 3 minus 1 ≤32 MiB).
  Keep 512 MiB free and peak ≤min(768 MiB, 45% initially free). No speed target.
  Verify dependency consistency and critical behaviors on Windows. One full
  regression at closure. CI pending until actually run.
