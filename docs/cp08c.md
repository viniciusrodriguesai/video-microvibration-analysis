# Fortaleza · CP08C · Recuperação experimental da régua

14/12/2026 · Parecer local aguardando aprovação · **79,75/100, variação 0,00**.

**Nenhum par elegível.** O alvo R7274 tem um pico estável e separação descritiva
do controle R7273 no relógio do arquivo. Faltam um piso transferível ao vídeo
comprimido, referência fixa com geometria verificada e exclusão de sombras locais
e movimento comum. A excursão do alvo impede sustentar o regime linear nas
escalas ensaiadas. G1 físico bloqueado, G3 exploratório e quantitativamente
inconclusivo, G6 bloqueado. A avaliação termina aqui.

## O que foi executado

O [protocolo](cp08c-proposal.md) é o mesmo de `e9f6c74`, blob Git
`03e90135883da4f773b11b8692a753b39a8fc42c`. Seu primeiro bloco exige equivalência
sintética e manda interromper antes de filtrar imagens reais quando faltarem
pré-requisitos. Executamos toda a matriz sintética e auditamos as entradas
originais. **B/C real, controles de fronteira reais e os seis registros G6
ficaram sem execução.** Nenhum valor ausente equivale a zero. O controle é
obrigatório mesmo que o alvo apresente alto contraste. Bastaria um par.
Preservamos a [triagem das dez tomadas](cp01.md) e as [exclusões do CP06](evidencias/fortaleza_06_07/boundaries.csv).
Nenhuma janela adicional, mudança de banda, nova coleta ou reavaliação do ventilador.

| Configuração | Contexto | Reflexão por lado | FFT | Primeiro índice do miolo na FFT | R7274 e R7273 no CP08C |
|---|---:|---:|---:|---:|---|
| A | S, 408 | 240 | 888 | 360 | Suporte conferido, sem nova EVM |
| B | S, 408 | 324 | 1056 | 444 | Suporte conferido, sem nova EVM |
| C | L, 576 | 240 | 1056 | 480 | Suporte conferido, sem nova EVM |

Em todos os casos, miolo de 240 quadros na coordenada [240,480) de L.
Guardas S de 120/48, L de 240/96. Reflexão sem repetir extremos. Grade de
filtragem de 240 amostras/s de arquivo. Platô 18–22, transições de meio
cosseno de 2 por lado, suporte aberto 16–24 Hz de arquivo. C4–C6 com residual
preservado, pesos 0 e 0,5 para os dois detalhes, correção em α=1 e descarte
de 12 px por borda. A razão primária é ‖B−C‖₂/‖C‖₂, limite **1% em ambos**.
Com RMS da referência ≤10⁻⁵ em luminância normalizada, verificar apenas
máximo absoluto ≤10⁻⁵. Sem duas medidas relativas válidas não há aprovação.

## Evidência real anterior à amplificação

[Suportes e C1–C2](evidencias/fortaleza_08c/preflight/support.csv) ·
[Espectros resumidos](evidencias/fortaleza_08c/preflight/spectra.csv) ·
[Cinco comparações](evidencias/fortaleza_08c/preflight/pairs.csv) ·
[Contratos C1–C3](contratos_cp02.md) · [C4–C6](../planejamento_pdi/12_CONTRATOS_MATEMATICOS.md).

Os hashes dos dois originais conferiram antes e depois. Verificados os selos
CP01 e CP02 contra os registros de aprovação, manifesto, PTS, vínculos por
quadro, recortes e séries. Reaproveitamos 540 das 576 amostras de cada suporte
longo e medimos somente as últimas 36 de cada um nos recortes CP01. Sem
redecodificação. Os resultados de triagem e pico a pico conferem com CP06.
As caixas de medição (x,y,largura,altura) são A (1328,626,64,30),
F (1640,300,38,26) e L (1716,378,16,32). A e F usam a normal vertical positiva
e polaridade −1. A caixa de EVM prevista para a régua era (1328,590,64,96).

| Trecho real | Intervalo | Taxa ajustada de arquivo | Fase máxima a 24 na grade fixa, rad | Perdas A/F | Alertas L | Pico a pico A, px |
|---|---|---:|---:|---:|---:|---:|
| Alvo S | [1080,1488) | 240 | 0 | 0/0 | 0 | 6,2856 |
| Alvo L | [960,1536) | 240 | 0 | 0/0 | 0 | 11,6858 |
| Controle S | [2760,3168) | 240 | 0 | 0/0 | 0 | 0,6536 |
| Controle L | [2640,3216) | 239,9583 | 0,06283 | 0/0 | 0 | 0,6536 |

