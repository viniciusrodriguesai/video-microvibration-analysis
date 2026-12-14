# Fortaleza · CP08D · Parecer de recuperação

14/12/2026 · Revisão simulada por IA · Fechamento local, publicação pendente
de aprovação. [Interrupção](CP08D_CONTINUACAO.md) · [Plano congelado](cp08d-protocol.md) ·
[Base CP08C](cp08c.md).

**Decisão.** Há oscilação aparente reprodutível na imagem da régua a
**20 Hz de arquivo**. Nenhum par satisfaz simultaneamente os critérios para
atribuição mecânica e comparação real de α = 0, 5 e 10. O CP08D encerra a
investigação prevista com **80,50/100** na rubrica diagnóstica. A distância
até a meta de 100 é 19,50 pontos.

| Portão | Parecer e consequência |
|---|---|
| G0 e G1 de arquivo | Mantidos com ressalvas. Usar somente intervalos e bandas elegíveis por C1. |
| G1 físico | Bloqueado. Não converter a cadência do arquivo em frequência da cena. |
| G2, G4 e G5 | Mantidos nos domínios anteriores. A configuração prospectiva permanece sintética. |
| G3 | Exploratório, quantitativamente inconclusivo. Movimento aparente, piso sem transferência demonstrada e geometria sem validação independente. |
| G6 | Bloqueado nos dois experimentos. A regra de parada impediu EVM de campo. |
| G7 e G8 | Pendentes. Sem iniciar o Prompt 09 ou modificar o relatório acadêmico. |

## G1 · O que o relógio permite dizer

A [matriz](evidencias/fortaleza_08d/tempo/matrix.csv) mantém a condição inferida de
cada tomada e a confiança original. As [32.533 amostras](evidencias/fortaleza_08d/tempo/video.csv)
dos dez originais coincidem com os PTS de referência na ordem de apresentação.
O [teste C1](evidencias/fortaleza_08d/tempo/timing.csv) a 30 Hz de arquivo passa
nas dez séries inteiras, sem repetição exata consecutiva. A 40 Hz, R7273, R7274 e
R7275 excedem 0,1 rad (0,10260, 0,10071 e 0,10480). A elegibilidade depende da
banda e do trecho. A grade local continua sendo verificada por janela.

As [trilhas](evidencias/fortaleza_08d/tempo/tracks.csv) contêm áudio, vídeo e
um identificador de segmento. A [contagem HEVC](evidencias/fortaleza_08d/tempo/audit.json)
encontrou SEI de tipo 5 em todas as amostras, sem uma relação demonstrada entre
esses dados e o instante de exposição. As [cinco variantes E](evidencias/fortaleza_08d/tempo/variants.csv)
têm outras contagens e durações. Por exemplo, 2.685 amostras em 89,5 s em E7274
contra 3.765 em 15,6883 s em R7274. A preferência de reprodução, a taxa nominal
e a coerência interna do arquivo não calibram o sensor. Nenhum registro auxiliar
da coleta estabeleceu essa correspondência. G1 físico continua bloqueado.

Para um bin fixo, seja F a taxa de arquivo e r a razão local entre intervalos
de cena e de arquivo, se constante. Então f = kF/(Nr). Para uma escala normal
coplanar s e deslocamento d em pixels, D = sd. Na ordem (F, r, s, d), as linhas
do jacobiano são (k/(Nr), −kF/(Nr²), 0, 0) e (0, 0, d, s).
A propagação local é JΣJᵀ, com covariâncias. O [teste de derivadas](../tests/test_cp08d_image.py)
inclui perturbação fracionária comum em F e r. Faltam r, s e suas incertezas.
Se r varia, um fator global sequer descreve a amostragem. Δf mede espaçamento
dos bins. Não há intervalo de confiança físico, RPM nem conversão para mm.
As marcas longitudinais nos seis vídeos da régua não calibram a normal medida.

## G3 · O que persiste nas imagens originais

