# Fase D · Plano congelado antes dos cálculos do CP08D

14/12/2026. Análise exploratória de séries já examinadas. Valem os [contratos
C1–C3](../../../contratos_cp02.md), os [limites originais](../../../../planejamento_pdi/06_CRITERIOS_DE_APROVACAO.md)
e as exclusões anteriores. As frequências são de arquivo. Sem ajuste de bandas,
busca de janelas melhores, estimativa quantitativa interpolada no real,
subtração de fundo, EVM, ganho de campo, detecção, fundamental ou RPM.

## D1 · Controles numéricos

Hipótese operacional. FFT, Welch, fase e ajuste recuperam sinais conhecidos
sem converter semelhança espectral em evidência mecânica. Em 480 pontos a 240
amostras/s, verificar Hann periódica e PSD contra periodograma SciPy e Parseval,
Welch contra média de quatro PSD de 120 pontos sem sobreposição, fase de Y
menos X e coerência quadrática por projeção no tom de 20, defasagem de +π/3,
autocorrelação com atraso 12 e máximo local. Tolerâncias de 10⁻¹⁰ em escala
unitária para identidades aritméticas, 0,05 bin para a interpolação de tom puro
a 20,2 e 10⁻⁵ em frequência, decaimento e resíduos do cosseno puro a 20,2 com
taxa de decaimento 1,2 por segundo de arquivo. Controlar ausência de pico
no sinal constante, coincidência de amostras de cossenos a 20 e 220 e máximo em
20 na mistura de 10 com segundo harmônico cinco vezes maior. Exemplificar
sincronia sem causalidade e fase alternada entre blocos. Parar antes de D2
se falhar. Preservar divergências e correções.

## D2 · Permanência e confusão

Hipóteses. O bin de 20 da régua persiste, apesar da queda de amplitude.
Em V7282 e V7283 a coincidência de bins S e P pode vir acompanhada de fase
relativa persistente. Não há teste causal. Controles obrigatórios R7273
(inclusive central), V7280, V7281 e referências F, L e, no ventilador, W.
Usar todas as janelas aceitas pelo CP02 em R7274/R7273, posições A/F e luz L.
No ventilador reproduzir as 48 linhas CP06 nos mesmos recortes CP01, carcaça
A, suporte S, fundo F, luz L, modulação P e parede W. Conferir selos, PTS,
índices, perdas e picos históricos. Parar por divergência de integridade,
memória ou reprodução. Bloquear cada série com C1 inválido ou perda. Não
recuperar trechos de séries bloqueadas.

- FFT de N pontos e PSD unilaterais até 30 Hz de arquivo. Guardar três maiores
  picos locais C3 quando disponíveis, RMS em cinco bins, potência residual,
  tendência linear como sensibilidade e passo espectral. Comparar periodograma
  e Parseval. Medir a mudança de bin e de RMS com os primeiros 90% (novo C1),
  exclusivamente como sensibilidade. Usar os PTS também numa projeção direta
  no pico original, contrastada com a grade uniforme. Sem probabilidade de
  cobertura. Autocorrelação centrada normalizada pelo valor em zero, no atraso
  inteiro mais próximo do período. Procurar máximos perto de metade, um terço,
  dobro e triplo do pico (±1 bin) apenas dentro da faixa elegível.
- Em cada janela completa, Welch e STFT por blocos contíguos de 120 pontos,
  média removida por bloco, Hann periódica e sem extensão. Verificar a grade
  da janela completa e C1 de cada bloco. Para comparar fase, projetar cada
  bloco no mesmo k/N da janela inteira. Na régua usar 1/12. No ventilador
  usar os bins de P de 480 pontos de V7281, V7282 e V7283 em todas as tomadas,
  inclusive controle, mantendo a mesma frequência em ciclos/quadro também
  nas caudas. Comparar a posição de A da régua ou S do ventilador com os
  demais canais simultâneos por correlação temporal sem atraso, fase e
  coerência quadrática. Guardar cada bloco, sem escolher o melhor. Relatar
  sensibilidade da coerência ao remover um bloco quando restarem ao menos
  dois. Esses segmentos não são réplicas experimentais.
- Ajustar por mínimos quadrados, em A de R7274 **e** R7273, reta mais seno
  e cosseno com envelope exp(−βt). Frequência em [18,22] de arquivo, β em
  [0,5] por segundo de arquivo, início 20 e 1, sem extrapolar. Comparar
  ao ajuste β=0 e à reta. Guardar RMS residuais e limites atingidos.
  O ajuste é diagnóstico de compatibilidade com queda de amplitude. Não
  estima amortecimento mecânico. Usar como frequência reportável o bin C3.

## Decisão

Mantêm-se estabilidade pelo maior Δf entre janela e cauda e razão estritamente
maior que 3 incluindo piso transferível. Nenhum diagnóstico substitui a
geometria, o piso ou a separação de efeitos de luz e câmera. Não criar
limiar confirmatório de fase ou de coerência. Encerrar após a matriz fixa,
sem novas variantes. Mensurar sensibilidade e relatar resultados adversos.
