# 14 · Orçamento de memória e tempo

**Estratégia proposta.** Não há benchmark de EVM. O [risco K16](04_MATRIZ_DE_RISCOS.md) impede planejar o processamento simultâneo dos dez vídeos. Na consulta de 00A havia 1.483.456 KiB livres, aproximadamente 1,41 GiB, em um sistema com 15,7 GiB utilizáveis. Refazer a consulta antes de cada execução. Memória disponível varia.

## Dimensionamento antes de alocar

Usar MiB = 2²⁰ bytes e GiB = 2³⁰ bytes. Para M quadros e H×W pixels, float32 custa 4MHW bytes por canal. Uma rFFT complex64 exige 8(⌊M/2⌋+1)HW bytes. Confirmar o tipo retornado. Uma promoção para complex128 dobra o custo desse vetor.

| Caso | Conta | Custo aproximado |
|---|---|---:|
| V7282 integral RGB float32 | 4158 × 1080 × 1920 × 3 × 4 | 96,36 GiB |
| Uma imagem BGR uint8 decodificada | 1920 × 1080 × 3 | 5,93 MiB |
| ROI com contexto espacial de 192×128, 480 quadros úteis | 480 × 128 × 192 × 4 | 45 MiB |
| Exemplo com 120 quadros adicionais de cada lado, 720 no total | 720 × 128 × 192 × 4 | 67,5 MiB |
| Uma pirâmide com três reduções mais residual nessa pilha | 67,5 × (1+¼+1/16+1/64) | 89,65 MiB |
| Uma faixa de 1024 coeficientes espaciais, M=720 | 720 × 1024 × 4 mais 361 × 1024 × 8 | 5,63 MiB |

Os 120 quadros de cada lado servem ao cálculo de memória. A suficiência das margens depende do filtro. Um exemplo conservador de trabalho numérico com **uma** pirâmide, três buffers do tamanho estendido e duas duplas de faixas é 89,65 + 202,5 + 11,26 ≈ **303,4 MiB**. Acrescentar provisoriamente 256 MiB para Python, backend, conversão, cópias e bibliotecas. A estimativa de 559,4 MiB ainda exige piloto. Evitar armazenar uma segunda pirâmide gaussiana completa.

## Estratégia de execução futura

1. Decodificar sequencialmente, manter apenas o quadro corrente, recortes e indicadores de qualidade. Para medição, reter séries escalares e PTS de todos os quadros, inclusive falhas. Sem descarte periódico ou conversão para 30 FPS.
2. Para EVM, fixar trecho por evidência no original e escolher recorte com margem. Começar com o menor recorte que conserve a borda e o contexto. Se o movimento sair da ROI, revisar o intervalo ou ampliar espacialmente dentro do orçamento. Medir a referência separadamente.
3. Usar luminância normalizada float32, bandas assinadas e espectro complex64 se confirmado. Tempos, somas de energia e referência analítica em float64. Reutilizar buffers por nível, manter apenas a saída de um ganho e gravar em fluxo. Não reduzir resolução sem declarar transformação e rever a escala em px.
4. **Para reduzir memória**, dividir o conjunto de pixels em faixas mantendo a dimensão temporal integral em cada FFT. Construir as pirâmides sobre o recorte inteiro. Se for preciso dividir também a convolução espacial, incluir halos, alinhar a grade das reduções e comparar o interior com o cálculo integral. Não usar a borda do bloco como borda da cena.
5. **Blocos no tempo só se necessários.** O filtro por máscara na DFT global tem resposta periódica extensa. Aplicar FFT independente em blocos e colar cria descontinuidades e muda H. Preferir a sequência curta integral. Se indispensável, definir uma resposta FIR finita de suporte 2r+1, validar a aproximação a H e a fase, usar convolução por FFT com sobreposição de pelo menos r amostras reais de cada lado e descartar as margens. Para B saídas úteis, usar B+2r entradas, FFT suficientemente longa para convolução linear e compensar o atraso r. Refletir apenas nos extremos globais permitidos. Registrar a mudança de filtro.
6. Reservar contexto temporal verdadeiro e testar r e 2r no mesmo centro. Não atravessar soltura, outra intervenção ou mudança de velocidade. Se o trecho não comportar margens e ciclos, rejeitar a configuração. O espectro de medição usa o N útil inteiro.

## Controle operacional e ensaios

- **Antes.** Orçamento de processo proposto = menor entre 768 MiB e 45% da RAM livre imediatamente antes de iniciar. Na leitura acima, cerca de 652 MiB. O limite reserva mais da metade da memória livre para o Windows e outros programas. Se a previsão ultrapassar o teto, reduzir primeiro largura do lote espacial, concorrência e cópias. Não alocar a pilha integral para testar a proteção.
- **Durante.** Lançar pelo executável da `.venv`. Usar `Get-CimInstance Win32_OperatingSystem` para disponibilidade e `Get-Process -Id` para `WorkingSet64`, `PeakWorkingSet64` e `PrivateMemorySize64`, incluindo filhos, em intervalos de 250 ms e no fim de cada etapa. Cronometrar com `time.perf_counter`. Registrar processos breves e limitações da amostragem. Usar máximo da soma residente observada e picos individuais. Interromper com saída incompleta se ultrapassar o orçamento ou se a memória livre cair abaixo de 512 MiB.
- **Aceitação.** T08 de [10](10_PROTOCOLO_DE_REGRESSAO.md) exige equivalência na região útil, pico dentro do orçamento e reexecução sem crescimento persistente. Medir leitura, pirâmide, FFT, reconstrução e escrita em separado. Pilotar um caso completo antes do lote. Projetar o tempo das seis condições com 30% de reserva. Acima dos 120 minutos previstos para F5, retirar extensões e otimizar reutilização antes de iniciar o lote.
- **Evidência atual limitada.** Na inspeção com FFmpeg, cinco threads de decodificação e saída apenas de seções verticais, os seis arquivos da régua custaram aproximadamente 18,8–48,4 s cada. Essa operação não executou a cadeia EVM nem mediu seu pico de memória.
