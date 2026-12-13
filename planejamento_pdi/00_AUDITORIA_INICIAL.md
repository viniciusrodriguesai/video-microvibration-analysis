# 00 · Auditoria inicial de video-microvibration-analysis

**PDI/UFPB · trabalho individual · 12/12/2026 · versão 1.0 do planejamento**
Base local `814576a476decfcedf68e409bcc88395ae1f4862`. Escopo limitado à auditoria, execução dos testes e planejamento. A próxima fase depende de aprovação do aluno.

## Decisão executiva

**Prontidão diagnóstica de 33,25/100.** A base de inspeção e o ensaio sintético são reproduzíveis neste ambiente. O código atual não faz magnificação Euleriana. As dez gravações candidatas estão disponíveis neste computador fora do repositório. A prioridade é associar condição, tempo e controle a um par defensável, validar o estimador na orientação correta e implementar a filtragem temporal por pixel nas bandas de uma pirâmide Laplaciana. A frequência física das gravações não foi determinada nesta auditoria.

O tema individual já consta na planilha da turma. O aviso do professor em 12/12 substitui o seminário previsto no roteiro pela apresentação em vídeo assíncrono, de até dez minutos para este aluno e entrega até 17/12 às 10h. Manter 14/12 para fechar o pacote, 15/12 para ensaiar e 16/12 para gravar e apresentar. Confirmar como entregar código, slides e relatório impresso.

| Para verificar | Documento |
|---|---|
| Justificativa da nota, equações e distinção entre Wu et al. e as escolhas do projeto | [01 · Diagnóstico técnico](01_DIAGNOSTICO_TECNICO.md) |
| Fontes do professor, entregáveis e evidências faltantes | [02 · Matriz de requisitos](02_MATRIZ_DE_REQUISITOS.md) |
| Fases, arquivos e dependências | [03 · Plano mestre](03_PLANO_MESTRE.md) |
| Riscos e contingências | [04 · Matriz de riscos](04_MATRIZ_DE_RISCOS.md) |
| Decisões pós-coleta, medições e controles | [05 · Protocolo experimental](05_PROTOCOLO_EXPERIMENTAL.md) |
| Testes existentes e testes de aceitação propostos | [06 · Critérios de aprovação](06_CRITERIOS_DE_APROVACAO.md) |
| Caminho crítico e agenda | [07 · Cronograma](07_CRONOGRAMA.md) |

## 1 · Estado preservado

- `git --no-optional-locks status --branch --short` mostrou `## main...origin/main`, sem caminhos modificados ou não rastreados antes desta auditoria. Uma branch local, referência remota **local** no mesmo commit, sem tags ou stashes listados. Nenhum fetch ou contato com o repositório remoto. Não se afirma sincronia atual com o servidor.
- `git log --all --stat` mostrou dois commits em 04/12/2026, hora local. `565b0bd` às 10h08 criou licença, README e exclusões. `814576a` às 14h50 acrescentou inspeção, validação sintética e testes. Nenhum vídeo bruto no histórico local listado.
- Revistos os 14 arquivos rastreados e o inventário de ignorados por `git ls-files --others -i --exclude-standard` e `git status --ignored=matching --short`. Configuração local inspecionada por nomes de chaves, sem revelar URL privada ou credenciais. Nenhum hook ativo em `.git/hooks`, nem exclusão local ativa em `.git/info/exclude`. Não havia `AGENTS.md` no projeto nem pasta `planejamento_pdi`.
- Nenhum fonte, teste, manifesto existente, original ou resultado anterior foi editado. Os testes e a réplica sintética usaram diretórios inéditos no temporário do Windows. Preservados, sem limpeza. Sem instalação, publicação, push, adição ao índice ou envio de material a terceiros. Leituras das fontes conectadas, referências públicas e verificações locais não incluíram upload de vídeo.