**C1 e C2.** Sem lacunas ou duplicatas sinalizadas. Nos ajustes por extremos,
os piores erros de fase a 30 e 40 Hz de arquivo foram 0,07485 e 0,09980 rad,
abaixo de 0,1. A checagem a 40 usa a cadência ajustada. Na grade fixa
verificou-se o extremo de 24 do filtro. Em L a distância máxima do brilho à
mediana do miolo foi 2,2764 níveis no alvo e 0,2363 no controle, contra o
alerta acima de 10. A menor margem de rastreio foi 9 px. A triagem não
descarta sombra localizada na borda. O [negativo do CP08B](cp08b.md)
mostrou deslocamento aparente sob sombra local em borda parada.

**C3 e G3.** Séries originais centradas, Hann periódica e PSD unilateral sem
preenchimento. RMS em cinco bins no mesmo k/N. O pico elegível da régua foi
20 Hz de arquivo na janela tardia e na cauda, com Δf de 0,5 e 1,0 respectivamente.
Na cauda k=20, N=240, ou 1/12 ciclo por quadro. O mesmo bin do alvo define
a comparação com o controle. A referência desfocada pode ter paralaxe.
Não subtraímos F. Não há réplicas independentes nem estimativa de incerteza física.

| Miolo | A em banda, px RMS | F em banda, px RMS | L em banda, níveis RMS | Pico próprio A / L em Hz de arquivo |
|---|---:|---:|---:|---:|
| R7274 [1200,1440) | 0,676850 | 0,033551 | 0,016326 | 20 / 11 |
| R7273 [2880,3120) | 0,021106 | 0,009572 | 0,018537 | 6 / 8 |

A razão parcial 0,676850/máx(0,033551 e 0,021106) = **20,17** ultrapassa 3.
O piso de 0,021827 px do CP02 veio de estáticos sintéticos. Sua transferência
para ruído, desfoque e compressão desta cena não foi demonstrada. Sem esse
termo, o teste completo de separação permanece inconclusivo. O controle é
provável, com pequenas perturbações. Seu trecho central tem RMS de banda
de 0,092561 px no confronto com a janela tardia, contra 0,008550 px no
controle tardio. Mantivemos ambos. Das cinco comparações seladas, três têm
grades idênticas. Tardia/tardia e contexto/contexto só são comparáveis em
ciclos/quadro, com centros do controle em 19,995826 e 19,996662 Hz de arquivo.

**Linearidade.** Para uma componente senoidal no detalhe ativo, usando o pico
a pico como limite conservador do deslocamento, exige-se
λ > 8(1+0,5α)·excursão em px. Não atribuímos um λ único à borda.
A [resposta espacial medida](evidencias/fortaleza_04_05/ruler.json) é não
nula entre as escalas ensaiadas de 4 a 64 px. Os limiares do alvo excedem
até 64 px desde α=1. O controle também carece de certificação das escalas finas.

| λ deve exceder, em px | α=1 | α=5 | α=10 |
|---|---:|---:|---:|
| Alvo S | 75,43 | 176,00 | 301,71 |
| Alvo L | 140,23 | 327,20 | 560,92 |
| Controle S e L | 7,84 | 18,30 | 31,37 |

### Histórico preservado

No CP06, **A888/C1056 reprovou com 1,1890% no alvo e 4,7388% no controle**.
O resultado de B1056/C1056 nas gravações continua desconhecido.
No [estresse do CP05](evidencias/fortaleza_04_05/stress.csv), as mesmas
caudas tinham guardas 60/60 e continuação periódica. Os RMS aparentes abaixo
são daquele ensaio rejeitado. A ROI de rastreio após síntese difere da medição
original. Nenhuma razão de ganho real foi validada.

| Caudas CP05 | α=0 | α=5 | α=10 |
|---|---:|---:|---:|
| Alvo, px RMS | 0,67379 | 0,85779 | 1,00619 |
| Controle, px RMS | 0,02038 | 0,02924 | 0,03829 |
| Clipping total / na borda do alvo | 0 / 0% | 0 / 0% | 0,0525 / 0,1260% |
| Perdas alvo / controle | 0 / 0 | 0 / 0 | 0 / 0 |

