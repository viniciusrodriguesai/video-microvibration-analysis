# video-microvibration-analysis
Computer vision and digital signal processing project for contactless microvibration detection, motion amplification, and frequency estimation from standard video using Eulerian Video Magnification, Laplacian pyramids, and temporal FFT filtering. The project scope includes experimental validation, quantitative analysis, and reproducible Python implementations.

## Etapa atual

Inspeção de metadados e frames, sugestão de regiões de interesse (ROIs) e validação inicial com um par sintético. A aquisição de vídeos reais e a validação experimental continuam pendentes. Consulte o [registro da etapa](STATUS.md).

## Executar no Windows com PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src generate outputs/synthetic --frequency-hz 5 --amplitude-px 0.7 --fps 120 --duration-s 4 --noise-std 2 --seed 0
.\.venv\Scripts\python.exe -m src validate outputs/synthetic outputs/validation
.\.venv\Scripts\python.exe -m pytest --basetemp=outputs/pytest-etapa-1
```

Use diretórios novos em `generate`, `inspect` e `validate`. O par acima usa 4 segundos a 120 FPS, com 20 ciclos de 5 Hz e amplitude de 0,7 pixel. O controle mantém a borda estática e recebe a mesma sequência de ruído com desvio padrão de 2 níveis de luminosidade. `validate` grava os frames selecionados, a imagem com ROIs, o manifesto e `validacao.json`.

Para inspecionar um arquivo avulso, informe o caminho, um ID estável e a condição. Veja os parâmetros com `python -m src inspect --help`. Registre `--capture-fps` apenas quando houver confirmação independente da taxa de aquisição.

O [protocolo de inspeção](docs/inspecao.md) descreve o manifesto, a interpretação da duração e a revisão das ROIs.
