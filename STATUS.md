# Status do projeto

## 2026-12-16 · CP11 aprovado · Desenvolvimento encerrado

O aluno aprovou o CP11 e a rubrica diagnóstica interna de **83,00/100**.
O desenvolvimento científico e computacional está encerrado. A referência
científica permanece em `6e54e8d`. Os materiais acadêmicos seguem privados.

CP09, CP09A e CP10 aprovados pelo aluno após revisão independente.
Auditoria de entrega concluída nos nove itens de conferência. A entrega
e a gravação individual continuam pendentes. Prazo do vídeo em 17/12/2026
às 10h de Brasília, com limite de 600 s, incluindo abertura e créditos.

- Relatório definitivo conferido pelo SHA-256 de CP09A, com 17 páginas A4,
  seis seções, 11 figuras, seis tabelas e nove referências. PDFs abertos e
  renderizados localmente. Conferidos os resultados centrais, a distinção
  entre tempo de arquivo e tempo físico e os limites da validação sintética.
- PDF principal idêntico na renderização às 13 primeiras páginas da versão
  com cinco apoios. PowerPoint percorreu os 13 slides nas duas versões,
  sem diferenças visuais nas exportações. O original mantém também quatro
  recursos ocultos. A cópia principal exclui notas pessoais e o salto para
  o recurso oculto. MP4 separado conferido integralmente, 180 quadros a
  30 fps em 6 s. O ZIP anterior é de trabalho e ficou fora da entrega.
- Roteiro revisto nos slides 05 (FFT e filtro), 09 (ensaio sintético de
  20 Hz a 1/8 da velocidade) e 11 (ferramentas e testes). Estimativa de
  9min30s, já com demonstração e transições. Falta cronometrar.