O controle da cauda teve clipping zero. Na **janela tardia de 480 quadros**
do alvo, α=10 produziu 58 perdas e 2,14% de clipping na borda. T09 ainda
exige seis combinações válidas, comparação visual, ruído, halo, clipping,
continuidade e releitura. O registro histórico não preenche essa lacuna.

## Resultado sintético do protocolo

[Identidade](evidencias/fortaleza_08c/synthetic/identity.csv) ·
[Tons](evidencias/fortaleza_08c/synthetic/tones.csv) ·
[Precisão por grade](evidencias/fortaleza_08c/synthetic/grids.csv) ·
[72 contrastes](evidencias/fortaleza_08c/synthetic/contrasts.csv).

Escolha registrada antes do ensaio em `788308e`. Textura nominal de CP04
com seno temporal de 20 Hz, 0,2 px de pico e λ=32 px, e a mesma textura
imóvel. Entrada 576×29×41, núcleo 240×5×17. Mesmos coeficientes espaciais por
condição. As diferenças assinadas usam a primeira correção menos a segunda.
O caminho principal subtrai a entrada da síntese em float32. O direto soma
a correção a uma base zero. A projeção em float64 sintetiza antes de projetar
em senos e cossenos, com máscara independente e operadores espaciais OpenCV
compartilhados. Os resultados são sensibilidades na mesma realização.

A identidade e a reconstrução tiveram erro zero. A/B/C sem zeros coincidiram
com a produção. Os lotes de 17 e 512 coeficientes coincidiram nas 18 verificações.
Nas três grades, ganho em 20 Hz entre 0,99999988 e 1,00000003, erro de fase
≤5,49×10⁻⁹ rad, ganho em 40 Hz ≤2,26×10⁻¹⁷ e resíduo DC ≤2,06×10⁻⁸.
Erros absolutos máximos contra projeção de 3,45×10⁻⁸ por subtração e
6,33×10⁻⁹ no direto. A precisão passou. **A estabilidade temporal falhou.**

| Contraste sintético em movimento | FFT 1056 | FFT 1224 |
|---|---:|---:|
| B/C, primário | **2,7695%** | Não previsto |
| B/A, extensão refletida em vez dos zeros externos | 0,1424% | 0,1892% |
| A/C, contexto e âncoras | 2,7616% | 2,7564% |
| D/C, substituição dos 120+48 pontos | 2,7687% | 2,7667% |

Na base sintética A888/C1056 o erro foi 2,7622%. A1056 acrescenta 84 zeros
por lado a A888, com diferença de 0,1402% de A888. De 1056 para 1224,
acrescentar 84 zeros por lado a cada sinal deu 0,0615% para A, 0,0890% para
B e 0,1093% para C, relativos às versões de 1056. A troca de período desloca
as cópias circulares. B/C também troca extensão refletida e contexto. D mantém
o exterior de C e substitui somente as guardas extras por reflexão de S,
podendo introduzir emendas. Não é candidato a aprovação. Neste seno, mudar
apenas o período teve efeito pequeno e D/C reteve quase toda a discrepância.
Não há explicação causal compartilhada demonstrada para os vídeos.

Na comparação primária sintética, RMS de C de 4,07631×10⁻⁴ e máximo absoluto
da diferença de 8,58903×10⁻⁵. RMS dos primeiros 30, meio 180 e últimos 30
quadros de 4,51960×10⁻⁶, 7,50477×10⁻⁶ e 2,57149×10⁻⁵, em luminância
normalizada. O fim foi mais sensível. Os erros por subtração, direto e
projeção foram 2,769524%, 2,769545% e 2,769543%, todos acima de 1%.
No controle imóvel o RMS ficou abaixo do piso numérico. Em B/C o erro
máximo por subtração foi zero, sem razão. Com zeros externos, a continuação
do detalhe estático introduziu até 2,67×10⁻⁶ de alteração.
O resíduo máximo da soma vetorial
(B−A1056)+(A1056−A888)+(A888−C)−(B−C) foi 6,78×10⁻²¹.
O verificador confere os vetores antes das normas. Percentuais não são aditivos.

## Proveniência e coleta mínima

[Leitura dos cabeçalhos MOV](evidencias/fortaleza_08c/preflight/headers.csv) ·
[Manifesto](evidencias/fortaleza_00a/manifesto.csv) ·
[Registro de aquisição](../planejamento_pdi/00_AUDITORIA_INICIAL.md).
Os dois originais são HEVC de iPhone 14 Pro, com PTS a 1/2400 s.
Cada trilha de vídeo examinada tem uma entrada de edição, início zero e taxa 1.
Isso descreve a apresentação do material já codificado. O mesmo marcador
`full-frame-rate-playback-intent=0` aparece inclusive nas variantes E.

