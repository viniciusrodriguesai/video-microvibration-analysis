# video-microvibration-analysis
Computer vision and digital signal processing project for contactless microvibration detection, motion amplification, and frequency estimation from standard video using Eulerian Video Magnification, Laplacian pyramids, and temporal FFT filtering. The project scope includes experimental validation, quantitative analysis, and reproducible Python implementations.

## Etapa atual

O desenvolvimento científico e computacional foi encerrado com a aprovação
do [CP11](STATUS.md) em 16/12/2026. A rubrica diagnóstica interna ficou em
**83,00/100**. G3 permanece quantitativamente inconclusivo. A impressão
(G7), os ensaios, a gravação, a conferência e a entrega (G8) seguem pendentes.

O [CP08D](docs/cp08d.md) foi concluído e publicado em
[`6e54e8d`](https://github.com/viniciusrodriguesai/video-microvibration-analysis/commit/6e54e8d2e96b7159addece911fef29dd17f6f20e).
O [histórico de encerramento](STATUS.md) registra a conclusão após a retomada.
Na régua, o pico de 20 Hz no tempo do arquivo permanece sem confirmação
da frequência fundamental mecânica. No ventilador, a modulação do brilho
das pás limita a interpretação do movimento do suporte. G1 físico e G6
continuam bloqueados nas duas cenas.

No ensaio sintético com contexto ampliado, a discrepância máxima entre
correções foi de 0,2083%. O resultado de 2,7695% do [CP08C](docs/cp08c.md)
permanece válido para a configuração sintética original em movimento.

O [CP08B](docs/cp08b.md) foi aprovado e publicado no escopo reportado.
Consulte o [registro das duas execuções da CI](STATUS.md),
os [comandos de reprodução sintética no Windows](docs/cp08b-reproduction.md)
e o [manifesto de versões](requirements-win311.lock).

O [CP08](docs/cp08.md) reúne a auditoria científica e técnica.
O [pacote científico](docs/evidencias/fortaleza_08/README.md) traz
equações, [resultados e gráficos](docs/evidencias/fortaleza_08/resultados.md)
e roteiros para o relatório e a apresentação. A validação quantitativa da EVM
é sintética. G1 físico e G6 permanecem bloqueados nas gravações reais.

O exemplo de borda abaixo e a textura inicial do CP03 usam 5 Hz. A comparação
nominal dos CP04 e CP07 usa uma textura de 20 Hz. O pico de 20 Hz da régua
refere-se ao relógio do arquivo e não estabelece a frequência física.

O [CP03](docs/cp03.md), publicado como `v0.4-evm`, implementa amplificação Euleriana
linear por pirâmide Laplaciana e FFT temporal. Os [CP04 e CP05](docs/cp04_05.md)
ampliam a validação para 70 combinações sintéticas e comparam a sensibilidade da
régua às guardas temporais. O controle converge com mais contexto. No alvo, a
intervenção seguinte limita o contexto disponível e G6 continua bloqueado.
Os [CP06 e CP07](docs/cp06_07.md) registram os dois experimentos reais,
o comparativo de desempenho e os comandos de reprodução. A EVM reutiliza
os detalhes filtrados entre ganhos. O suporte do ventilador é rastreável,
mas a coincidência com a modulação das pás impede atribuição mecânica.
Veja os gráficos [sintético](docs/evidencias/fortaleza_06_07/synthetic.png)
e [experimental](docs/evidencias/fortaleza_06_07/field.png), a
[tabela consolidada](docs/evidencias/fortaleza_06_07/comparison.csv)
e o [estado dos portões](STATUS.md).

## Executar no Windows com PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$run = "outputs/" + [guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe -m src generate "$run/synthetic" --frequency-hz 5 --amplitude-px 0.7 --fps 120 --duration-s 4 --noise-std 2 --seed 0
.\.venv\Scripts\python.exe -m src validate "$run/synthetic" "$run/validation"
.\.venv\Scripts\python.exe -m src evm "$run/synthetic/vibracao.avi" "$run/evm" --roi 64 16 64 96 --frames 0 480 --keep 120 360 --band 4 6 --transition 0.5 --pad 60 --trim 12 --weights 0 0.5 --alpha 0 1 2
.\.venv\Scripts\python.exe -B -m src trials "$run/cp02"
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -o addopts= --rootdir=. -v tests
```

Use diretórios novos em `generate`, `inspect` e `validate`. O par acima usa 4 segundos a 120 FPS, com 20 ciclos de 5 Hz e amplitude de 0,7 pixel. O controle mantém a borda estática e recebe a mesma sequência de ruído com desvio padrão de 2 níveis de luminosidade. `validate` grava os frames selecionados, a imagem com ROIs, o manifesto e `validacao.json`.

`evm` requer diretório novo, ROI em `x y largura altura` e índices iniciados em zero
com fim exclusivo. `--frames` seleciona o contexto do filtro, `--keep` seleciona o
intervalo exportado e `--trim` retira uma margem espacial após a síntese. As frequências
da CLI usam o relógio do arquivo. O comando grava AVIs em cinza, clipping pré-quantização
e telemetria. A validação de ganho e os comandos dos ensaios estão no [CP03](docs/cp03.md).

Para inspecionar um arquivo avulso, informe o caminho, um ID estável e a condição. Veja os parâmetros com `python -m src inspect --help`. Registre `--capture-fps` apenas quando houver confirmação independente da taxa de aquisição.

O [protocolo de inspeção](docs/inspecao.md) descreve o manifesto, a interpretação da duração e a revisão das ROIs.
