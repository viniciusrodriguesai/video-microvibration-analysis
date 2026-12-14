# Fortaleza CP08A · Audit reconciliation

**Approved at 78.25/100 in the reported scope.** Published through `2d04a82`.
See the [approval record](../STATUS.md) and [CP08B follow-up](cp08b.md).
The original assessment below records the review state at handoff.

13 December 2026 · Local checkpoint for student review. The independent audit covered CP07 at `c0562f6` (audit SHA-256 `021658122f7901417e0f08ba6100782f5e1222a99838747a3d3701a55d7fb49c`). The student approved [CP08](cp08.md) within its scientific and technical scope. GitHub main advanced by fast-forward through `add1b3e`, `4ea6499` and `74d8964` only. The remote tip matched `74d8964da22cf1ba3abfaa8c4f52e8e64b114774`. The outgoing changes contained source, tests and public documentation. The author identity was already public. No original footage, cache, private paths or credentials were added.

## Diagnostic score

[Original dimensions and five-point steps](../planejamento_pdi/01_DIAGNOSTICO_TECNICO.md) · [Approved baseline](cp08.md). Each contribution equals weight × score / 100. Loss equals weight minus contribution. CP08A is an engineering estimate pending review.

| Original dimension | Weight | CP08 | Points | Lost | CP08A | Points | Lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| Atendimento aos requisitos do professor | 20 | 60 | 12.00 | 8.00 | 60 | 12.00 | 8.00 |
| Correção matemática | 15 | 80 | 12.00 | 3.00 | 80 | 12.00 | 3.00 |
| Implementação computacional | 15 | 90 | 13.50 | 1.50 | 90 | 13.50 | 1.50 |
| Validação experimental | 15 | 55 | 8.25 | 6.75 | 55 | 8.25 | 6.75 |
| Qualidade e cobertura dos testes | 10 | 90 | 9.00 | 1.00 | 95 | 9.50 | 0.50 |
| Reprodutibilidade | 10 | 95 | 9.50 | 0.50 | 95 | 9.50 | 0.50 |
| Qualidade das evidências e resultados | 10 | 90 | 9.00 | 1.00 | 90 | 9.00 | 1.00 |
| Documentação | 5 | 90 | 4.50 | 0.50 | 90 | 4.50 | 0.50 |
| **Total** | **100** | | **77.75** | **22.25** | | **78.25** | **21.75** |

CP08 already credited documentation by 0.25 over CP07. CP08A credits tests once (+0.50) for exercising the missing T07 path, challenging all 70 labels and rejecting invalid comparisons. The test count alone earns no points. Independent numerical checks and broader adversarial coverage remain open. No extra credit for protecting existing tolerances, clarifying labels or updating the index. The physical evidence, supported environment, field reproducibility and academic deliverables remain unchanged.

## Findings against CP08 before this patch