[Inventário e decisões CP01](evidencias/fortaleza_08d/imagem/inventory.csv) ·
[Releitura](evidencias/fortaleza_08d/imagem/readback.json) ·
[Selos](evidencias/fortaleza_08d/imagem/summary.json) ·
[Triagem espectral](evidencias/fortaleza_08d/sinais/screen.csv).

Sete janelas de 480 quadros em seis originais, com as seis caudas previstas
de 240 extraídas das próprias janelas. Para a régua, C2 coincide quadro a
quadro com CP02. Para o ventilador, perdas, bin dominante, RMS e banda
coincidem com CP06 onde definidos. Mantidas as dez decisões históricas.
Não se preencheu lacuna, subtraiu fundo ou procurou janela substituta.

### Régua

RMS em px na banda de cinco bins centrada em 1/12 ciclo por quadro. C2 mede
a normal de A. A segunda coluna de medidas desloca a ROI em 2 px na tangente.
ZNCC registra perfis e LK segue cantos na região da ponta. F é uma referência
distinta. As colunas compartilham quadros e não são réplicas independentes.

| Tomada e janela | C2 | C2 deslocada | ZNCC | LK ponta | F por C2 |
|---|---:|---:|---:|---:|---:|
| R7274 tardia | 1,39061 | 1,39478 | 1,39264 | 1,44450 | 0,02455 |
| R7274 cauda | 0,67685 | 0,67933 | 0,53883 | 0,69764 | 0,03355 |
| R7273 central | 0,09256 | 0,09313 | 0,08595 | 0,08852 | 0,04303 |
| R7273 tardia | 0,00855 | 0,00871 | 0,00542 | 0,00805 | 0,00858 |
| R7273 cauda | 0,02111 | 0,02047 | 0,01626 | 0,02093 | 0,00957 |

Fontes das medidas de [borda](evidencias/fortaleza_08d/imagem/edges.csv) e
[pontos](evidencias/fortaleza_08d/imagem/points.csv). A fase de LK menos C2
é −0,044 rad na tardia do alvo. As quatro medidas localizam o pico em 20 Hz
de arquivo tanto ali como na cauda. ZNCC difere de C2 em 0,299 px RMS na
trajetória centrada da cauda. O acordo de frequência é mais forte que o de
amplitude. No controle, o valor central na banda excede em mais de dez vezes
o tardio. O centro da banda tardia de R7273 é 19,995826 Hz de arquivo.

Os [quatro blocos](evidencias/fortaleza_08d/sinais/blocks.csv) da tardia do alvo
dão amplitudes de pico de 4,459, 2,385, 1,267 e 0,715 px. O [ajuste com envelope](evidencias/fortaleza_08d/sinais/fit.csv)
reduz o RMS residual de 1,130 para 0,308 px (19,922 Hz de arquivo e β de
1,288 por segundo de arquivo). Quatro ajustes com envelope no controle
atingem limites. Isso não identifica amortecimento mecânico. Prevalece o
[bin C3](evidencias/fortaleza_08d/sinais/metrics.csv) de 20 Hz no alvo nas
quatro janelas, inclusive ao retirar tendência ou reter 90% da duração.
[Espectros e evolução temporal](evidencias/fortaleza_08d/sinais/regua.png).

Na cauda, A/máx(F, controle) = 20,17. As [cinco razões parciais](evidencias/fortaleza_08c/preflight/pairs.csv)
superam três, mas duas comparações exigem ciclos/quadro. A regra é
A > 3 × máx(F, controle, piso). O piso de 0,021827 px de CP02 vale para seus
sintéticos. Para transferi-lo seria necessário demonstrar que a captura,
o desfoque, a compressão e as perturbações em repouso são comparáveis.

### Ventilador

Frequências em Hz de arquivo, centro → cauda. S é o suporte, P a intensidade
na região das pás. A coerência quadrática S–P usa quatro blocos da janela
central na frequência de P da tomada ligada. O intervalo mostra o resultado
ao omitir um bloco por vez.