- Pacote local privado separado por destinatário. Fontes, testes, licença
  e configuração comparados com a revisão pública `6e54e8d`. Instruções
  de reprodução incluídas. Nenhum material privado identificado no índice.
  [CI Windows](https://github.com/viniciusrodriguesai/video-microvibration-analysis/actions/runs/49353042172)
  confirmada com sucesso. Mantidas as evidências de 274 testes locais
  em `78cd0e8` e 274 na CI em `6e54e8d`. Sem mudança de produção,
  novos experimentos ou reexecução da suíte.

### Diagnóstico interno de prontidão

Base aprovada informada de **82,00/100**. A tabela disponível do CP09
registra 81,75. Para conciliar os 0,25 já aprovados, adota-se como hipótese
um passo de 95 para 100 em documentação, único peso de 5%. O CP11 acrescenta
um passo em atendimento ao professor pelos slides principais conferidos
(parte documental de R09) e pela preparação do código com instruções (R07).
Sem crédito por impressão, ensaios, exposição gravada ou envio. As avaliações
qualitativas não entram no cálculo. Esta estimativa não é a nota da disciplina.

| Dimensão | Peso (%) | Base reconstruída | CP11 | Parcela |
| --- | ---: | ---: | ---: | ---: |
| Atendimento ao professor | 20 | 65 | 70 | 14,00 |
| Correção matemática | 15 | 90 | 90 | 13,50 |
| Implementação computacional | 15 | 95 | 95 | 14,25 |
| Validação experimental | 15 | 55 | 55 | 8,25 |
| Qualidade e cobertura dos testes | 10 | 95 | 95 | 9,50 |
| Reprodutibilidade | 10 | 95 | 95 | 9,50 |
| Evidências e resultados | 10 | 90 | 90 | 9,00 |
| Documentação | 5 | 100 | 100 | 5,00 |
| **Total ponderado** | **100** | **82,00** | **83,00** | **83,00** |

### Portões e requisitos

- G0 com ressalvas. G1 de arquivo com ressalvas e G1 físico bloqueado.
  G2 aprovado no domínio ensaiado. G3 exploratório e quantitativamente
  inconclusivo. G4 e G5 aprovados no domínio ensaiado. G6 bloqueado nas
  duas cenas. R02 e R05 permanecem limitados ao alcance demonstrado.
- G7 parcial. Identificação, método, contribuição, ferramentas, dificuldades
  e melhorias documentados (R01, R03, R04 e R06). Código e slides prontos.
  R08 tem PDF completo e via impressa pendente, salvo dispensa expressa.
  Confirmar a logística dos anexos e da impressão. O aviso do vídeo não
  confirma a substituição da via impressa.
- G8 pendente. Faltam dois ensaios cronometrados, gravação individual,
  reprodução integral para conferir áudio, tela e duração, entrega e
  comprovantes (R07 a R10). Nenhum material acadêmico foi enviado ou publicado.

## 2026-12-14 · CP09 · Versão inicial aprovada e posteriormente revisada no CP09A

- Relatório acadêmico individual compilado em A4, com as seis seções
  solicitadas, 15 páginas, 10 figuras, 6 tabelas e 5 referências. Conferência
  das evidências, revisão simulada por IA e inspeção das 15 páginas concluídas.
  Manuscrito e materiais auxiliares permanecem privados e fora do Git.
- Diagnóstico interno proposto de **81,75/100**, avanço de 1,25 sobre CP08D.
  Atendimento ao professor de 60 para 65 pelo conteúdo do relatório (+1,00)
  e documentação de 90 para 95 pela rastreabilidade e revisão (+0,25).
  Demais notas e pesos mantidos. Não é nota oficial da disciplina.
- G0 e G1 de arquivo mantêm ressalvas. G2, G4 e G5 permanecem válidos nos
  domínios ensaiados. G1 físico e G6 bloqueados. G3 somente exploratório,
  sem aprovação quantitativa. G7 parcial, com impressão, slides e conferência
  final do pacote pendentes. G8 pendente, sem ensaios, gravação ou entrega
  aprovados. Nenhum novo experimento, alteração de produção ou reexecução
  da suíte nesta etapa.

## 2026-12-14 · CP08D · Concluído e publicado

- [Parecer final](docs/cp08d.md) com **80,50/100** na rubrica interna.
  A conclusão em `6e54e8d2e96b7159addece911fef29dd17f6f20e`, conferida em
  `origin/main` e no GitHub, sucede o registro de interrupção em `f5faef4`.
  O contexto ampliado teve discrepância máxima de 0,2083% no sintético.
  Preservadas as reprovações anteriores no par real e no sintético original.
- [Regressão local limpa](docs/evidencias/fortaleza_08d/regressao.json)
  em `78cd0e8` com 274 testes aprovados em 27,22 s. Na
  [CI Windows de 6e54e8d](https://github.com/viniciusrodriguesai/video-microvibration-analysis/actions/runs/49353042172),
  274 testes aprovados em 13,70 s. Registros distintos, sem comparação
  de desempenho entre ambientes.

## 2026-12-14 · CP08C · Concluído e publicado

- [Parecer, resultados, rubrica e reprodução](docs/cp08c.md). **79,75/100,
  recuperação 0,00**. G1 físico e G6 bloqueados, G3 inconclusivo.
  Os dois suportes passaram em tempo de arquivo e rastreio. Faltam piso
  transferível, geometria e controle de confundidores. Linearidade do alvo
  sem suporte. B/C sintético em movimento falhou com 2,7695%. B/C real e
  ganhos reais interrompidos antes da filtragem. Preservados 1,1890% e
  4,7388% históricos. Verificadas as tabelas e as diferenças assinadas.
  Sem alteração de produção. O fechamento em `cb4e225` integra a história
  publicada de `main`. As notas de abertura abaixo registram a situação
  anterior à publicação.

### Abertura, aprovação anterior e CI

- O aluno aprovou CP08B no escopo matemático e computacional, 79,75/100,
  com 253 testes na base informada. Na abertura, HEAD, origin/main e
  main consultado no GitHub público já coincidiam em
  `63a389402308e1eeebf1d73296c18f8a0732b9ad`, divergência 0/0.
  Conferida a cadeia linear `2d04a82 → 409f48b → 057775a → 6f174a8 →
  fa6c3e9 → e9f6c74 → 63a3894`. Os cinco commits autorizados e a correção
  seguinte já estavam publicados. Nenhum novo push ou alteração remota.
  Nos diffs revisados não encontrei mídia, caches, caminhos pessoais
  ou credenciais expostas. A busca por padrões tem cobertura limitada.
- [Primeira CI](https://github.com/viniciusrodriguesai/video-microvibration-analysis/actions/runs/49284223873/job/151634559977)
  em `e9f6c74` com 250 aprovações e 3 falhas. O runner usou duas unidades.
  O código supôs que havia um caminho relativo entre elas ao criar o manifesto.
  [Segunda CI](https://github.com/viniciusrodriguesai/video-microvibration-analysis/actions/runs/49285246205/job/151638092235)
  em `63a3894` com **255 aprovações em 12,77 s**, incluindo os dois testes
  adicionais. Ambiente, instalação e pip check passaram nas duas execuções.
- CP08C segue o [protocolo congelado](docs/cp08c-proposal.md) de CP08B,
  blob `03e90135883da4f773b11b8692a753b39a8fc42c`. Sem busca de janelas.
  Primeiro conferir as nove configurações sintéticas A/B/C e auxiliares
  com textura nominal de CP04 (20 Hz, 0,2 px de pico, λ 32 px), controle
  imóvel, tons periódicos 20/40 Hz e DC, projeção direta e erros G4/T08.
  Usar o caminho por subtração, direto e de referência. Depois verificar
  o par selado. A falta de piso aplicável, referência, controle de confundidores
  ou linearidade no suporte inteiro interrompe o ramo antes da EVM real,
  inclusive os diagnósticos de fronteira. A autorização de publicação termina
  em CP08B.

## 2026-12-14 · CP08B · Approved within the reported scope

- [Results, rubric and gates](docs/cp08b.md) · [Protocol](docs/cp08b-protocol.md)
  · [Public reproduction](docs/cp08b-reproduction.md) · [Future design only](docs/cp08c-proposal.md).
- [253 tests passed](docs/evidencias/fortaleza_08b/regression.txt) on the clean
  tracked tree at `fa6c3e9`. Approved score 79.75/100. Verified the public
  fast-forward from `2d04a82` through `409f48b`, `057775a`, `6f174a8`, `fa6c3e9`
  and `e9f6c749c59be67207bb2444ab95f1220b37daca` after reviewing 27 paths.
- Spatial and precision checks passed in scope. Local illumination can mimic
  motion. Ten edge challenges failed. No field promotion. G0 and file G1 retain
  reservations, physical G1 and G6 remain blocked, G3 is inconclusive, G2/G4/G5
  hold within their validated domains and G7/G8 remain pending.
- The [first Windows CI run](https://github.com/viniciusrodriguesai/video-microvibration-analysis/actions/runs/49284223873)
  installed the lock and passed pip check. At `e9f6c74` 250 tests passed and
  three failed in test_video.py. The checkout and temporary videos were on
  different drives. Both inspect cases and synthetic validation failed during
  manifest generation. The CP08B reports describe the earlier pre-push state.
- Follow-up fix preserves relative paths on the same drive and uses the file
  name across drives. Explicit inspection origins still take precedence.
  The two new cases reproduced the failure before the fix. All 11 tests in
  test_video.py passed locally after the fix. A new CI run is needed to verify
  the fix on the runner. No CP08C trial was started.

## 2026-12-13 · CP08A · Approved within the reported scope

- [Audit reconciliation, scores and gate map](docs/cp08a.md) · [Evidence index](docs/evidencias/README.md).
  The student approved 78.25/100. Public GitHub main advanced by fast-forward from
  `74d8964` through `f9c5af2`, `f45e00e`, `12ce877` and `2d04a82`. Verified remote
  `2d04a825200c47263a92d0c36f1119df0a0d7903` and zero divergence.
  Review found no new private media, local paths or credentials. Author metadata was already public.
- [227 tests passed](docs/evidencias/fortaleza_08a/regression.txt) at `12ce877`.
  Up 0.50 for test coverage. No new field claim.
- G0 and file G1 retain reservations. Physical G1 and G6 remain blocked.
  G2, G4 and expanded G5 hold within the tested domain. G3 remains exploratory
  and quantitatively inconclusive. G7 and G8 are pending.

## 2026-12-13 · CP08 · Approved within its scientific and technical scope

- The student approved CP08 at 77.75/100. GitHub main advanced from `c0562f6`
  to `74d8964` by fast-forward, including only `add1b3e`, `4ea6499` and `74d8964`.
  The remote SHA matched the approved local tip. No original media or private cache was added.

- [Parecer científico e técnico](docs/cp08.md) e [pacote para relatório e apresentação](docs/evidencias/fortaleza_08/README.md).
  Diagnóstico interno de 77,75/100. Revisões simuladas com IA.
- Base anterior à publicação do CP08 em `c0562f6`. CP06 e CP07 aprovados nos respectivos escopos.
  O protocolo 07A permanece como trabalho futuro. Sem novas gravações.
- Correções de clipping e linearidade em `add1b3e`, conferência de evidências
  em `4ea6499`. [191 testes aprovados](docs/evidencias/fortaleza_08/regression.txt),
  incluindo os 186 anteriores. CP03 sintético e 70 combinações do CP04 reproduzidos.
  Pixels do benchmark preservados. Redução histórica de 53,9% no tempo mediano.
- G0 e G1 de arquivo com ressalvas. G1 físico bloqueado. G2, G4 e G5 ampliado
  aprovados no domínio ensaiado. G3 exploratório, quantitativamente inconclusivo.
  G6 bloqueado nos dois experimentos. G7 e G8 pendentes.
- Relatório, slides, vídeo individual e entregas pendentes. Prompt 09 não iniciado.

## 2026-12-13 · CP07 · Otimização computacional aprovada no domínio ensaiado

- O aluno aprovou o CP07 (`78d5ea8`) como otimização computacional validada
  no domínio ensaiado. [Comparação e rubrica](docs/cp06_07.md) com diagnóstico de 77,50/100.
  G4 e G5 ampliado aprovados no domínio ensaiado. G6 bloqueado na régua e
  no ventilador. Nenhum vídeo real amplificado foi publicado.
- Desempenho aprovado no recorte sintético, 2,17× com memória equivalente.
  Reprodutibilidade numérica aprovada na venv local. A reprodução experimental
  depende do cache privado. [Regressão](docs/evidencias/fortaleza_06_07/regression.txt)
  com 186 testes aprovados, 174 anteriores e 12 novos.
- Registro histórico atualizado no CP08. CP06 e CP07 publicados até `c0562f6`.
  Fechamento acadêmico pendente.

## 2026-12-13 · CP06 · Investigação experimental concluída e aprovada

- O aluno aprovou o CP06 (`7e02710`) como investigação experimental concluída.
  [Resultados](docs/cp06_07.md) com 16 testes específicos aprovados. G6 bloqueado
  para a régua (cauda de 1,19% no melhor contraste novo) e para o ventilador
  (suporte rastreável, coincidência com as pás e controle da carcaça inválido).

## 2026-12-13 · CP04 aprovado e CP05 aceito como diagnóstico

- [G5 ampliado](docs/cp04_05.md) aprovado no domínio ensaiado. Foram 58 resultados
  de movimento dentro da tolerância, dez controles e dois limites de linearidade.
- G6 bloqueado. As guardas de 120 e 240 quadros atenderam a 1% no controle.
  A aproximação da mão comprometeu o contexto do alvo antes da convergência.
  Permanecem os vetos físicos e de compensação do CP02.
- Regressão completa com 174 testes aprovados. Comparação sintética lado a lado
  e registros locais em `outputs/fortaleza_04_05/`.
  Diagnóstico de prontidão de 74,50/100. Publicados em `d9bf17e` sob as tags
  `v0.5-g5-expanded` e `v0.5-ruler-diagnostic`, mantendo G6 bloqueado.

## 2026-12-13 · CP03 · Aprovado no domínio sintético inicial

O aluno aprovou o CP03. A tag `v0.4-evm` aponta para `f23f96a` no GitHub.

- G4 e G5 aprovados no escopo sintético inicial. A implementação usa pirâmide Laplaciana,
  FFT temporal em faixas espaciais e exportação FFV1 de luminância com releitura.
- A régua passou na verificação de cadência de arquivo e rastreio das janelas planejadas.
  As quatro comparações de guardas ultrapassaram 1% de diferença RMS. A demonstração
  amplificada real e G6 seguem bloqueados. Permanecem as ressalvas de G1 físico e G3.
- [CP03](docs/cp03.md) registra tolerâncias, ganhos, regressão, rubrica e pré-requisitos
  do Prompt 04. A regressão passou com 166 testes. Evidências locais em
  `outputs/fortaleza_03/final/`. Diagnóstico de prontidão de 67,25/100.

## 2026-12-13 · CP02 · Núcleo matemático aprovado com ressalvas

**O aluno aprovou o Prompt 02 em 13/12/2026**, referente ao checkpoint `3a63549`. Permanecem as ressalvas experimentais e o bloqueio da escala física.

- O [parecer e a rastreabilidade](docs/cp02.md) complementam o CP01 e os 15 documentos preservados. A publicação anterior em `d481693` já continha o planejamento. A cópia local anterior à publicação coincide com os 15 hashes do CP01.
- G1 com ressalvas para o arquivo. G2 ampliado aprovado no domínio ensaiado. G3 exploratório com pico candidato em 20 Hz de arquivo na régua. G3 quantitativo inconclusivo e G1 físico bloqueado. Sem compensação real, EVM, RPM ou amplitudes calibradas.
- 123 testes aprovados. O sintético legado foi reproduzido. Dez condições positivas e seis desafios negativos passaram na bateria ampliada. [Critérios e adendo de revisão](docs/contratos_cp02.md).
- Evidências privadas em `outputs/fortaleza_02/`. Usar `final/` para os resultados corrigidos. A execução anterior à revisão foi preservada. Diagnóstico de prontidão de 57,75/100. Prompt 03 pendente de autorização.

## 2026-12-13 · CP01 · Ingestão e qualificação

**O aluno aprovou o Prompt 01 em 13/12/2026.** O parecer técnico de G1 permanece **APROVADO COM RESSALVAS** para ingestão e triagem. A disponibilidade das gravações supera o bloqueio de aquisição descrito no histórico abaixo. A validação física permanece aberta.

- Base local `814576a`. Quinze documentos anteriores mantidos fora do índice. [Adendo de rastreabilidade e portões](docs/cp01.md) e [protocolo executável](docs/ingestao.md).
- T00 e T01 com Python 3.11.0, OpenCV 4.14.0, NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.11.2 e pytest 9.2.0. Todos os 65 testes passaram, incluindo os nove originais. A réplica sintética recuperou 5 Hz e RMS de 0,496762 e 0,051144 px.
- Dez originais locais com SHA-256 conferido. 32.533 quadros alinhados aos PTS de apresentação. Trinta amostras relidas em separado coincidiram pixel a pixel. Um par da régua qualificado para triagem exploratória. Relógio de aquisição, imobilidade do controle e detecção física não demonstrados.
- Execução privada `outputs/fortaleza_01/`. Ver `qualificacao.md`, `triagem_final/manifesto.csv`, `auditoria/`, `recursos.csv` e `logs/`. Cinco lotes interrompidos pelo piso de RAM. A sexta tentativa recompôs o conjunto com seis leituras previamente concluídas e conferidas.
- Sem estimador definitivo, espectro real, EVM ou entrega acadêmica nesta fase. A próxima etapa requer autorização.

## 2026-12-04 · Inspeção e validação sintética inicial

Etapa aprovada com vídeos sintéticos. A aquisição e a validação experimental estão bloqueadas até a disponibilização das gravações reais. No início, `main` estava limpa e alinhada à referência local `origin/main`, no commit `565b0bd`. `README.md`, `LICENSE` e `.gitignore` foram revisados. Este é o primeiro `STATUS.md`.

### Comandos e resultados

| Comando | Resultado |
| --- | --- |
| `git status --short --branch`, `git remote -v`, `git branch --show-current`, `python --version` | Repositório existente, remoto `origin` conferido e Python 3.11.0 identificado. |
| `python -m venv .venv` e `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` | Ambiente isolado criado e dependências instaladas. |
| `.\.venv\Scripts\python.exe -c "import sys, cv2, numpy, scipy, matplotlib, pytest; print(sys.version); print([(m.__name__, m.__version__) for m in (cv2, numpy, scipy, matplotlib, pytest)])"` | Imports aprovados. Versões verificadas no ambiente: OpenCV 4.14.0, NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.11.2 e pytest 9.2.0. |
| `.\.venv\Scripts\python.exe -m pip check` | Sem dependências incompatíveis. |
| `.\.venv\Scripts\python.exe -m pytest --basetemp=outputs/pytest-etapa-1` | 9 testes aprovados em 38,16 s, zero falhas. Inclui vídeo ausente, inválido e sintético curto, FPS de captura independente, preservação do original, recuperação da frequência, controle estático e parâmetros inválidos. |
| `.\.venv\Scripts\python.exe -m src generate outputs/synthetic --frequency-hz 5 --amplitude-px 0.7 --fps 120 --duration-s 4 --noise-std 2 --seed 0` | Par gerado em AVI/FFV1 com 480 frames por vídeo e resolução de 192×128. |
| `.\.venv\Scripts\python.exe -m src validate outputs/synthetic outputs/validation` | Frequência configurada e recuperada de 5,00 Hz, passo espectral de 0,25 Hz e controle aprovado. |

### Evidências e arquivos

- `src/video.py`, `src/synthetic.py`, `src/validation.py` e `src/__main__.py` implementam inspeção, geração, validação e comandos. `tests/test_video.py` cobre os fluxos desta etapa.
- `data/raw/manifest.csv` registra as duas amostras geradas. Cada arquivo reportou 120 FPS, 480 frames e duração nominal de 4,0 s. O FPS de captura ficou vazio nos dois registros.
- `outputs/synthetic/` contém os dois vídeos e `config.json`. `outputs/validation/` contém o manifesto gerado, `validacao.json`, a inspeção e os PNGs dos frames 0, 240 e 479 de cada vídeo.
- As sobreposições `rois.png` foram revisadas para os dois vídeos. A ROI de borda ficou em `(72, 32, 48, 64)` e a de fundo em `(24, 80, 24, 32)`, na ordem `x, y, largura, altura`.
- O desvio RMS do deslocamento estimado foi de 0,4968 px na vibração e de 0,0511 px no controle. O controle foi gerado com movimento zero. O valor medido reflete a resposta do estimador sob o ruído configurado.
- `README.md` e `docs/inspecao.md` descrevem a execução e o protocolo. `.gitignore` exclui o ambiente, os vídeos brutos e os produtos em `outputs/`. O diretório de saída tem um marcador versionado.

### Limitações e próximo passo

A duração nominal usa a contagem efetivamente decodificada e o FPS reportado, com precisão limitada em gravações de cadência variável. As ROIs são sugestões automáticas e precisam de revisão em imagens reais. A medição desta etapa usa a cadência conhecida do gerador e uma borda vertical simulada.

Quando houver gravações, registrar origem, condição e evidência da taxa de captura, preservar os originais e repetir a inspeção das tomadas de vibração e de controle. Confirmar a relação entre a taxa física e a sequência de frames do arquivo antes de estimar frequência física.