| Caminho | Verificação |
|---|---|
| `README.md` e `STATUS.md` | Documentam a etapa inicial e execução no Windows de 04/12. A pendência de aquisição foi superada no sentido de disponibilidade de arquivos. Validação real continua aberta. |
| `LICENSE` e `.gitignore` | MIT para o projeto. Não inferir direito de divulgar cenas pessoais. Exclusões nas linhas 226–229 cobrem `data/raw/*` e `outputs/*`, salvo manifesto e marcador. Um MOV na raiz e o próprio planejamento não ficam protegidos por essas regras. |
| `requirements.txt` | Cinco dependências diretas com limites de versão. Não há arquivo de travamento, configuração de integração contínua ou configuração pytest própria no projeto. |
| `docs/inspecao.md` | Procedimento de inspeção, duração aproximada, ROIs e critério do sintético. Não é prova de execução nas tomadas reais. |
| `data/raw/manifest.csv` | Só duas linhas de dados sintéticos. SHA-256 idêntico ao manifesto de `outputs/validation`. `data/raw` não contém originais. |
| `outputs/.gitkeep` | Único arquivo de saída rastreado. |
| `src/__init__.py` e `src/__main__.py:15–66` | Descrição de pacote e CLI `generate`, `inspect`, `validate`. Códigos de retorno 0, 1 para reprovação da validação e 2 para erros tratados. |
| `src/video.py`, `src/synthetic.py`, `src/validation.py` | Lidos na íntegra. Decodificação, exportação e validação restrita ao par sintético. Ver [01](01_DIAGNOSTICO_TECNICO.md). |
| `tests/test_video.py` | Único módulo de teste, seis funções de teste e nove casos após parametrização. |
| Ignorados no início | 9.294 arquivos em `.venv`, cinco caches em `src`, um em `tests` e 89 arquivos sob `outputs`. Ambiente inventariado por arquivos, configuração e pacotes, sem auditar internamente o código de terceiros. |
| `outputs/pytest-etapa-1` e `outputs/pytest-pre-push` | 37 arquivos por execução antiga. Configurações, inspeções, pequenos AVIs, arquivo inválido de teste, PNGs e manifestos. Os dois JSON de validação indicam o mesmo caso curto de 6 Hz. |
| `outputs/synthetic` e `outputs/validation` | 3 e 12 arquivos, respectivamente. Vídeos FFV1, configuração, manifesto, resultado, JSON de inspeções, amostras 0/240/479 e sobreposições. Nenhuma evidência real ou clipe EVM nessas saídas. |

## 2 · Ambiente e testes efetivamente executados

Windows 11 Home Single Language, i5-1235U, 12 processadores lógicos, 16.454.388 KiB de RAM visível e 991.768 KiB livres na primeira consulta. Cerca de 645 GB decimais livres no disco C. A memória disponível varia. Ambiente `.venv` isolado, Python 3.11.0, backend FFmpeg no OpenCV. `python -B -m pip --disable-pip-version-check check` do ambiente retornou `No broken requirements found.` Não se testou instalação limpa.

| Pacote | Limites declarados | Instalado |
|---|---|---|
| opencv-python | ≥4.10, <5 | 4.14.0.94, módulo cv2 4.14.0 |
| numpy | ≥1.26, <3 | 2.4.6 |
| scipy | ≥1.13, <2 | 1.17.1 |
| matplotlib | ≥3.8, <4 | 3.11.2 |
| pytest | ≥8, <10 | 9.2.0, pluggy 1.7.0 |

Os testes foram lidos antes da execução. Eles usam `tmp_path`, geram vídeos sintéticos e exercitam localmente a CLI. O comando do README reutiliza uma base já existente que o pytest pode limpar. Foi usado um novo GUID por execução, `-B` para evitar bytecode e plugins externos automáticos desabilitados no subprocesso. A primeira execução mostrou configuração herdada de `../pyproject.toml` com `-q --disable-warnings --maxfail=1`. A segunda anulou essas opções, explicitou a raiz e selecionou `tests`.

```powershell
$py = ".\.venv\Scripts\python.exe"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
$base = Join-Path ([IO.Path]::GetTempPath()) ("pdi00-" + [guid]::NewGuid().ToString("N"))
if (Test-Path -LiteralPath $base) { throw "Destino ocupado" }
& $py -B -m pytest -p no:cacheprovider --basetemp="$base" -v
$base = Join-Path ([IO.Path]::GetTempPath()) ("pdi00-" + [guid]::NewGuid().ToString("N"))
if (Test-Path -LiteralPath $base) { throw "Destino ocupado" }
& $py -B -m pytest -p no:cacheprovider --basetemp="$base" -o addopts= --rootdir=. -v tests
```