| Tomada | S | P | Coerência | Sem um bloco | P menos S (rad) |
|---|---|---|---:|---|---:|
| V7280 | 3,5 → 15 | 4 → 6 | — | — | — |
| V7281 | 3 → 16 | 15,5 → 15 | 0,951 | 0,932–0,990 | −0,461 |
| V7282 | 18,5 → 18 | 18,5 → 19 | 0,541 | 0,391–0,690 | 0,180 |
| V7283 | 25,5 → 25 | 25,5 → 25 | 0,894 | 0,875–0,985 | 3,051 |

[Contrastes simultâneos](evidencias/fortaleza_08d/sinais/cross.csv) ·
[Espectros](evidencias/fortaleza_08d/sinais/ventilador.png) ·
[Separação por janela](evidencias/fortaleza_06_07/contrast.csv).
No controle V7280, a coerência nas três frequências das pás é 0,261,
0,352 e 0,287. Em V7281 a coerência alta em 15,5 coexiste com o pico
dominante de S em 3. S é instável. V7282 falha na separação da cauda.
V7283 supera 3× contra fundo e controle nos dois trechos e é estável
pelo maior Δf. Nos dois últimos vídeos, os três métodos de borda preservam
os bins de S. O maior pico central de LK na etiqueta, porém, está em
2,5 e 3 Hz, respectivamente. Sincronia também é compatível com iluminação
periódica. A carcaça de V7280 continua excluída, com 480 perdas C2 e 477
na ROI deslocada. ZNCC não revoga esse veto. Mantidas 73 séries processadas
e duas excluídas de 75. Não se identificou fundamental, eixo ou causa.

### Testes de explicações concorrentes

- **Piso e luz.** As [14 injeções](evidencias/fortaleza_08d/imagem/transfer.csv)
  de 0,2 px em sequências correntes e congeladas recuperaram k=40 sem perdas.
  Os erros máximos ficaram abaixo de 0,02716 px na trajetória centrada, 0,02696 no RMS
  e 0,03662 na amplitude. A injeção após decodificação testa resposta
  incremental. Nos [sintéticos](evidencias/fortaleza_08d/imagem/synthetic.csv),
  28 condições nominais passam, mas as seis sombras móveis geram de 0,467
  a 0,559 px RMS em repouso. Nos [patamares](evidencias/fortaleza_08d/imagem/light.csv)
  de R7274 tardia os desvios espaciais medianos são 2,13 e 7,64 níveis,
  largura mediana 10–90% de 4 px. Em S de V7283 central, a largura é 7 px
  e as bandas de brilho dão 2,795 e 0,276 níveis RMS. A assimetria pode
  incluir a própria borda em movimento. Não separa luz de deslocamento.
- **Geometria.** Nas [quatro referências da régua](evidencias/fortaleza_08d/imagem/common.csv),
  o modelo de semelhança reduz a mediana do maior resíduo de 0,262 para
  0,143 px no alvo tardio. Prevê 0,02359 px RMS na banda em A, com divergência
  instantânea entre referências até 1,402 px. Em R7273 central, a divergência
  chega a 3,622 px. No ventilador existem só duas referências de fundo e
  a madeira direita perde 248 quadros em V7281. O modelo exige três regiões.
  Sem plano comum e estabilidade documentados, perspectiva, paralaxe, leitura
  por linhas, deformação e movimento da câmera permanecem confundidos.
  A medição continua em pixels da imagem, sem compensação.

## G6 · Teste da fronteira e decisão de parada

Nas [21 comparações](evidencias/fortaleza_08d/matematica/fronteiras.csv), o miolo
e o filtro ficam fixos. Com as guardas antigas, a discrepância nominal de
2,7695% cai para 1,7706% com continuação constante. Os seis casos mensuráveis
nessa alternativa excedem 1%. Com contexto observado no próprio sintético,
240 contra 480 quadros por lado e reflexão de 360, os seis passam. O pior
é 0,2083% a 18,25 Hz. No estático limpo o máximo absoluto é zero, sem razão.
Isso sustenta a hipótese de sensibilidade ao contexto no domínio ensaiado.
Mudaram também os períodos da FFT. Não se isolou um efeito causal exclusivo
do comprimento da guarda.

