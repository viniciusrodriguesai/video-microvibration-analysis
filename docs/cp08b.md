# Fortaleza CP08B · Mathematical and computational validation

14 December 2026 · Local checkpoint awaiting approval. Public main was verified
at `2d04a825200c47263a92d0c36f1119df0a0d7903` after the approved CP08A
fast-forward. [Approval record](../STATUS.md). No field replay or new optimization.

## Decision and score

Keep the original scope. The estimator can track a stationary edge as if it moved
when a local shadow varies. Spatial gain generalized to the two tested textures
with adequate margins. The measured float32 cancellation was below the absolute
tolerance. None of these results resolves the ruler or fan constraints.

[Original rubric](../planejamento_pdi/01_DIAGNOSTICO_TECNICO.md) and [approved
baseline](cp08a.md). Five-point steps. Contribution = weight × score / 100.
This is an engineering assessment pending review.

| Dimension | Weight | CP08A | Points | Lost | CP08B | Points | Lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| Professor requirements | 20 | 60 | 12.00 | 8.00 | 60 | 12.00 | 8.00 |
| Mathematical correctness | 15 | 80 | 12.00 | 3.00 | 85 | 12.75 | 2.25 |
| Computational implementation | 15 | 90 | 13.50 | 1.50 | 95 | 14.25 | 0.75 |
| Experimental validation | 15 | 55 | 8.25 | 6.75 | 55 | 8.25 | 6.75 |
| Test quality and coverage | 10 | 95 | 9.50 | 0.50 | 95 | 9.50 | 0.50 |
| Reproducibility | 10 | 95 | 9.50 | 0.50 | 95 | 9.50 | 0.50 |
| Evidence and results | 10 | 90 | 9.00 | 1.00 | 90 | 9.00 | 1.00 |
| Documentation | 5 | 90 | 4.50 | 0.50 | 90 | 4.50 | 0.50 |
| **Total** | **100** | | **78.25** | **21.75** | | **79.75** | **20.25** |

Credit **0.75** for independent translation and temporal references, measured
limits of C2/C3 and local error bounds. Local illumination, ambiguous spectra and
field transfer remain unresolved. Credit **0.75** for demonstrated memory and
I/O fixes plus bounded equivalence under two workloads. Backend allocations
and portability remain open. No additional credit for counts, CI preparation,
documentation of the same evidence or private data. No gate promoted.

## New evidence

The [protocol](cp08b-protocol.md) was committed at `409f48b` before measurements.
[Edge and tone generator](../src/cp08b.py) · [Spatial and precision generator](../src/cp08b_numeric.py).
The trials used synthetic arrays. All original thresholds stand. Sensitivities
within a realization do not constitute independent replication.

### A09 · Accepted edges can be biased

[23 trials](evidencias/fortaleza_08b/synthetic/edges.csv), 240 frames each.
Thirteen met their criterion, including both required rejections. Ten failed.
The raw bias is relative to the analytic edge center. Motion errors use centered
tracks, with absent metrics for incomplete records.

| Challenge | Result |
|---|---|
| Clean, blur σ 3 px and matched 27° rotation | All six complete. Worst centered RMSE 0.01178 px. |
| Fixed secondary step at +6 px | 240/240 accepted at each amplitude. About +1 px position bias in both. At 0.2 px the centered checks passed. At 0.7 px the RMS error was 0.08032 px and the bin amplitude error 0.11363 px. |
| Local shadow and contrast modulation | All four moving cases failed despite a 5 Hz peak and full tracks. Worst RMSE 0.79945 px. The stationary shadow control returned 0.35587 px RMS at the modulation frequency, above the 0.05 px limit. |
| Correlated noise | Four of six passed. Seed 0 missed at both amplitudes, RMSE 0.10035 and 0.10117 px. Noise used Gaussian spatial smoothing σ 1 and AR coefficient 0.8, initialized at zero. |
| Wrong normal by 8° | Orientation rejected all frames at both amplitudes. Motion unavailable. |
| Two strong steps | All frames rejected for competition as required. |

A synthetic 20% fixed step contributes about 1/6 of total gradient mass,
consistent with the observed bias. A time-varying intensity profile can shift
the centroid without geometry changing. Retain independent reference, lighting
and geometry checks. No threshold or tracker adjustment. Bias on actual private
crops remains unknown.

