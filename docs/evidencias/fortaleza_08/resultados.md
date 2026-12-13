# CP08 · Resultados verificados e limites de interpretação

[Base científica](README.md) · [Parecer](../../cp08.md) · [Verificações sobre os dados publicados](../../../tests/test_cp08.py)

## Três ensaios sintéticos e um pico de arquivo

| Fonte | Entrada e recorte | Estimador e resultado |
|---|---|---|
| [CP01, validação legada](../fortaleza_01/t00_final/validation/validacao.json) | Borda de 5 Hz, pico 0,7 px, 480 quadros a 120 FPS, ruído σ=2 níveis, semente 0 | Centroide da borda e periodograma Hann. Recuperou 5 Hz, Δf=0,25 Hz. RMS temporal de 0,49676 px no alvo e 0,05114 px no controle. Sem teste de ganho nesse resultado. |
| [CP03, EVM inicial](../fortaleza_03/results.json) | Textura a 5 Hz, 120 FPS, 480 quadros completos, banda 4–6 Hz e transições de 0,5 Hz | Projeção complexa no tom de 5 Hz da posição, RMS de um bin. Cinco picos de saída em 5 Hz. |
| [CP04, consolidado no CP07](../fortaleza_04_05/gains.csv) | Textura nominal a 20 Hz, 240 FPS, 960 quadros, miolo [240,720), banda 18–22 Hz e transições de 2 Hz | Hann e RMS de cinco bins em torno de k=40, Δf=0,5 Hz. Cinco picos nominais em 20 Hz. |
| [Régua R7274, CP02](../../cp02.md) | Borda real, intervalo principal [960,1440), 480 quadros | Pico candidato k=40, 0,08333 ciclo/quadro, 20 Hz **de arquivo**. A escolha posterior da banda não constitui confirmação independente. |

Nos dois ensaios nominais de EVM, a textura tem λ=32 px, pico de 0,20 px, quatro detalhes com peso 1 e tom no platô. Os ganhos coincidem a três casas. As frequências, amostragens e métricas de integração diferem. A tabela preserva seis casas para identificar a origem numérica, sem atribuir essa precisão à medição física.

| α adicional | Total ideal | CP03 a 5 Hz (×) | CP04 a 20 Hz (×) | Erro absoluto de amplitude a 20 Hz (px) | Estático ruidoso CP04, RMS em banda (px) |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1,000000 | 1,000000 | <0,00001 | 0,00086 |
| 1 | 2 | 1,957862 | 1,957861 | 0,00843 | 0,00165 |
| 2 | 3 | 2,911588 | 2,911586 | 0,01768 | 0,00244 |
| 5 | 6 | 5,728854 | 5,728851 | 0,05423 | 0,00482 |
| 10 | 11 | 10,180513 | 10,180507 | 0,16390 | 0,00878 |

O erro compara a amplitude do bin com a trajetória ideal sob a mesma janela. No nominal do CP04, α=10 levou o RMS de 0,14142 a 1,43974 px, com desvio de 7,45% frente ao ganho ideal e RMSE de imagem de 0,01463 em luminância normalizada. Clipping nominal zero. O controle com ruído σ=2/255 e semente 19 ficou abaixo de 0,01 px **em banda**, com 0,01518 px de RMS temporal total.

![Figura 1. Ganho nominal e ruído em banda no CP04 a 20 Hz](../fortaleza_06_07/synthetic.png)

**Figura 1.** [Dados de origem](../fortaleza_06_07/comparison.csv). Uma realização por condição ruidosa. A [comparação animada já existente](../fortaleza_04_05/comparison.json) usa 480 quadros a 30 FPS de reprodução. O arquivo audiovisual permanece local.

### Controles, escalas e falhas

- [CP02](../../cp02.md) registrou dez condições positivas dentro das tolerâncias e zero detecções relativas em seis desafios. RMSE centrado máximo de 0,06684 px. A 5,2 Hz, bin de 5 Hz e estimativa interpolada de 5,2002 Hz. O viés de amplitude do bin foi −0,0711 px. O piso sintético não se transfere ao vídeo comprimido.
- No CP03, com pico de 0,10 px, α=5 e pesos `[0, 0.5, 1]` (três detalhes), λ de 4, 8, 16 e 32 px deu 1,010×, 2,345×, 4,231× e 3,029×. Para 4 px, 0,60 ≥ 0,50 px pelo maior ganho ativo. Esse ponto é diagnóstico. A resposta não é monotônica. A cintilação de contraste sem movimento causou 60,03% de clipping em α=10.
- No CP04, **58 combinações de movimento aprovadas, dez controles aprovados e dois limites** entre 14 condições × cinco ganhos. Maior desvio de ganho dentro do domínio de 13,77% (pico 0,35 px, α=10), abaixo de 15%. Maior erro de frequência de 0,20 Hz (20,2 → 20 Hz), abaixo de meio bin. Em α=10, os tons de 17 e 12 Hz deram 5,729× e 1,000× frente aos ideais de 6× e 1×.
- Com pico de 1 px e λ=32 px, os deslocamentos ideais de 6 e 11 px excedem o limite de 4 px. Ganhos aparentes de 4,638× e 6,425×, com 0% e 19,60% de clipping. No primeiro caso o RMSE da trajetória já foi 0,987 px. A ausência de saturação não assegura fidelidade.

## Campo · apenas resultados exploratórios

