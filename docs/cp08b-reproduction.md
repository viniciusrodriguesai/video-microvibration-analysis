# CP08B · Public reproduction

## Tested configuration

Windows 11 Home Single Language 10.0.26300 x64, Core i5-1235U, 12 logical
processors, 16,454,388 KiB visible RAM. PowerShell 5.1.26100.9818 and Git
2.47.1.windows.1. CPython 3.11.0 AMD64 (MSC 1933, Oct 24 2022), pip 22.3,
setuptools 65.5.0. The [Windows lock](../requirements-win311.lock) records all
18 other distributions from the project environment, including NumPy 2.4.6,
SciPy 1.17.1, OpenCV Python 4.14.0.94, Matplotlib 3.11.2 and pytest 9.2.0.
All 18 exact pins and the five direct ranges matched installed metadata.
`pip check` found no broken requirements. No local installation. Version pins
do not guarantee wheel availability, binary identity or identical timings.
A new Windows environment would need Python 3.11.0 x64 and binary wheels for
the lock. The CI file contains the isolated install command.

OpenCV reported prebuilt FFmpeg with avcodec 61.19.100, avformat 61.7.100,
avutil 59.39.100 and swscale 8.3.100. Synthetic codec tests require FFV1 in AVI
and FFmpeg decoding via OpenCV. Neither ffmpeg nor ffprobe was on PATH.
No standalone executable is needed for these checks. Historical [00A packet
extraction](../planejamento_pdi/00_AUDITORIA_INICIAL.md) used external FFmpeg
9.0.2 and private HEVC sources. Rechecking HEVC and presentation timestamps
also requires a compatible decoder and the original timing references.

Memory monitoring uses Windows x64 kernel32 and psapi. Keep at least 512 MiB
free and peak working set ≤min(768 MiB, 45% of initially free memory).
Run one job at a time. On memory failures stop, retain logs and use a new
destination after resources recover. The experiment runner uses one OpenCV
thread. The filter uses a single FFT worker.

## From the repository root in PowerShell

Use the prepared project environment. Each output directory must be new.

```powershell
$py = ".venv/Scripts/python.exe"
$env:OPENBLAS_NUM_THREADS = "1"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
$env:PYTHONUTF8 = "1"
$env:MPLBACKEND = "Agg"
$run = "outputs/" + [guid]::NewGuid().ToString("N")
& $py -B -m pip check
if ($LASTEXITCODE) { throw "Dependencies" }
& $py -B -m src.cp08b "$run/synthetic"
if ($LASTEXITCODE) { throw "Synthetic execution" }
& $py -B -m src.cp08b_benchmark "$run/pilot"
if ($LASTEXITCODE) { throw "Pilot" }
& $py -B -m pytest -p no:cacheprovider -o addopts= --rootdir=. -q tests
if ($LASTEXITCODE) { throw "Regression" }
```

A completed synthetic run writes every scenario, including failed challenges.
Check the outcome columns and [frozen protocol](cp08b-protocol.md).
Compare CSV by fields or normalize CRLF to LF before hashing. The archive
uses LF. Wall time and telemetry vary. The [pilot](evidencias/fortaleza_08b/pilot/summary.json)
requires complete paired trials and checks its numerical and memory criteria.
For older synthetic commands see [CP03](cp03.md) and [CP04](cp04_05.md).

The [workflow](../.github/workflows/synthetic.yml) targets Windows Server 2022
x64 with pinned actions, read-only repository contents, no saved checkout
credentials, no field assets and no artifact upload. It runs the regression
including FFV1 tests, small synthetic controls and evidence checks. The longer
experiment matrix and timing pilot are manual. Local YAML parsing used the
already installed system PyYAML 6.0.3 separately from project execution.
At the time of the original report, GitHub Actions and a fresh installation
were unverified. The [two subsequent runs](cp08c.md) verified installation,
exposed a cross-drive bug and confirmed the follow-up fix with 255 passes.

## Private boundary

The public tree supports synthetic generation, numerical regression and checks
on archived tables. To replay field processing one needs the ten exact MOVs,
private 00A references including images, matching ROIs and configuration,
sealed CP01 crops, timing and integrity records or the means to regenerate
and verify them, then the corresponding intermediate trajectories. Public
hashes and PTS alone cannot recover pixels, verify acquisition time, or
recreate the seal. Do not substitute similarly named clips. See [ingest](ingestao.md)
and the [evidence inventory](evidencias/README.md).

Review paths, text, images and Git metadata on each outgoing change. Ignore
rules also cover misplaced video and binary crop extensions. They cannot
protect renamed files, tracked content, private stills or forced additions.