| Arquivo | Amostras | Duração do contêiner, s | Quadros/s de arquivo pela duração da trilha |
|---|---:|---:|---:|
| R7274 | 3765 | 15,6883 | 239,9745 |
| E7274 | 2685 | 89,5000 | 30 |
| R7273 | 3756 | 15,6500 | 239,9744 |
| E7273 | 2679 | 89,3000 | 30 |

As etiquetas de criação coincidem em cada dupla. As variantes E têm menos
quadros e maior duração, compatíveis com alteração temporal, inclusive câmera
lenta. Só seus metadados entraram na auditoria. Nem as variantes nem os 240 fps
nominais fornecem o mapa de exposição, retenção de quadros e reprodução das
tomadas selecionadas. Captura, reprodução, duração física e edição estão sem
confirmação no CP01. Não há escala calibrada na direção do deslocamento e no
plano da borda. Sem multiplicador temporal, Hz mecânicos, mm ou incerteza
física estimável. G1 de arquivo mantém as ressalvas.

**Coleta complementar necessária para tentar G6.** Um par de régua basta.
Registrar uma tomada com excitação pequena e um controle inequivocamente em
repouso, com câmera, foco, exposição, luz sem sombras móveis e enquadramento
iguais. Usar referência rígida independente, nítida e coplanar, e uma região de
luz próxima. Garantir pelo menos 576 quadros limpos por condição, incluindo
240 antes e 96 depois do miolo de 240, sem mãos ou intervenções. Conservar
o trecho útil maior para conferir estabilidade. Para uma escala justificada
λ, planejar a excursão conservadora abaixo de λ/48 em α=10, ainda detectável
acima do piso. Uma borda requer verificar as escalas ativas.

Documentar um piso sintético comparável à cadeia óptica e à compressão,
conferido contra o repouso na mesma cena. Para grandezas físicas, anexar
registro de cadência, correspondência quadro a quadro com tempo conhecido e
escala coplanar na direção medida, com incerteza. Esses dados podem acompanhar
o próprio par. Antes de repetir a EVM, resolver por protocolo próprio a
instabilidade sintética observada. Uma nova tomada por si só não garante 1%.
Não há necessidade de refazer o ventilador ou as dez gravações.

## Rubrica diagnóstica

[Base aprovada](cp08b.md) · [Critérios](../planejamento_pdi/01_DIAGNOSTICO_TECNICO.md).
Contribuição = peso × nota / 100. Mantidos os passos de cinco pontos.

| Dimensão | Peso | CP08B | Pontos | Perda | CP08C | Pontos | Perda |
|---|---:|---:|---:|---:|---:|---:|---:|
| Atendimento ao professor | 20 | 60 | 12,00 | 8,00 | 60 | 12,00 | 8,00 |
| Correção matemática | 15 | 85 | 12,75 | 2,25 | 85 | 12,75 | 2,25 |
| Implementação computacional | 15 | 95 | 14,25 | 0,75 | 95 | 14,25 | 0,75 |
| Validação experimental | 15 | 55 | 8,25 | 6,75 | 55 | 8,25 | 6,75 |
| Qualidade e cobertura de testes | 10 | 95 | 9,50 | 0,50 | 95 | 9,50 | 0,50 |
| Reprodutibilidade | 10 | 95 | 9,50 | 0,50 | 95 | 9,50 | 0,50 |
| Evidências e resultados | 10 | 90 | 9,00 | 1,00 | 90 | 9,00 | 1,00 |
| Documentação | 5 | 90 | 4,50 | 0,50 | 90 | 4,50 | 0,50 |
| **Total** | **100** | | **79,75** | **20,25** | | **79,75** | **20,25** |

**Recuperação de 0,00 ponto.** A CI confirma a correção anterior. O diagnóstico
de fronteira amplia a evidência negativa, sem nova validação de campo.
G0 e G1 de arquivo mantêm ressalvas. G2, G4 e G5 permanecem no escopo anterior,
sem extensão desta aprovação à nova configuração. G7 e G8 pendentes.

## Publicação anterior, verificação e checkpoint

