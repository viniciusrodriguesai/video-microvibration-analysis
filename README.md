# video-microvibration-analysis
Computer vision and digital signal processing project for contactless microvibration detection, motion amplification, and frequency estimation from standard video using Eulerian Video Magnification, Laplacian pyramids, and temporal FFT filtering. The project scope includes experimental validation, quantitative analysis, and reproducible Python implementations.

## Etapa atual

O [CP02](docs/cp02.md) acrescenta medição subpixel normal à borda, análise espectral,
controles sintéticos e comparação exploratória da régua. Veja os [contratos](docs/contratos_cp02.md),
o [estado dos portões](STATUS.md) e o [protocolo de ingestão](docs/ingestao.md).
A escala física continua bloqueada. O projeto ainda não implementa EVM.

## Executar no Windows com PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$run = "outputs/" + [guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe -m src generate "$run/synthetic" --frequency-hz 5 --amplitude-px 0.7 --fps 120 --duration-s 4 --noise-std 2 --seed 0
.\.venv\Scripts\python.exe -m src validate "$run/synthetic" "$run/validation"
.\.venv\Scripts\python.exe -B -m src trials "$run/cp02"
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -o addopts= --rootdir=. -v tests
```

Use diretórios novos em `generate`, `inspect` e `validate`. O par acima usa 4 segundos a 120 FPS, com 20 ciclos de 5 Hz e amplitude de 0,7 pixel. O controle mantém a borda estática e recebe a mesma sequência de ruído com desvio padrão de 2 níveis de luminosidade. `validate` grava os frames selecionados, a imagem com ROIs, o manifesto e `validacao.json`.

Para inspecionar um arquivo avulso, informe o caminho, um ID estável e a condição. Veja os parâmetros com `python -m src inspect --help`. Registre `--capture-fps` apenas quando houver confirmação independente da taxa de aquisição.

O [protocolo de inspeção](docs/inspecao.md) descreve o manifesto, a interpretação da duração e a revisão das ROIs.