| Execução em 12/12 | Evidência em `%TEMP%` | Resultado observado |
|---|---|---|
| Suíte 1 | `pdi00-11abbed243db4f09a9336a305dc2ea7a` | 9 coletados, 9 aprovados, 0 falhas em 34,58 s, saída 0 |
| Suíte 2 | `pdi00-842a4bc6336d4f668e492c6de4614ed3` | 9 coletados, 9 aprovados, 0 falhas em 19,37 s, saída 0 |
| Réplica CLI | `pdi00-cli-1fa58c68bde4469baa13e02e8b97608f` | `generate` e `validate` concluídos, saída 0 |

São os mesmos nove casos. A variação de tempo não comprova otimização. Cobertura demonstrada por `tests/test_video.py`, linhas 22–32 (inexistente e inválido), 35–70 (inspeção com captura ausente ou 240, arquivo 48 FPS, integridade e colisão), 73–86 (pico e controle), 89–98 (amostras sem ruído e diretório repetido), 101–106 (FPS zero, frequência em Nyquist, ruído negativo). A verificação estática usa os quadros amostrados. Não há medição de cobertura por linha.

**Reprodução do ensaio já existente** em diretório temporário novo, com as mesmas opções documentadas.

```powershell
$base = Join-Path ([IO.Path]::GetTempPath()) ("pdi00-cli-" + [guid]::NewGuid().ToString("N"))
if (Test-Path -LiteralPath $base) { throw "Destino ocupado" }
& $py -B -m src generate "$base\synthetic" --frequency-hz 5 --amplitude-px 0.7 --fps 120 --duration-s 4 --noise-std 2 --seed 0
& $py -B -m src validate "$base\synthetic" "$base\validation"
```

| Caso exclusivamente sintético | Quadros / FPS | Entrada → pico | Δf | RMS alvo / controle |
|---|---|---|---|---|
| Teste curto, pico de 0,6 px, σ=1, semente 7 | 24 / 48 | 6 → 6 Hz | 2 Hz | 0,435478 / 0,028653 px |
| CLI, pico de 0,7 px, σ=2, semente 0 | 480 / 120 | 5 → 5 Hz | 0,25 Hz | 0,496762 / 0,051144 px |

Todos os 14 arquivos da réplica que não dependem do caminho foram idênticos por SHA-256 aos correspondentes já existentes. O 15º, `manifest.csv`, mudou no campo `origem` devido ao caminho temporário. O controle tem deslocamento imposto zero, mas o ruído afeta a estimativa. Não se mediu frequência física do ventilador ou da régua.

## 3 · Inventário das gravações reais

Duas pastas do Drive com o mesmo nome. A pasta com vídeos contém três subpastas e dez arquivos avulsos. A homônima dentro de Projeto Final não apresentou filhos na listagem. Não houve download. A correspondência entre Drive e disco é por nome e quantidade de bytes. Não foram comparados hashes remotos.

**Diretório local** · `~/Estudo/UFPB/PDI/projeto/`, fora do Git auditado. As três subpastas organizadas no Drive somam **1.060.153.995 bytes**. O aparelho iPhone 14 Pro e as taxas nominais são informações do aluno. IDs candidatos usam os sufixos de `IMG_####.MOV`.

| Grupo no Drive | Subpasta local usada | IDs propostos | Condição |
|---|---|---|---|
| videos regua 120 fps | `videos` | R7270, R7271, R7272 | Régua, 120 FPS alegados. Repouso, excitação e repetições a conferir |
| videos regua 240 fps | `videos_novos` | R7273, R7274, R7275 | Régua, 240 FPS alegados. Pareamento com os anteriores a conferir |
| videos ventilador | `videos ventilador` | V7280, V7281, V7282, V7283 | Ventilador, 240 FPS alegados. Um desligado e três velocidades informados, sem associar IDs pela ordem |

Os 19 MOV locais foram inventariados. As cópias 7273 e 7274 em `videos` e `videos_novos` têm SHA-256 idêntico entre pastas. Os outros sete fora da seleção são 7269 e `IMG_E7269` até `IMG_E7274`. As seis variantes E indicam 30 FPS e durações maiores. Exemplo local, 7274 tem 15,69 s enquanto E7274 tem 89,50 s. O número 7269 não identifica um controle confirmado. Na raiz avulsa do Drive há 7269 em duas versões, 7270–7272, 7274 e E7269–E7272, total de 811.422.023 bytes. O avulso `IMG_7274.mov` tem 167.128.301 bytes e o candidato da subpasta 125.294.300. Não consolidar pelo nome nem pela diferença entre MOV e mov.