CP08B aprovado no escopo matemático e computacional, base de 253 testes e SHA
`e9f6c749c59be67207bb2444ab95f1220b37daca`. No início, main local e remoto
público já coincidiam em `63a389402308e1eeebf1d73296c18f8a0732b9ad`.
Conferimos os cinco commits autorizados na ordem e a correção posterior,
sem novo push. [Registro de privacidade e sincronização](../STATUS.md).

- [CI em e9f6c74](https://github.com/viniciusrodriguesai/video-microvibration-analysis/actions/runs/49284223873/job/151634559977).
  250 passaram e três falharam em test_video.py. O runner colocou os temporários
  em C e o checkout em D. A criação de caminhos relativos entre unidades expôs
  uma falha de portabilidade no código de manifesto.
- [CI em 63a3894](https://github.com/viniciusrodriguesai/video-microvibration-analysis/actions/runs/49285246205/job/151638092235).
  255 passaram em 12,77 s. Preparação do ambiente, instalação com versões
  fixadas e pip check passaram nas duas execuções. Sem alteração de produção no
  CP08C. Preservada a regressão anterior. Não houve CI do CP08C local.

### Reprodução das evidências

Windows x64, Python 3.11.0, NumPy 2.4.6, SciPy 1.17.1, OpenCV 4.14.0.
[Ensaio sintético](evidencias/fortaleza_08c/synthetic.py) ·
[Pré-requisitos](evidencias/fortaleza_08c/preflight.py) ·
[Cabeçalhos](evidencias/fortaleza_08c/mov.py) ·
[Verificador](evidencias/fortaleza_08c/verify.py).
Na raiz, o primeiro comando de verificação usa apenas as tabelas versionadas.
A auditoria privada requer PDI_ORIGINAIS apontando para o diretório que
contém videos e videos_novos, além dos arquivos selados de 00A, CP01 e CP02.

```powershell
$py = "./.venv/Scripts/python.exe"
$env:OPENBLAS_NUM_THREADS = "1"
$env:PYTHONUTF8 = "1"
& $py -B -m docs.evidencias.fortaleza_08c.verify
if ($LASTEXITCODE) { throw "Tabelas" }
$r = "outputs/" + [guid]::NewGuid().ToString("N")
& $py -B -m docs.evidencias.fortaleza_08c.synthetic "$r/synthetic"
if ($LASTEXITCODE) { throw "Precisão sintética" }
if ($env:PDI_ORIGINAIS) {
    & $py -B -m docs.evidencias.fortaleza_08c.preflight "$env:PDI_ORIGINAIS" "$r/preflight"
    if ($LASTEXITCODE) { throw "Entradas" }
    & $py -B -m docs.evidencias.fortaleza_08c.verify $r
    if ($LASTEXITCODE) { throw "Verificação" }
}
```

Execução local em `outputs/fortaleza_08c/`. Vetores assinados nos seis NPZ
sintéticos locais. Os dois verificadores retornaram zero, incluindo a
recomposição dos vetores, RMS por região e decisões negativas. Comparação
de CSV normaliza fins de linha e exclui a telemetria variável da igualdade
textual. [Pico sintético](evidencias/fortaleza_08c/synthetic/memory.csv)
145,97 MiB e [pico da auditoria](evidencias/fortaleza_08c/preflight/memory.csv)
101,16 MiB, com mínimos livres de 1319,95 e 1854,73 MiB. Sem novo benchmark.

Para o relatório, usar as tabelas acima com as triagens de
[R7274](evidencias/fortaleza_01/triagem_final/R7274/diagnostico.png) e
[R7273](evidencias/fortaleza_01/triagem_final/R7273/diagnostico.png).
A conclusão sustentada é um pico candidato na posição aparente da régua
em tempo de arquivo. A amplificação quantitativa continua restrita aos
ensaios sintéticos aprovados anteriormente.

Apoio metodológico à avaliação de evidência e unidades, Kassis T, Agarwal V,
He Y, Patel D e Brueckner AM (2026), [Scientific Agent Skills](https://doi.org/10.48550/arXiv.2609.00065).

Commits locais `788308e` (abertura e CI), `07d59ce` (ensaios, auditoria e
verificação) e o fechamento deste documento. Recuperar o SHA de fechamento
com `git log -1 --format=%H --diff-filter=A -- docs/cp08c.md`.
Sem publicação de CP08C. Prompt 09 não iniciado.

PROMPT 08C — RECUPERAÇÃO EXPERIMENTAL — AGUARDANDO APROVAÇÃO.
