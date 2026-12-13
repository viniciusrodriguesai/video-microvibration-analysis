# Decisões experimentais de 13/12/2026

**G1 com ressalvas para triagem.** As escolhas ocorreram após a coleta e a inspeção visual de 00A. O par preferido já era conhecido. Não há conjunto cego, repetições estatisticamente independentes dentro de um vídeo ou frequência física liberada. O operador ainda não confirmou os rótulos. O registro de autoria, agenda e obrigações continua em 02 e 07 do planejamento.

## Como conferir

Cruze o [manifesto](triagem_final/manifesto.csv) com [integridade](auditoria/integridade.csv), [amostras](auditoria/amostras.csv), [cadência](auditoria/cadencia.csv), [ROIs](auditoria/rois.csv) e [janelas](triagem_final/intervalos.json). Os nomes de imagens e PTS de referência são relativos a `../fortaleza_00a/`. Na pasta de cada ID dentro de `triagem_final/`, consulte `resumo.json` para métricas por recorte, `qualidade.csv` para falhas por quadro, `diagnostico.png` para a série integral e `inspecao.png` para extremos e amostras. As faixas sombreadas nos gráficos indicam as janelas em exame, inclusive as reprovadas. O resíduo desenhado é o da malha **integral**. Veja os resíduos locais no CSV. `leitura6/<ID>/frames.csv` vincula cada índice a PTS e diferenças BGR. `revisao_final/painel0.jpg` e `painel1.jpg` mostram começo, meio e fim. Os PNGs em tamanho nativo prevalecem.

A [lista de eventos](eventos.csv) marca fases aproximadas em quadros, com fim exclusivo. Não é anotação de contato quadro a quadro. Os limites vêm da inspeção das imagens de 00A, dos gráficos novos e da seção em x=1360–1361. A faixa grossa de movimento foi localizada também procurando excursões maiores que 9 px frente à mediana inicial dos primeiros 30 quadros, agrupadas com separação até um quarto da taxa nominal em quadros. São localizadores visuais, não testes de repouso nem de linearidade. O limiar equivale à metade da semialtura da janela histórica. Posições são índices de visibilidade em px. Tempo em segundos do arquivo.

## Régua

A régua está quase horizontal, apoiada à esquerda sob material empilhado, com ponta livre à direita. A extensão visível muda entre as tomadas. Não se conhece a rigidez do engaste. A mede a transição inferior claro → escuro em y crescente, projetada no plano. A0 é a janela preliminar de 00A. A referência F é o topo de um detalhe horizontal ao fundo, desfocado. A mão pode ocultá-lo. Não usar tecido como referência. L é brilho, sem subtração de posição. As coordenadas completas estão no cadastro de ROIs.

| ID e evidência | Comportamento inferido | Decisão |
|---|---|---|
| [R7270](triagem_final/R7270/diagnostico.png) | Alta confiança em flexões repetidas, menores que em R7271. Mudanças perto de 2,3, 5,0, 8,4 e 11,7 s além de manuseio inicial. | Em [420,516) A passa, mas F falha em 66/96. Oclusão e mudança de luz. Excluir do par. |
| [R7271](triagem_final/R7271/diagnostico.png) | Alta para três grandes flexões, retornos perto de 1,2, 6,4 e 12,1 s. | A falha em 83/240 na primeira janela. Na cauda [336,576) F falha em 11/240. Não usar para comparação controlada. |
| [R7272](triagem_final/R7272/diagnostico.png) | Média para controle. A seção deriva de cerca de y=541 a 555 sem soltura evidente. | Em [829,1069) F é inclinada em 240/240. Em [60,300) falha em 239/240. Reprovado nessa geometria e sem intercâmbio com as tomadas de 240. |
| [R7273](triagem_final/R7273/diagnostico.png) | Média para controle local. Há desvios perto de 1,3 e 9,2 s, mudança de brilho e maior diferença BGR no quadro 2218. | Centro e alternativa preservados. Adotar a alternativa [2640,3120) para triagem local e manter [1638,2118) para sensibilidade. |
| [R7274](triagem_final/R7274/diagnostico.png) | Alta para flexões e retornos amortecidos perto de 2,4, 7,0, 11,1 e 12,3 s. | A primeira tentativa [576,1056) tem 176 falhas em A0, 171 em A e 5 em F. Não concatenar quadros restantes. Usar [960,1440) antes da próxima intervenção. |
| [R7275](triagem_final/R7275/diagnostico.png) | Alta para flexões de amplitudes variadas perto de 1,5, 5,2, 7,8 e 12 s. Mudança adicional no fim. | Em [684,1080) há 99/396 falhas em F, com sombras ou oclusões. Não é réplica independente do par escolhido. |

[7269](../fortaleza_00a/7269.jpg) fica fora do inventário principal. A mão toca e flete a ponta, inclusive em 0,9675 s, 4,8367 s e 10,6408 s nos quadros-chave. Repouso apenas aparente em outros instantes. Não qualificar a tomada integral nem atribuir-lhe um decaimento quantitativo. Variantes IMG_E e cópias avulsas também seguem excluídas. Não atribuir diferenças entre tomadas exclusivamente à taxa nominal. Excitação, posição, fundo, exposição e enquadramento variaram.