- C4. O [oráculo matricial](evidencias/fortaleza_08d/matematica/espaco.csv)
  difere no máximo 4,70×10⁻⁸ da saída ponderada. Reconstrução até 5,97×10⁻⁸,
  contexto de mesma fase até 5,03×10⁻⁸ e deslocamento de um pixel até 0,01614.
  Preservar a fase da grade decimada importa ao comparar recortes.
- C5. [Impulso periódico](evidencias/fortaleza_08d/matematica/impulso.csv)
  contra série dobrada em quatro períodos, erro máximo 1,10×10⁻¹¹.
  Ao [truncar](evidencias/fortaleza_08d/matematica/caudas.csv) em 48, 96 e
  480 amostras, o maior desvio de H é 0,2243, 0,05475 e 0,00109. Em 48,
  o ganho a 20 chega a 1,121. Mantido o filtro original.
- C6. A [projeção por Bessel](evidencias/fortaleza_08d/matematica/translacao.csv)
  passa a tolerância de 10⁻¹⁰ na componente. A translação ideal da imagem
  inteira ainda difere em 0,2689 RMS de luminância para pico de 1 px e α=10,
  fora da orientação de Taylor. Não se estimou ganho por divisão em repouso.

No campo, os [contrastes anteriores](evidencias/fortaleza_06_07/boundaries.csv)
de 1,1890% e 4,7388% excedem 1% no mesmo miolo do alvo e controle.
Os [suportes](evidencias/fortaleza_08c/preflight/support.csv) curtos e longos
da régua exigiriam λ acima de 301,71 e 560,92 px no alvo para α=10 sob a
hipótese conservadora de CP08C. Nem o regime linear em todas as escalas nem
guardas simétricas livres de intervenções foram demonstrados para o par.
Também faltam os pré-requisitos G3 no ventilador. **F termina antes da EVM
real.** Nenhum novo ganho de campo, exportação FFV1 ou conclusão T09.
Os resultados negativos de CP06 e CP08C continuam válidos.

## Retomada, software e reprodução

A e B de tempo, os sintéticos de imagem, D, E e os ensaios numéricos de G
foram reaproveitados do [checkpoint](CP08D_CONTINUACAO.md) `f5faef4`.
O plano foi congelado em `822f713`. Em H, as oito falhas anteriores e os 87
testes dirigidos após `dfbcdec` documentam a recusa de PTS mascarados,
coordenadas inválidas e energia fora da faixa. Os três testes numéricos já
tinham passado. A retomada acrescentou C em dados reais, as derivadas, F,
o fechamento de H e a revisão I–J. Nenhuma alteração adicional em produção.

**Cadeia da imagem.** [Leitor](evidencias/fortaleza_08d/imagem/readback.py)
e [comparações](evidencias/fortaleza_08d/imagem/compare.py). Os índices e PTS
de R7273 em [1638,2118) e [2640,3120) coincidiram com CP01. Em `6747922`,
os CSVs de 480 linhas e o log de fechamento foram vinculados por SHA-256 na
retomada. A comparação de pixels é atestada pela ordem de gravação do leitor
original, sem nova decodificação. Faltavam os selos globais originais, a
âncora inicial, a contagem inicial de cantos e o erro sub-tick máximo dessas
duas janelas. Os três últimos campos permanecem nulos. Os hashes posteriores
não substituem um selo contemporâneo.

Na tentativa `readback02`, R7274, V7280 e V7281 fecharam com recibos próprios.
Durante V7282, a memória livre caiu a 384,33 MiB, abaixo de 512 MiB. O monitor
interrompeu a tentativa. `readback03` revalidou e copiou as cinco janelas
fechadas, recuperou V7282 incompleta e leu V7283. Pico de 182,12 MiB para
teto de 590,73 MiB e mínimo livre de 1.258,41 MiB. Em `compare01`, pico de
141,13 MiB e mínimo livre de 929,69 MiB. Nas cinco novas janelas, os recortes
C2 coincidiram com CP01 e o erro máximo de PTS ficou abaixo de 4×10⁻¹² tick.
Preservadas todas as tentativas. Originais, registros por quadro e ambientes
permanecem locais.