[Inventário e decisões por tomada](../fortaleza_01/qualificacao.md) · [Integridade](../fortaleza_01/auditoria/integridade.csv). Dez originais distintos e 32.533 quadros alinhados aos PTS. A triagem excluiu R7270, R7271, R7272 e R7275 do par por perdas, inclinação ou oclusões no alvo ou no fundo. R7273 é controle provável de R7274. As quatro condições do ventilador também são inferidas. Não se isolou efeito de 120 contra 240 FPS. Caudas e ganhos do mesmo vídeo não são réplicas independentes.

![Figura 2. Estabilidade da régua e contraste do suporte do ventilador](../fortaleza_06_07/field.png)

**Figura 2.** À esquerda, diferença entre correções curta e longa dividida pela norma da longa no mesmo miolo. As cruzes indicam rastreio perdido. À direita, RMS em cinco bins centrados no pico do suporte, com fundo e controle avaliados nos mesmos bins.

| Investigação | Evidência que se pode apresentar | Motivo do veto |
|---|---|---|
| [Régua CP05](../fortaleza_04_05/guards.csv) | Guardas periódicas 120/240 no controle deram 0,82% e 0,77%. Reflexão 45/90 no alvo deu 1,17% no principal e 5,38% na cauda. | Limite interno de 1%. [Intervenção seguinte](../fortaleza_04_05/contexts.csv) compromete luz e referência quando se amplia o contexto. |
| [Régua CP06](../fortaleza_06_07/boundaries.csv) | Na cauda [1200,1440), guardas 120/48 → 240/96 com reflexão deram 1,19%. Oito comparações elegíveis no alvo excederam 1% e oito foram excluídas. | Excursão de 11,69 px pico a pico no contexto longo desse contraste. Escala da borda e referência insuficientes. A reflexão não recupera observações. |
| [Estresse rejeitado da régua](../fortaleza_04_05/stress.csv) | No alvo principal, clipping da borda de 0%, 0,19% e 2,14% para α=0, 5 e 10. Com α=10 houve 58 perdas. | Rastreio no interior após corte de halo. O RMS com α=0 aqui não equivale à medição da ROI inteira do CP02. Sem ganho efetivo real. |
| [Ventilador](../fortaleza_06_07/fan.csv) | Em 480 quadros, bins suporte/pás de 7/8, 6/31, 37/37 e 51/51 em V7280–83. Na carcaça do controle, 480/480 falhas por reversão de contraste. | Carcaça sem par válido. No suporte, modulação das pás, sombras locais, câmera, harmônicos e aliasing continuam plausíveis. Sem EVM no ventilador. |
| [Contraste do suporte](../fortaleza_06_07/contrast.csv) | Só V7283 superou 3× fundo e controle no centro e na cauda. Para k=51 e N=480, RMS de 0,1165, 0,0069 e 0,0022 px respectivamente no suporte, fundo e controle. | O pico coincide com o de intensidade nas pás. Faltam piso comparável, referência verificada e isolamento da origem mecânica. |

**Permanece vedado** afirmar fundamental física, RPM, amplitude calibrada, compensação de câmera, exatidão de sensor ou amplificação real validada. O protocolo local 07A permanece como proposta futura de régua com excitação isolada, iluminação e câmera estáveis, referência independente, escala no plano e verificação externa do tempo. Para o ventilador seriam necessários controle rastreável e separação da iluminação das pás e da estrutura, com referência independente. Nenhuma coleta adicional nesta etapa.

## Matriz de conclusões e evidências

| Conclusão | Grau e escopo | Evidência |
|---|---|---|
| Ganhos adicionais, ideais e efetivos são quantitativamente comparáveis | Sustentada no sintético nominal | [CP03](../fortaleza_03/results.json) e [CP04](../fortaleza_04_05/gains.csv), razões da primeira tabela de ganhos |
| A escala influencia o ganho | Sustentada nas quatro texturas. Parcialmente sustentada como previsão por nível, devido à sobreposição e ao residual | [CP03, scales](../fortaleza_03/results.json) e [projeção CP05](../../cp04_05.md) |
| Exceder a orientação de linearidade pode distorcer mesmo sem clipping | Sustentada nos estresses. Limiar universal de exatidão não sustentado | [CP04, large](../fortaleza_04_05/gains.csv) |
| O ganho amplia movimento e ruído | Sustentada nas realizações ensaiadas. Melhoria geral da relação sinal/ruído não sustentada | [Nominal e estático](../fortaleza_06_07/comparison.csv) |
| As fronteiras influenciam o resultado | Sustentada nos recortes. Suficiência de uma guarda fixa não sustentada | [CP05](../fortaleza_04_05/guards.csv) e [CP06](../fortaleza_06_07/boundaries.csv) |
| A reutilização reduz em 53,9% o tempo mediano sem mudar pixels | Sustentada no [benchmark](../fortaleza_06_07/benchmark.csv). Extrapolação a vídeos inteiros não sustentada | [Implementação](../../../src/evm.py), [comparador](../../../src/evm_benchmark.py) e [teste de equivalência](../../../tests/test_evm_many.py) |
| Os picos reais identificam vibração mecânica fundamental | Não sustentada | [CP02](../../cp02.md), [CP06](../../cp06_07.md) e vetos acima |

**Desempenho.** O CP07 mediu a pilha nominal 960×9×128, quatro detalhes, cinco ganhos, uma thread, sem codec e com hash. Excluída a rodada 0, as medianas de três rodadas foram 1,216050 s independente e 0,560717 s compartilhada. A redução é 100 × (1 − compartilhada/independente) = 53,89%, com fator de 2,17×. Picos residentes de 120,34 e 120,07 MiB. Oito hashes iguais. A FFT e a pirâmide são reutilizadas e cada saída é sintetizada na mesma ordem. O CP08 reconferiu os pixels nos dois modos. A amostra pequena e a carga não controlada da máquina limitam a comparação temporal.