| ID | Assessment | Basis and disposition |
|---|---|---|
| A01 | Confirmed | PTS describe file time. Acquisition timing and scale lack independent support. Physical G1 stays blocked. |
| A02 | Confirmed | The matched reflected tail missed 1% on both ruler and control (1.1890% and 4.7388%). Other guards cannot be substituted. |
| A03 | Confirmed | The housing control lost 480/480 samples. Support and blade bins coincide in two runs. Reference geometry and floor remain inadequate. |
| A04 | Confirmed | Final report, slides, individual video and delivery evidence remain pending. |
| A05 | Confirmed | Zero gain returned a copy. CP08A tests the production operators separately from that shortcut. |
| A06 | Partially confirmed | CP08 already rejected in-bound clipping, restricted limits to two keys and counted the archived labels. Runtime validation still lacked a complete one-to-one outcome check. Fixed here. |
| A07 | Confirmed | Export did not establish displacement gain or G3/G6. CP08A identifies the mode, units and unmeasured gain. |
| A08 | Partially confirmed | The old contrast was diagnostic and G6 was already false. Common bins lacked explicit compatibility checks. CP08A adds them. |
| A09 | Needs more evidence | C2 rejects strong reversals and competing edges. Bias from weaker secondary edges on these crops is unquantified. |
| A10 | Confirmed | CP04 uses known sinusoidal texture and a phase estimator. Generalization to oblique 2D textures is untested. |
| A11 | Partially confirmed | An isolated maximum cannot identify a fundamental. The current peak finder already disclaims detection. Mixtures remain untested. |
| A12 | Partially confirmed | CP08 lists Windows x64 and versions. The monitor checks pointer size before using Windows APIs. Dependency ranges still permit drift. |
| A13 | Needs more evidence | Allocation estimates and sampled telemetry exclude some backend behavior. No new overrun was demonstrated. |
| A14 | Confirmed | Separate runs and shared runs call the same current kernel. CP08 checked the pixel digest. The 53.9% timing reduction remains historical and crop-specific. |
| A15 | Confirmed | No tracked CI workflow or measured line coverage. This checkpoint provides a local SHA-linked log. |
| A16 | Partially confirmed | CP08 indexed its package and corrected publication through CP07. Direct intermediate links and the revised checkpoint map were incomplete. Updated here. |
| A17 | Confirmed | Sealed inputs are private. Public summaries alone cannot reproduce field processing. |
| A18 | Partially confirmed | Ignore rules are path-specific. Review found no private media or secrets in the approved changes. Future outgoing changes still require review. |
| A19 | Needs more evidence | The correction uses float32 subtraction. Global RMS has edge and center diagnostics. Its sensitivity to cancellation remains unquantified. |
| A20 | Confirmed | Positive alpha with zero weights produced identity under an ambiguous nominal label. CP08A reports disabled amplification and unity factors. |

## Verification and scope

- `f9c5af2` · [Identity test](../tests/test_evm.py) and [synthetic validation](../src/evm_validation.py). Nonzero filtered details at 5 Hz entered zero-correction synthesis in both buffer modes. Maximum pre-codec error was 0 in each (limit 1e-5). Forcing unit correction in memory failed both at 0.005289823. The alpha-zero shortcut remains intact.
- [CP04 replay](evidencias/fortaleza_04_05/gains.csv) reproduced all fields, SHA-256 with LF `38076493e8adbed428aa8bff44e736e299b2ee2caed49b96767ba1d2e1e528b2`. The 58 positives, ten controls and two nonlinear cases are keyed by case and alpha. For the 1 px, 32 px wavelength, 20 Hz challenges at 5 and 10 the gain fell more than 15% below ideal. The historical clipped counts were 0 and 108,360 of 552,960. This exact regression signature is specific to the frozen synthetic data. Neither case qualifies for gain validation.
- `f45e00e` · [CLI](../src/evm.py). In new `evm.json` exports, `alpha` is additional gain. `ideal_nominal_total` replaces `ideal_total` and means 1 + α. For detail l, the ideal factor is 1 + α wₗ H(f). `ideal_plateau_levels` assumes H = 1. The residual stays at unity. Zero weights disable amplification. `measured_gain` is null. The exploratory CLI checks encoding and file timing without assessing quantitative validity. CP04 separately measures the band RMS ratio when defined.
- `12ce877` · [Ruler](../src/experiment.py) and [fan](../src/field_study.py). Checks cover N including parity, cadence, bin spacing, grid, peak, five-bin power and units. The fan fixture now supplies the channel metadata used in production. All previous assertions remain. [C1](contratos_cp02.md) permits equal k/N across different file cadences. Two ruler comparisons use cycles/frame only. The target's 20 file Hz corresponded to 19.995826 and 19.996662 control file Hz. Three pairs had equal grids. All prior fields matched the five CP02 comparisons recomputed from hash-checked A/F series. Replay of the fixed CP06 fan crops matched all prior fields in 48 channels and 12 contrasts. Only metadata changed. `above_3x` excludes the floor. A false detection flag means no certified detection. G3 still requires a transferable floor, valid geometry, stability and confounder checks.
- [Full regression](evidencias/fortaleza_08a/regression.txt) · **227 passed** including the 191 prior cases. No dependencies installed. Same [CP08 environment](cp08.md). The private run folder is `outputs/fortaleza_08a_c7d8fc8d/`. CP04 took 12.79 s with 121 MiB recorded peak and the fan replay took 6.26 s with 109.49 MiB recorded peak. No new video search, guard sweep or benchmark.

