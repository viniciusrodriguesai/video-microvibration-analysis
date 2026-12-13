# Ingestão e qualificação experimental · CP01

Use a partir da raiz no Windows x64, com o ambiente do projeto e a pasta privada das evidências. Nada desta etapa envia dados. Somente os testes pequenos e o sintético são reproduzíveis sem a coleção local. Para a coleção real, o contrato de referência é específico dos MOV HEVC de 1920×1080, sem rotação, escala de 1/2400 s e PTS iniciando em zero.

## Reprodução

Defina `PDI_ORIGINAIS` na sessão com o diretório pai das três subpastas locais. Preserve a estrutura original. Os nomes de parâmetros abaixo são relativos ao projeto. Não reutilize um destino.

```powershell
$py = "./.venv/Scripts/python.exe"
$env:PYTHONUTF8 = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
$ref = "outputs/fortaleza_00a"
$cfg = "outputs/fortaleza_01"
$run = "outputs/" + [guid]::NewGuid().ToString("N")
& $py -B -m pytest -o addopts= --rootdir=. -p no:cacheprovider -v tests
if ($LASTEXITCODE) { throw "Regressão" }
& $py -B -m src ingest "$env:PDI_ORIGINAIS" "$ref" "$cfg/parametros_ventilador.json" "$run/leitura"
if ($LASTEXITCODE) { throw "Ingestão incompleta" }
& $py -B -m src survey "$env:PDI_ORIGINAIS" "$ref" "$cfg/parametros_ventilador.json" "$run/leitura" "$cfg/selecao3.json" "$run/triagem"
if ($LASTEXITCODE) { throw "Triagem incompleta" }
```

- `ingest` estende a leitura de `video.py` com uma via sequencial estrita. `inspect` continua disponível para inspeção avulsa. O índice da primeira imagem é zero. Para cada quadro, o leitor OpenCV com backend FFmpeg confronta POS_MSEC × 2,4 com o PTS de apresentação de 00A. Não reordena nem interpola. O limite de 10⁻⁶ tick admite arredondamento numérico e detecta um único tick de diferença. Contagens menores ou maiores, falha de leitura e atribuição incerta impedem concluir o lote.
- A referência privada contém manifesto, imagens e sequências de ticks obtidas dos pacotes com FFmpeg em 00A. A configuração fixa SHA-256 do manifesto e caixas de recorte. O plano vincula cada ID a hashes do MOV, da evidência visual e dos PTS, ROIs e janelas. Não substitua o arquivo por um nome parecido. O verificador pressupõe entradas de configuração locais confiáveis. Um hash calculado pelo próprio projeto detecta divergência da referência, sem autenticar a gravação na câmera.
- O cache por tomada contém três PNGs em resolução original, `frames.csv` e recortes `.bin` em cinza de 8 bits (OpenCV BGR2GRAY, ordem C, N × h × w). Não há descarte temporal. A diferença média absoluta BGR entre quadros usa uma amostra espacial a cada 16 px para localizar mudanças. Para igualdade consecutiva, qualquer diferença na grade de 32 px já exclui igualdade exata. Se a grade coincidir, compara-se o quadro inteiro. Interpolação, recompressão e cópias aproximadas continuam possíveis.
- Em falha, conserve a pasta. Em outro destino, `ingest` aceita `--reuse PASTA_DA_LEITURA_ANTERIOR` por tentativa. Só reutiliza tomadas concluídas, verificando hashes, caixas, PTS e contagens. Sem `complete.json` na raiz, o lote não pode alimentar `survey`. Em uma nova revisão de código, reutilize somente quando o contrato da leitura mantiver equivalência demonstrada. Refazer a triagem não exige decodificar tudo.
- O teto de pico residente é o menor entre 768 MiB e 45% da memória física disponível no início. A execução encerra sem aprovação ao detectar menos de 512 MiB disponíveis ou exceder o teto. A telemetria de Windows usa GlobalMemoryStatusEx e GetProcessMemoryInfo. O processo consulta os contadores nos laços, com intervalo mínimo de 250 ms e em limites de tomada. Operações bloqueantes aumentam o intervalo. O pico do processo vem do sistema. Mínimos de RAM livre e máximos privados são amostrais. A rotina não lança processos filhos.

## Decisão temporal

Para N quadros no trecho [a,b), N=b−a, tᵢ=(PTSₐ₊ᵢ−PTSₐ)/2400, h=tₙ₋₁/(N−1), fₛ=1/h. O intervalo observado entre extremos é (N−1)h. Nh representa a duração da malha de N amostras, distinta da estimativa global N/FPS dos metadados e da duração de aquisição desconhecida. A taxa nominal é a configuração relatada. A taxa de exibição de um player permanece desconhecida.

`resumo.json` informa o histograma em ticks, média, desvio padrão populacional, percentis [0,5,50,95,100] em ms, erros RMS e máximo e alertas. Índices de alertas são relativos à janela. PTS repetidos, inversões, passos fora de [0,5, 1,5] × mediana e igualdade consecutiva bloqueiam o trecho. A regra da mediana procura perdas da ordem de um período. Não prova amostragem regular. Não unir ilhas separadas por uma falha.

Pelo C1, a malha uniforme só é candidata quando 2π fₘₐₓ ε ≤ 0,1 rad e fₘₐₓ < fₛ/2. ε é o maior erro absoluto frente a ih. O orçamento de 0,1 rad limita a diferença de fase a cerca de 5,73° para um tom. Como triagem pós-coleta, 30 Hz de arquivo é um quarto da menor taxa nominal, aproximadamente metade do menor Nyquist e pelo menos cerca de quatro amostras por período. A tolerância correspondente é 0,5305 ms. Esse limite comum permite comparar a qualidade temporal sem escolher uma frequência de pico. Para outro limite, recalcule o teste incluindo as transições e todas as margens. `phase_ceiling_hz` trata só da fase. Verifique Nyquist à parte.

Nada comprova o mapeamento do relógio da câmera. Se apenas a ordem for defensável, mantenha ciclos/quadro. Nenhuma conversão para Hz de cena, rotação ou mm foi habilitada.

## Critério espacial

A origem é o canto superior esquerdo, x à direita e y para baixo. Caixa [x,y,w,h] corresponde a [y:y+h,x:x+w] no array original. As caixas da triagem são fixas. A é alvo, A0 a primeira proposta, F a referência geométrica e L a referência de luz. S e P separam suporte e pás. Sinal −1 corresponde a claro para escuro ao longo do eixo crescente. Sinal +1 indica o inverso.

O diagnóstico calcula a média tangencial. Usa os três pixels de cada patamar para contraste, o maior desvio padrão espacial desses lados como indicador conservador de ruído e o primeiro cruzamento inteiro da meia altura para conferir a margem. Exige contraste ≥20 níveis e ≥5 vezes o indicador de ruído. Rejeita reversão no perfil orientado ≥50% do contraste, menos de três pixels de margem ou diferença ≥3 px entre os cruzamentos nos terços extremos da borda. O último critério procura inclinação da ordem da própria margem. A média pode esconder interferências. Esses critérios de triagem não validam um estimador subpixel. Para a seção vertical da régua, a queda máxima em cinco linhas dá apenas um localizador grosseiro das excursões.

Os rótulos são inferências observacionais. `passes_screen` exige C1 e zero falhas nas ROIs exigidas naquele intervalo. Não implica repouso, estabilidade mecânica, detectabilidade espectral ou linearidade. Verifique também as referências, a imagem, o histórico de escolhas e a decisão experimental. A intensidade não é posição. A estabilidade de uma borda desfocada requer validação posterior.