### Impressões digitais dos candidatos locais

| ID | Bytes | SHA-256 por `Get-FileHash` |
|---|---:|---|
| R7270 | 45630100 | `31E673A90E7ECF0B41D7A8D6E46224F0F1CB75C1CF8525C05B041AE5DACD9B10` |
| R7271 | 45592901 | `DF99E6D22EB0577DC92397D0D38220906E87BE08092C1F1712C442039FDABCB0` |
| R7272 | 57075174 | `0E72B8C41952CABE95854FB8D95908FAB957F23342DC8B978C4D6833B72F59F2` |
| R7273 | 156882942 | `F9D6C14A488E58D7C099135C389A42C3B633BC8D6E71D29626CC37B4B3120BAA` |
| R7274 | 125294300 | `39751CB5DA8794F2BA12E4FA49136D87A94752E52EC00AB62731DF7EC71F0F8D` |
| R7275 | 123600408 | `1CEB0EDAE37C5B5B571809F76FA371F45DADC6508551C59A314B88A30DFAEB79` |
| V7280 | 127145888 | `54739BC91ED116FF960AA85083FE7247B80E834AD71ED823B9867603F90B9F13` |
| V7281 | 126630057 | `1436CC3CAE35A1686A34B12C1B7651084202ED112F5D388085E4860BF575A84D` |
| V7282 | 133272273 | `973763966BFA4C517CD02C98191918356771967BB4968CC234184F1AC3836156` |
| V7283 | 119029952 | `B1A9DC23E1B16CBE9E3A289D7B69DF5CE62855E5202CE46FC73205F65758F836` |

### Base temporal observada no arquivo

`ffprobe` não foi encontrado no PATH. Foi usado o FFmpeg 9.0.2 já presente em `imageio_ffmpeg/binaries` do Python do usuário, externo à `.venv`. As dez candidatas indicam HEVC Main, 1920×1080, yuv420p, BT.709, com `full-frame-rate-playback-intent=0`. A etiqueta sozinha não resolve a relação com a aquisição. Os tempos abaixo são do contêiner. FPS arredondado pelo FFmpeg. PTS em ordem de apresentação, primeiro igual a zero, base 1/2400 s. Cada célula final mostra intervalo em ticks × ocorrências.

| ID | Duração s | FPS de arquivo | Pacotes de vídeo | Último PTS | Diferenças de PTS |
|---|---:|---:|---:|---:|---|
| R7270 | 16,06 | 119,92 | 1926 | 38526 | 19×1, 20×1897, 21×27 |
| R7271 | 16,03 | 119,92 | 1922 | 38446 | 19×2, 20×1891, 21×28 |
| R7272 | 15,83 | 119,92 | 1898 | 37966 | 20×1871, 21×26 |
| R7273 | 15,65 | 239,97 | 3756 | 37554 | 9×4, 10×3743, 11×8 |
| R7274 | 15,69 | 239,97 | 3765 | 37644 | 9×10, 10×3740, 11×14 |
| R7275 | 15,46 | 239,98 | 3710 | 37093 | 9×3, 10×3700, 11×6 |
| V7280 | 15,87 | 239,97 | 3808 | 38074 | 9×4, 10×3795, 11×8 |
| V7281 | 15,84 | 239,97 | 3802 | 38014 | 9×5, 10×3787, 11×9 |
| V7282 | 17,33 | 239,98 | 4158 | 41574 | 9×3, 10×4147, 11×7 |
| V7283 | 15,78 | 239,97 | 3788 | 37874 | 9×5, 10×3773, 11×9 |