**Regressão.** [Resultados, hashes e memória](evidencias/fortaleza_08d/regressao.json).
Após a instalação interrompida em `clean`, criou-se `clean02` em Windows x64,
CPython 3.11.0. Conferidas as 18 versões do [lock](../requirements-win311.lock)
e `pip check`. Uma cópia limpa de `78cd0e8` por `git archive` passou em
**274 testes em 27,22 s**, em uma execução completa. A [CI anterior](cp08c.md)
em `63a3894` passou em 255. A comparação é de cobertura funcional, sem
inferência de velocidade ou declaração de CI neste commit. T00 reproduziu
480 quadros por vídeo a 120/s, pico 5 Hz, Δf 0,25 Hz, RMS 0,496762 e
0,051144 px. Diferença zero no JSON e nos hashes dos 14 arquivos comparáveis
contra CP01. O manifesto depende dos caminhos.

Para reproduzir T00 e a suíte, em uma cópia limpa do commit ensaiado e com
destinos inéditos, usar PowerShell a partir da raiz.

```powershell
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
$env:PYTHONUTF8="1"
$env:MPLBACKEND="Agg"
$run = "outputs/" + [guid]::NewGuid().ToString("N")
py -3.11 -m venv "$run/venv"
$py = "$run/venv/Scripts/python.exe"
& $py -m pip install --only-binary=:all: -r requirements-win311.lock
if ($LASTEXITCODE) { throw "Instalação" }
& $py -m pip check
if ($LASTEXITCODE) { throw "Dependências" }
& $py -B -m src generate "$run/synthetic" --frequency-hz 5 --amplitude-px 0.7 --fps 120 --duration-s 4 --noise-std 2 --seed 0
if ($LASTEXITCODE) { throw "Geração" }
& $py -B -m src validate "$run/synthetic" "$run/validation"
if ($LASTEXITCODE) { throw "Validação" }
& $py -B -m pytest -p no:cacheprovider -o addopts= --rootdir=. -q tests
```

Para C, uma reprodução privada integral requer a raiz local dos originais
em `$raw`, manifesto CP00A e caches selados CP01 e CP02 nos caminhos de
projeto. Em uma cópia com os arquivos nos finais de linha de origem, usar
os comandos abaixo para uma nova execução autorizada. O argumento opcional
final do leitor aponta para uma tentativa anterior apenas em caso de retomada.
O [teste dos agregados](../tests/test_cp08d_image.py) reconstitui CRLF nos
CSVs e JSONs para conferir seus hashes originais a partir da cópia LF.

```powershell
$im = "docs/evidencias/fortaleza_08d/imagem"
& $py -B -m docs.evidencias.fortaleza_08d.imagem.readback $raw $im "$run/readback"
if ($LASTEXITCODE) { throw "Releitura" }
& $py -B -m docs.evidencias.fortaleza_08d.imagem.compare "$run/readback" "$run/compare"
```

## Revisão adversarial e rastreabilidade

Revisão simulada por IA, sem parecer humano independente. A leitura de
processamento de sinais favorece uma oscilação persistente na régua. A de
metrologia veta a conversão física. A de imagem aponta que cantos e bordas
compartilham a mesma captura e que sombras passam por movimento. A numérica
aceita o contraste prospectivo no sintético. A experimental exige o critério
nos dois vídeos. A conciliação preserva o bin observado e rejeita a promoção
para medição mecânica ou ganho validado.

[Matriz original](../planejamento_pdi/02_MATRIZ_DE_REQUISITOS.md) ·
[Regressão](../planejamento_pdi/10_PROTOCOLO_DE_REGRESSAO.md) ·
[Critérios](../planejamento_pdi/06_CRITERIOS_DE_APROVACAO.md).

