# CP02 · Critérios definidos antes das medições

Extensão dos documentos 06, 10 e 12. Escolhas de engenharia após coleta e triagem CP01.
O controle, as caixas e os intervalos estão fixos em selecao3.json. Nenhum ajuste por tomada.

## C1

Usar índices originais, intervalo semiaberto e janela de qualification.window em cada suporte
incluindo guardas. Comparar PTS inteiros a i·h, h = (último − primeiro tick)/(2400·(N−1)).
Exigir integridade, ausência de duplicatas, f < 1/(2h) e 2πf·máx|εt| ≤ 0,1 rad.
Avaliar 30 e 40 Hz de arquivo separadamente. Quantificar até 30 Hz de arquivo, limite comum
do CP01. Registrar também ciclos/quadro. Sem mapeamento do relógio físico.
Comparar por índice de bin com N igual, explicitando diferenças de duração. Falha em C1
ou uma amostra inválida bloqueia a FFT da respectiva série inteira na janela. Sem preenchimento.

## C2

Pixels com centro em índices inteiros, x à direita, y para baixo. Normal unitária declarada
n orientada para x ou y crescentes nos casos axiais. Sinal positivo na direção de n.
A polaridade s do contraste é independente. Média tangencial em cinza 0–255, amostragem
bilinear em grade interna para oblíquas. Somar a projeção da origem do recorte.
Medir só a componente normal, com orientação estável e uma única transição.

Usar centroide das diferenças da média orientada por s, com pesos em j+½.
Para reduzir viés das rampas visíveis nos perfis de CP01, normalizar pelos três pixels
extremos de cada lado, limitar a [0,1] e fixar patamares nos extremos. Não ajustar um
modelo de desfoque. Exigir contraste ≥20 e ≥5 desvios dos patamares, margem de três
amostras pelo cruzamento, inclinação residual <3 px entre terços, sem reversão ≥50%
da subida principal em qualquer sentido e sem patamar intermediário separando dois degraus relevantes
(≥25% em cada lado e variação ≤5% em três passos). Abaixo desses limites, transições
mescladas ainda podem escapar. Guardar motivo, contraste, ruído, margem e largura.
Centrar a posição em cada janela. Corrigir por diferença somente com normais iguais
e translação comum demonstrada. Em vídeos reais reter A, F e intensidade L separadamente.

## C3

Média removida no resultado principal. Remover reta por mínimos quadrados só em análise
de sensibilidade à deriva. RMS temporal centrado e excursão pico a pico independentes.
Hann periódica w, ganho coerente Σw/N. X = rFFT(wd), Δf = fs/N, sem preenchimento.
A = c|X|/Σw em px de pico para tom isolado no bin. P = c|X|²/(fs Σw²) em px²/Hz.
c = 2 exceto DC e Nyquist par com c = 1. L usa níveis de cinza. Testar Parseval ponderado.
O lóbulo principal ocupa cerca de quatro bins entre zeros. Não inferir incerteza por Δf.
Para seno isolado, testar deslocamento do bin por 2(R−L)/(L+2C+R) com magnitudes
adjacentes L,C,R. Limitar uso quantitativo ao sintético validado. Reportar bins na régua.

Buscar máximo local interior com ≥5 ciclos, vizinhança de ±2 bins inteira na faixa,
sem DC. Calcular RMS nessa vizinhança por √(ΣP Δf) e razão em dB frente à potência
residual da faixa (inclui deriva e outros tons, sem divisão por zero). G3 exige ainda
estabilidade entre útil e cauda dentro do maior Δf, RMS de banda >3 vezes o máximo
entre F, controle e piso sintético comparável, referência válida e ausência de confusão
por luz ou movimento comum. Sem piso transferível ou geometria confirmada, manter
exploratório mesmo se a razão passar. Manter controle central e guardas, excluir
tentativa inicial já reprovada no CP01. Nada permite inferir a fundamental.

## G2 e negativos

- S1–S6 e T02–T04 de 06 e 10. Dois segundos, 120/240 amostras/s, sementes 0, 7, 19
nos controles ruidosos. Degrau óptico suave e cobertura de pixel por área, quantização
de 8 bits. Repetir com 0,2 e 0,7 px, 45°, polaridades, contraste reduzido, deriva,
decaimento, movimento comum e independente. Estresse abaixo do contraste mínimo,
saída e competição devem produzir rejeição.
- Trajetória centrada com RMSE ≤0,10 px, erro absoluto de RMS limpo ≤0,05 px,
100% válidos em condições nominais. Erro de frequência ≤½ bin para tom isolado.
Amplitude no bin em imagem estacionária com erro ≤0,05 px, metade do orçamento
de trajetória. Fora do bin relatar perda de amplitude. Interpolação em seno
aritmético isolado com erro ≤0,05 bin, dez vezes menor que a meta discreta.
Aritmética em float64 com erro absoluto de amplitude ≤10⁻⁶ e relativo de potência ≤10⁻⁵.
- Exigir zero detecções relativas nos estáticos, cintilação e translação comum,
resíduo comum ≤0,05 px RMS. Para triagem sintética usar como piso o maior RMS
temporal dos estáticos ruidosos, conservador para a banda estreita. Separar contagem
de realizações e de quadros. Não generalizar o piso para vídeos comprimidos.
- Limite operacional do CP01, menor entre 768 MiB e 45% da RAM livre inicial,
piso livre de 512 MiB. Processar recortes em sequência, sem filhos nem nova decodificação.

### Adendo após revisão, antes da repetição

Manter todos os limites. Reservar 0, 7 e 19 para o piso. Usar controles de comparação
com semente fs+41 e a mesma malha. Contar como desafios o estático limpo, S3, S4
e três novos estáticos com sementes 23, 31 e 47. S3 reutiliza a semente 7 com
cintilação adicional. Comparar o sinal amortecido e a deriva com a amplitude da
verdade submetida à mesma janela. Verificar separadamente alvo bruto e fundo contra
as trajetórias impostas. Medir brilho em patamar fixo da referência.