## Par de trabalho pós-coleta

Critério de escolha anterior à análise de picos ou ganhos. Mesmo grupo nominal e enquadramento semelhante, referência geométrica e janela de 480 quadros. O trecho tardio de R7273 já estava proposto em 09. No centro, os cruzamentos inteiros de A variam de 641 a 644 e os de F de 316 a 319. Na alternativa, A varia de 643 a 644 e F de 314 a 315. A menor deriva aparente, depois do evento de 9,2 s, motiva a escolha. Manter a comparação central para revelar sensibilidade à seleção. A variação compartilhada e o desfoque impedem certificar imobilidade.

| Indicador | R7274 alvo | R7273 controle provável |
|---|---|---|
| Útil e contexto | [960,1440) e [900,1500) | [2640,3120) e [2580,3180) |
| Extremos do útil, s | 4,000417 a 5,996250 | 11,000833 a 12,997083 |
| N h em s | 2,000000 | 2,000418 |
| Fase a 30 Hz de arquivo, útil e contexto | 0 e 0 rad | 0,07411 e 0,06713 rad |
| Falhas A e F | zero em 480 e em 600 | zero em 480 e em 600 |
| Contraste mínimo A e F | 125,43 e 83,31 níveis | 125,42 e 70,13 níveis |
| Margem mínima A e F | 9 e 9 px | 12 e 11 px |
| Faixa de cruzamentos A e F | 635–646 e 315–317 px | 643–644 e 314–315 px |
| Faixa de média L | 165,31–166,73 | 171,28–171,72 |

A usa (1328,626,64,30), F (1640,300,38,26), L (1716,378,16,32). O par iguala o número de amostras. O relógio de arquivo difere por um tick no intervalo entre extremos. Para comparações sem essa diferença, manter o centro de R7273, usar ciclos/quadro ou as caudas de 240 quadros. Não declarar duas durações idênticas para os úteis principais. A guarda de 60 por lado verifica continuidade geométrica. Sua suficiência para filtros futuros permanece aberta.

A seção inteira de R7274 varia aproximadamente de 567 a 709 no primeiro evento. A janela de 480 quadros ainda inclui excursões visíveis. Na segunda metade, os índices inteiros ficam em 639–642. Preservar [1200,1440) e [2880,3120) como exploração pareada de menor excursão, com guardas [1140,1500) e [2820,3180). Ambas têm malha uniforme de arquivo, 240 quadros úteis e zero falhas A/F. O menor deslocamento aparente pode também ser ruído. Nenhuma destas observações comprova microdeslocamento, cinco ciclos úteis, ganho admissível ou validade de (1+α)|δ| < λ/8.

## Ventilador

Carcaça A (1252,388,54,14), suporte S (1190,708,130,32), pás P (432,380,104,104), batente F (1672,344,76,48) e parede L (1480,340,60,60). A e S vão de escuro a claro em x. F tem polaridade inversa. A0 e A1 preservam duas hipóteses alternativas. A foi centrada numa porção local mais vertical da silhueta por exame geométrico. Usar a mesma caixa nas quatro tomadas expõe perda de correspondência. P vê também a grade. P e L só sustentam diagnósticos em níveis de cinza.

| ID, trecho central e evidência | Inferência | Falhas de A em 480 | P e L, intervalos de média | Decisão |
|---|---|---:|---|---|
| [V7280](triagem_final/V7280/inspecao.png) [1664,2144) | Pás aparentemente paradas, alta. Desligado provável, média. | 0 | 31,57–32,15 e 222,17–223,13 | Inspeção condicional. A contém reflexo ou friso interno. Cuidado com dupla borda mesmo passando pela triagem. |
| [V7281](triagem_final/V7281/inspecao.png) [1661,2141) | Movimento, alta. Mínima provável, média. | 159 | 35,84–71,49 e 210,42–214,25 | Inclinação variável. Excluir a comparação da carcaça. |
| [V7282](triagem_final/V7282/inspecao.png) [1839,2319) | Movimento, alta. Intermediária provável, média. | 4 | 46,05–75,95 e 207,34–218,16 | A1 passa numericamente, porém há friso e variação de luz. Não substituir A para salvar o resultado. |
| [V7283](triagem_final/V7283/inspecao.png) [1654,2134) | Movimento, alta. Máxima provável, média. | 480 | 43,46–63,11 e 191,94–230,57 | Contraste instável, transições opostas, forte mudança de brilho. |

F passa nas quatro janelas centrais. S falha por inclinação em 480/480 em cada uma. P serve para aparência dinâmica e L evidencia exposição. A sequência de velocidades provém de hipótese do operador, sem dedução pela ordem alfabética ou pelos valores de brilho. Não há par do ventilador aprovado. Passagem de pás, eixo, harmônicos, aliasing, sombras, estabilização, compressão e vibração da carcaça permanecem distintos.