| Requisitos | Testes e evidência | Limite |
|---|---|---|
| R01, R06 | [Tema e contribuição](../planejamento_pdi/02_MATRIZ_DE_REQUISITOS.md), confrontos acima | Autoria, defesa e apreciação docente dependem do aluno e do professor. |
| R02, R11 | T01 [tempo](evidencias/fortaleza_08d/tempo/timing.csv), T02 [bordas](evidencias/fortaleza_08d/imagem/edges.csv), T03 [controles espectrais](evidencias/fortaleza_08d/sinais/synthetic.json), T04 [negativos](evidencias/fortaleza_08d/imagem/synthetic.csv) | Cadência física, sombras, piso e geometria em aberto. |
| R03, R04 | T05 [pirâmide](evidencias/fortaleza_08d/matematica/espaco.csv), T06 [filtro](evidencias/fortaleza_08d/matematica/impulso.csv), T08 [guardas](evidencias/fortaleza_08d/matematica/fronteiras.csv) | Domínio sintético. T08 real continua reprovado no par. |
| R05, R12 | T07 [EVM sintética](cp04_05.md), [limites de campo](cp06_07.md), T09 | Sem seis combinações de campo válidas. |
| R07, R13, R14 | T00 [regressão](evidencias/fortaleza_08d/regressao.json), [protocolos](cp08d-protocol.md) e scripts | Reprodução de campo restrita. Entrega e supervisão pendentes. |
| R08, R09, R10 | Relatório impresso, apresentação e entrega final | Pendentes, sem crédito adicional. |

## Rubrica diagnóstica

[Pesos e âncoras](../planejamento_pdi/01_DIAGNOSTICO_TECNICO.md). Julgamento
de engenharia em passos de cinco. Cada parcela é peso × nota / 100. Não é
nota oficial. A única mudança proposta desde CP08C é de 85 para 90 em
matemática, pela validação independente de C4–C6 e pela delimitação de um
regime sintético que satisfaz T08 inclusive com ruído e decaimento. Aumento
de 0,75 ponto. As verificações anteriores de C2 e C3 não pontuam novamente.

| Dimensão | Peso | CP08C | CP08D | Parcela | Falta | Limite para 100 |
|---|---:|---:|---:|---:|---:|---|
| Atendimento ao professor | 20 | 60 | 60 | 12,00 | 8,00 | Comparação real e produtos acadêmicos |
| Correção matemática | 15 | 85 | 90 | 13,50 | 1,50 | Linearidade e fronteiras nos suportes reais |
| Implementação computacional | 15 | 95 | 95 | 14,25 | 0,75 | Caminho completo de campo e portabilidade |
| Validação experimental | 15 | 55 | 55 | 8,25 | 6,75 | G1 físico, G3, G6 |
| Qualidade e cobertura de testes | 10 | 95 | 95 | 9,50 | 0,50 | T09 real |
| Reprodutibilidade | 10 | 95 | 95 | 9,50 | 0,50 | Reprodução independente do campo |
| Evidências e resultados | 10 | 90 | 90 | 9,00 | 1,00 | Ganhos e controle válidos |
| Documentação | 5 | 90 | 90 | 4,50 | 0,50 | Pacote final revisado |
| **Total** | **100** | **79,75** | **80,50** | **80,50** | **19,50** | |

**Para tentar fechar a lacuna experimental**, priorizar um único par de
régua com repouso documentado, câmera e iluminação estáveis, referências
coplanares, escala na normal e tempo de captura rastreável. Medir o piso
na cadeia real. Para testar a hipótese prospectiva, reservar por tomada
480 quadros observados de cada lado de um miolo de 240 sem intervenção,
com amplitude detectável e regime linear demonstrado. Congelar a configuração
e exigir 1% nos dois suportes antes de T09. Uma nova coleta ainda exigirá
validação própria. Não se propõe repetir as dez tomadas.
