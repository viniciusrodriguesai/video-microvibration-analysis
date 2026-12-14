# Ruler FFT grids · proposal only

No CP08C execution or new acquisition. Retain every [CP06 exclusion and failure](evidencias/fortaleza_06_07/boundaries.csv).
The historic reflected pair missed 1% on **both** tails (1.1890% and 4.7388%).
The hypothesis is that sampling the same frequency response on different FFT grids
contributes to sensitivity. Changing the reflection to match the grid also changes
the signal. The following contrasts separate operational choices as far as possible.

## Freeze before any future trial

Use R7274 [1200,1440) and R7273 [2880,3120) jointly. Both grids use 240 file
samples/s. Retain C1–C3, original boxes, 12 px spatial trim, weights (0, 0.5),
unit additional gain for corrections, 18–22 file Hz and 2 Hz transitions.
S has real guards 120/48 (408 samples). L has 240/96 (576 samples).
No window search, alternative bands, gain sweep, extrapolation of the recording,
new data, change to the mask formula or changes to the 1% threshold.

First require synthetic equivalence to the production filter with no extra padding,
a direct float64 projection on each proposed grid, correct time origin and trimming,
identity, known pass/stop tones, static control and G4/T08 error limits. Before
field processing require approval, sealed inputs, continuity, screen, cadence,
G3 including applicable floor, geometry and confounder checks, plus full real
support linearity at the intended scales. Historical G3 is inconclusive and the
long target support reached 11.69 px peak-to-peak. No current eligibility is implied.
Stop on missing prerequisites. Reflection adds no recorded samples.

## Prospective paired design

For each clip form three signals from exactly the same spatial coefficients.
Reflect the ends without repeating endpoints. Preserve the original index of
the core. Keep the long real support fixed as the common time coordinate.

| ID | Real support | Reflection per side | Occupied samples |
|---|---|---:|---:|
| A | S | 240 | 888 |
| B | S | 324 | 1056 |
| C | L | 240 | 1056 |

The primary equalized comparison is B versus C, with no zeros. Keep A at 888
versus C as the historical baseline. To understand what changed, add the following
diagnostics, fixed in advance for both clips. Compute them as one planned block
without adapting the primary comparison to any result.

1. **FFT length at fixed signal.** Embed A in 1056 by adding 84 zeros on each
   side after reflection. Compare to A at 888. Repeat A, B and C at 1224 with
   equal outer zeros on either side of the occupied support and compare each
   to its 1056 version. Keep the identical nonzero samples. This changes the
   circular period and the distance to periodic copies. It cannot isolate a
   pure discretization effect from circular boundary effects.
2. **Reflected extent at fixed length and real data.** Compare A and B at
   1056 and again at 1224. Only the outer 84 slots per side change from zeros
   to reflected samples. This tests the boundary fill, conditional on that
   zero continuation.
3. **Real context at fixed length and reflection count.** Compare A and C at
   1056 and 1224. Guard expansion changes the reflection anchors. To isolate
   the recorded guard samples themselves, add D at both lengths. Start with C
   and replace only the extra 120 left and 48 right real slots by reflection
   from S. Keep C's exterior fixed. D versus C is the real-sample substitution.
   D is an artificial diagnostic with possible seams and still uses information
   from L in its exterior. It cannot qualify a field pair.

For each aligned core save the signed correction difference, reference RMS,
max absolute error, L2 ratio, first/last 30 frames and middle RMS. For the
primary decision retain the original float32 path and compare direct and float64
results as diagnostics. A numerical decision reversal is inconclusive. Verify
the signed vector decomposition B−C = (B−A1056) + (A1056−A888) + (A888−C)
before taking norms. Do not add percentages or infer causation from cancellation.

Report both clips separately. The primary ratio is ‖B−C‖₂ / ‖C‖₂. Preserve
the absolute fallback of 1e-5 when reference RMS ≤1e-5 and withhold relative
claims there. Require both measurable primary errors ≤1% and all prerequisites.
If either fails, stop and retain G6 blocked. No diagnostic may rescue a failure.
A smaller discrepancy for A1056 versus C than for A888 versus C in both clips
supports a contribution from period choice under zero continuation. Improvement
only after B instead implicates the extra reflection. Divergent signs, support
dependence or disagreement between clips prevent a shared explanation. Even
a joint pass would leave the remaining G6 evidence requirements in force.