### A10 · Oblique translation and crop dependence

[512 rows](evidencias/fortaleza_08b/synthetic/spatial.csv). The known vector is
0.15 sin(2π·5t) × (0.6, 0.8) px. Each texture combines two orthogonal 16 px
carriers rotated together. Joint sine/cosine regression and inversion recover
both components independently of the EVM and original CP04 estimator. This
assumes known carrier vectors. Input vector RMSE ≤3.63e-8 px. Gain uses
five-bin RMS along the imposed direction. Both gains meet the strict bound
even at 11 × 0.15 = 1.65 px < 2 px.

| Orientation | α | Gain range with margin | Tight gain range |
|---|---:|---:|---:|
| 0° | 5 | 5.636–5.903 | 5.327–5.843 |
| 0° | 10 | 9.959–10.443 | 9.389–10.329 |
| 27° | 5 | 5.727–5.734 | 5.401–5.675 |
| 27° | 10 | 10.047–10.059 | 9.463–9.958 |

All 256 protected rows passed across 64 origins per texture and gain. The
32 px margin exceeds the 28 px support bound. Compared with 40 px at matching
phase, maximum local change was 3.58e-7. The phase offsets add 0–7 px on the
top and left. In all 256 stress rows with zero base margin, gain still met
15%, peak was 5 Hz and core clipping was zero. Every tight crop changed pixels
by more than 1e-5, up to 0.04803. Transverse RMS reached 0.06450 px tight and
0.03754 px protected. Retain the halo and the phase convention. Generalization
to arbitrary textures remains untested.

### A11 · Peak selection and ambiguity

[27 spectra](evidencias/fortaleza_08b/synthetic/tones.csv). Worst relative
Hann power discrepancy 2.23e-16 or less. The three separated mixtures met
the amplitude and frequency criteria. The strongest bins were 5, 10 and 15 Hz
although each had a 5 Hz component. With one-bin separation a phase change
from 0 to π changed peak amplitude from 0.55 to 1.45 and the interpolation
offset from −0.10 to +0.375 bin. At two bins the offset changed from +0.261 to
−0.353. At −15 dB only four of ten maxima landed on the imposed 5 Hz bin.
All ten paired noise-only series had a candidate, including one at 5 Hz.
The pass flag in these stress rows concerns energy conservation. No detection
rate, false-positive probability or fundamental frequency follows.

### A19 · Local loss in float32 subtraction

[24 region comparisons](evidencias/fortaleza_08b/synthetic/precision.csv).
The direct path feeds zero base frames to production synthesis after filtering
the actual input. The other path subtracts input from the amplified float32
stack. Both use the same rounded input as the float64 reference. The reference
synthesizes spatially first, then applies an explicit real Fourier projection.
It shares OpenCV pyramid operators, so spatial implementation errors can be
common. Regions include the first and last 30 frames, middle 60, four-pixel
spatial border, interior and entire 120×33×41 stack.

| Motion peak (px) | Reference RMS | Direct RMS error | Subtraction RMS error | Nonzero direct samples rounded to zero |
|---:|---:|---:|---:|---:|
| 0.15 | 1.3783e-3 | 5.1832e-9 | 1.4535e-8 | 27,260 / 162,360 |
| 0.001 | 9.1929e-6 | 4.1470e-9 | 1.4676e-8 | 27,759 / 162,360 |
| 0.000001 | 9.5170e-9 | 7.1609e-9 | 1.0323e-8 | 158,991 / 162,360 |
| 0 | 2.5237e-17 | 9.1230e-11 | 2.5237e-17 | 159,720 / 159,720 |

All 24 met the absolute limit. Worst local absolute error was 3.66e-8 or less
directly and 6.34e-8 or less by subtraction. Peak cancellation alone was
2.98e-8 (rounded). Only the 0.15 px case cleared the reference floor.
Worst relative L2 errors were 0.000431% and 0.001134%, respectively, on the
border. Lost samples include near-zero phases and static roundoff. They do
not measure lost physical motion. No production change or explanation of
the historical ruler failures follows from this check.

## Engineering and reproduction