Foram contados 32.533 pacotes do primeiro fluxo de vídeo, sem PTS iguais após ordenação. Há variações de um tick em torno de 20 ou 10 ticks por quadro. Não se pode concluir cadência física perfeitamente constante. A extração dos PTS usou cópia de pacotes para a saída textual padrão. A conferência de conteúdo usa decodificação para vídeo bruto com saída apenas de assinaturas. [Descrição do framecrc no FFmpeg](https://ffmpeg.org/ffmpeg-formats.html#framecrc).

```powershell
# $ff representa o executável local verificado e $arquivo uma entrada MOV local.
& $ff -v error -nostdin -protocol_whitelist file -i $arquivo -map 0:v:0 -c:v copy -f framecrc pipe:1
& $ff -v error -xerror -nostdin -threads 2 -protocol_whitelist file -i $arquivo -map 0:v:0 -an -fps_mode passthrough -c:v rawvideo -threads:v 1 -f framecrc pipe:1
```

**Resultado da decodificação completa em 12/12.** O FFmpeg terminou com código 0 em cada um dos dez arquivos. Os quadros decodificados coincidiram, linha por linha, com a coluna de pacotes da tabela acima. Foram 5.746 quadros no grupo R7270–R7272, 11.231 no grupo R7273–R7275 e 15.556 no grupo V7280–V7283. Total de **32.533 quadros**. Ao comparar o sexto campo de cada linha de dados do `framecrc` sobre vídeo bruto com o anterior da mesma tomada, houve **0 assinaturas Adler-32 iguais em 32.523 pares consecutivos**. A contagem e o conteúdo foram verificados com FFmpeg, separadamente do leitor OpenCV do projeto.

**Conferência da auditoria.** Dez hashes locais recomputados e iguais à tabela, dez correspondências de nome e tamanho no Drive e dez hashes distintos entre candidatas. As distribuições de intervalos reproduzem as contagens e os PTS finais. A nota foi recalculada a partir das oito linhas de pesos. A verificação local dos documentos abrangeu nomes, UTF-8, links relativos e estado Git sem mudanças nos 14 arquivos rastreados.

A conferência visual de condições, estabilização, rotação, luz, controle e eixo de movimento pertence ao protocolo posterior. A checagem de assinaturas de quadros consecutivos não testa duplicatas aproximadas após recompressão, interpolação, velocidade real ou identidade do conteúdo com o Drive.

## 4 · Skills e fronteira da auditoria

As 30 skills solicitadas estão presentes como `SKILL.md` no catálogo e no disco. Disponibilidade do arquivo não implica presença de todas as dependências opcionais. Nenhum script de skill foi executado. A aplicação das orientações foi limitada ao trabalho atual.

| Grupo | Usadas no PROMPT 00 | Disponíveis, sem aplicação nesta etapa |
|---|---|---|
| Especialização | `video-microvibration-analysis` com as quatro referências locais, `signal-processing` | `scipy`, `python-opencv`, `scikit-image` |
| Metodologia | `scientific-critical-thinking`, `experimental-design` para planejar a comparação futura e evitar pseudorreplicação | `statistical-analysis`, `uncertainty-and-units`, `literature-review`, `peer-review` |
| Engenharia | `writing-plans`, `verification-before-completion` | `executing-plans`, `test-driven-development`, `systematic-debugging`, `requesting-code-review` |
| Auditoria crítica | Avaliação coberta pela skill científica e por evidência direta | `anti-sycophancy`, `critical-thinking`, `devils-advocate`, `epistemic-challenge`, `ground-truth`, `redteam`, `self-eval` |
| Produção e vídeo | Sem produção de mídia nesta fase | `scientific-visualization`, `scientific-writing`, `scientific-schematics`, `scientific-slides`, `inspect`, `video-transformation` |

Também usadas as skills de Google Drive, Google Docs, Google Sheets e PDF para consulta a fontes. O uso das bibliotecas OpenCV e SciPy na execução local é distinto do uso de skills com nomes semelhantes. Não houve revisão por pares independente. A matriz preserva espaço para revisão pelo aluno e por terceiros autorizados.

## 5 · Confirmações que afetam o próximo passo

1. Identificar por sufixo as condições de 7270–7275, inclusive repouso, intensidade de excitação e diferenças de montagem. Informar se 7269 é teste, controle ou outra tomada.
2. Associar 7280–7283 ao desligado e às velocidades. Confirmar suporte da câmera, iluminação e referências fixas conhecidas. Se desconhecido, manter essa indicação.
3. Informar modo de gravação e rota de transferência dos arquivos sem E, cortes, retiming, estabilização e eventual referência independente. Indicar tomadas já examinadas e critérios escolhidos após ver resultados.
4. Confirmar se existe instrução mais recente sobre via impressa e entrega de código e slides. O registro do tema foi verificado.
5. Aprovar o plano e o início da fase seguinte. A aprovação para desenvolvimento não abrange publicação ou envio.