Use the environment variables from the regression log in PowerShell, then run the following from the project root. Only the last command needs private CP01 inputs. The ruler check used the existing CP02 `final/pair/*/*/signals.csv` A/F positions and saved 30 file Hz timing records through `analyze` and `_comparisons`.

```powershell
$py = ".venv/Scripts/python.exe"
$run = "outputs/" + [guid]::NewGuid().ToString("N")
& $py -B -m src.evm_validation "$run/validation"
if ($LASTEXITCODE) { throw "CP04" }
& $py -B -m pytest -p no:cacheprovider -o addopts= --rootdir=. -q tests
if ($LASTEXITCODE) { throw "Regression" }
$seal = (Get-Content outputs/fortaleza_06_07/fan/study.json -Raw | ConvertFrom-Json).cp01
& $py -B -m src.field_study fan "$run/fan" outputs/fortaleza_00a outputs/fortaleza_01 $seal
```

## Checkpoints and gates

The [original plan](../planejamento_pdi/11_CHECKPOINTS_E_ESTABILIDADE.md) remains historical. [Evidence index](evidencias/README.md).

| Checkpoint | Planned gates | Actual scope |
|---|---|---|
| CP00/00A and CP01 | Foundation, G0/G1 | Planning and file screening with reservations. Physical G1 blocked. |
| CP02 | G2/G3 | G2 passed in scope. G3 exploratory, quantitatively inconclusive. |
| CP03 | G4 | G4 and initial synthetic G5 passed in scope. |
| CP04 | G5 | Expanded synthetic G5 passed in scope. |
| CP05 | G6 | Ruler diagnostic only. G6 blocked. |
| CP06 | G7 | Field investigation. G6 blocked for both scenes. |
| CP07 | G8 | Optimization within G4/G5. G7 and G8 remain pending. |
| CP08/08A | Added later | Audit and targeted verification. No new gate promotion. |

[Original G6](../planejamento_pdi/06_CRITERIOS_DE_APROVACAO.md) requires **one eligible real pair**, ten screening decisions and at least six matched records (target and control × 0/5/10). Both scenes need not pass. G3, G5, T09, comparable parameters, required artifacts and reporting of negative cases still apply.

## Future work only

**08B.** Prioritize independent checks of edge bias, oblique textures, mixed tones and direct versus subtracted corrections (A09–11, A19). Check a bounded memory pilot, distinguish cache equivalence from historical performance, record exact versions and plan clean Windows reproduction with a reviewed private-data boundary (A12–15, A17–18).

**08C.** A falsifiable hypothesis for the [existing ruler tails](evidencias/fortaleza_06_07/boundaries.csv) is that changing FFT grids contributes to guard sensitivity. The 240 useful frames plus 120/48 or 240/96 real guards give 408 or 576 frames. Reflection of 240 on each side gives different FFT lengths of 888 and 1056. A single prospective comparison could fix both at 1056 using 324 and 240 reflected samples per side respectively, on both recordings. Reflection extent also changes, so this probes sensitivity without isolating causality. It adds no real context. Freeze the design first and check synthetic filter equivalence, G3 prerequisites and full-context linearity before field use. Keep the cores, controls, 18–22 file Hz band, 2 Hz transition, weights and 1% rule. If any prerequisite fails or either matched error exceeds 1%, stop. Retain earlier failures. No such trial was run and no recovery is assured.