**A12, A13, A18.** Before `057775a`, fixed-width integer products wrapped and
a 512×1024×1024 float32 stack cleared a 768 MiB cap despite requiring 2 GiB
for the input alone. The test allocated no stack. The estimate now uses Python
integers. Invalid padding, zero batch, negative or nonfinite reserves and bad
telemetry can no longer bypass preflight. Missing Windows APIs now raise
OSError. Complex luminance previously lost its imaginary component during
export and is now rejected. Encoder interruption and existing destinations
were already safe under the tested conditions. No changes to either algorithm.

[Memory readings](evidencias/fortaleza_08b/synthetic/memory.csv) show a
200.73 MiB process peak and 1607.38 MiB minimum sampled free in the synthetic
run. The [pilot](evidencias/fortaleza_08b/pilot/memory.csv) reached 128.48 MiB
and 1897.50 MiB, respectively. Both caps were 768 MiB. Estimates below cover
EVM arrays, with a separate 96 MiB pilot reserve. Process peaks include imports,
allocator and oracle. Sampling cannot rule out brief system pressure.

**A14.** [Raw pairs](evidencias/fortaleza_08b/pilot/trials.csv) · [Summary](evidencias/fortaleza_08b/pilot/summary.json)
· [Code](../src/cp08b_benchmark.py). One warmup per mode then five alternating
pairs in one process. Seed 19, gains 0/5/10, one OpenCV thread, progress checks
and SHA-256 included. The oracle comparison runs during warmup only.

| Stack and estimated MiB | Separate median [range], MAD in ms | Shared median [range], MAD in ms | Max error vs float64 |
|---|---|---|---:|
| 120×32×48, 4.22 | 24.92 [24.29–26.70], 0.18 | 15.11 [14.94–16.04], 0.12 | 8.97e-7 |
| 181×63×81, 18.24 | 126.13 [109.24–134.19], 8.06 | 75.01 [72.17–90.12], 2.84 | 3.36e-7 or less |

All twelve digests per shape agreed. Private growth from runs one to three was
0 MiB for each mode and shape. The two modes share production code. The
float64 comparison supplies a separate arithmetic check. These are crop
timings without codecs on a nonexclusive computer. The historical CP07
reduction remains specific to its old workload.

**A15, A17, A18.** [Environment, commands and private boundary](cp08b-reproduction.md).
The regression used the existing venv on a clean Git archive. All 181 file
hashes matched. [253 passed in 69.44 s](evidencias/fortaleza_08b/regression.txt)
at `fa6c3e9`, once. All 227 previous tests unchanged. The [14 safety cases](../tests/test_cp08b_safety.py)
and [12 mathematical and evidence cases](../tests/test_cp08b.py) exercise
failures, partial tracks, static shadows, signed vector recovery, re-cropping,
a reflected odd stack, transition weights, cancellation, digest drift and
archived grids. No line coverage percentage claimed. CI prepared and parsed
locally, unexecuted on GitHub. No clean package installation. Private field
replication remains unavailable from the public tree.

The outgoing changes contain no private footage, frame samples or caches.
Review covered tracked extensions, media signatures, common credential and
local path patterns and the outgoing diff. Misplaced MOV, AVI, MP4 and BIN
paths previously escaped ignore rules. They are now ignored and no previously
tracked file matched the expanded rules. Pattern checks cannot prove absence
of sensitive information. Publication requires a new approval.

## Gates and checkpoint

G0 and file G1 retain reservations. Physical G1 blocked. G2, G4 and expanded
G5 remain valid only in tested domains. G3 exploratory and quantitatively
inconclusive. G6 blocked for both scenes. G7 and G8 pending. [Proposed CP08C
controls](cp08c-proposal.md) retain 1% for both tails. No trial performed.

Local sequence from `2d04a82` · protocol and approval `409f48b`, fixes
`057775a`, experiments and tables `6f174a8`, lock and workflow `fa6c3e9`,
then this documentation and regression record. Pin the final revision with
`git log -1 --format=%H -- docs/cp08b.md` at handoff.

Procedural reference for analysis planning and evidence appraisal, Kassis T,
Agarwal V, He Y, Patel D and Brueckner AM (2026), [Scientific Agent Skills](https://doi.org/10.48550/arXiv.2609.00065).
Statistical guidance was applied descriptively using the project environment.
No external statistical stack or inferential analysis was used.
