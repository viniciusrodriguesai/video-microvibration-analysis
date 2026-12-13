# 06 · Critérios objetivos de aprovação

**Estado em 12/12/2026.** Só os resultados históricos reproduzidos em G2 estão demonstrados no código atual. As demais verificações são futuras, salvo evidência explicitamente indicada. Os valores numéricos novos são critérios de engenharia propostos após a coleta. Devem ser revisados e congelados antes da execução correspondente. Não constituem exigências do professor, testes estatísticos ou garantias de calibração.

Usar quatro resultados por verificação — aprovado, reprovado, inconclusivo, não executado. Guardar comando, parâmetros, versão, resultado esperado e observado, evidência e justificativa. Uma exclusão documentada pode aprovar a triagem sem aprovar a medição. Qualquer revisão de limiar deve preservar a tentativa anterior e explicar a mudança.

## G0 · Autorização e integridade

- [x] Tema individual conferido em fonte do professor. Inventário e base Git descritos em [00](00_AUDITORIA_INICIAL.md).
- [ ] Aluno aprova a próxima etapa. Registrar quais condições estão confirmadas e quais continuam desconhecidas.
- [ ] Verificar hashes das dez entradas antes e depois das futuras execuções. Destino pré-existente deve causar erro sem alteração. Nenhuma mídia bruta ou caminho privado em arquivos públicos. Nenhum envio automático.

## G1 · Aptidão da tomada

- [ ] Dez IDs únicos, uma linha por tomada candidata, associação de cena e taxa alegada separada de condição observada. Preencher origem, hash, dimensões, contagem, cadência, PTS e alterações declaradas. Confrontar contagem de quadros do leitor do projeto com inventário e explicar divergências.
- [ ] PTS em ordem de apresentação estritamente crescentes no trecho. Marcar diferenças fora de 0,5 a 1,5 vezes a mediana, repetições por conteúdo e mudanças de velocidade. É um rastreio de anomalias. Ausência de alertas não comprova o relógio.
- [ ] Liberar Hz de aquisição somente com proveniência e correspondência entre imagens e tempo físico demonstradas. Ajustar malha afim aos tempos e avaliar o erro máximo de fase 2π·f_alta·máx|tᵢ−t_ajustado|. Meta conservadora ≤ 0,1 rad no limite superior analisado. Acima disso, usar trecho melhor, reamostragem validada ou impedir FFT física. Não adotar automaticamente 120 ou 240.
- [ ] Trecho com quadro ausente ou falha de rastreio sem tratamento não segue para FFT uniforme. Registrar exclusão, análise apenas em ciclos/quadro ou série validada. O anúncio de “fundamental física comprovada” permanece vedado sem sustentação independente.

## G2 · Regressão e referência conhecida

**Já existente.** Nove testes aprovados duas vezes, caso curto de 6 Hz e réplica CLI de 5 Hz aprovados. O código exige dois ciclos, erro ≤ Δf/2 + 10⁻⁹ Hz e RMS do controle inferior a ⅓ do RMS do alvo. Preservar integralmente esses testes. Reexecutar a suíte após cada alteração, sem ocultar falhas ou remover casos.

**Matriz adicional mínima proposta** · Duração 2 s salvo indicação, pico em px, ruído em níveis de cinza, semente 7. Usar síntese com perfil suavizado independente do centroide em pelo menos um caso.

| Caso | Entrada | Aprovação esperada |
|---|---|---|
| S1 | x, 120 FPS, 5 Hz, 0,7 px, ruído 0 | Erro ≤ meio bin e erro absoluto de RMS centrado ≤ 0,05 px frente a 0,7/√2 |
| S2 | y, borda invertida, 240 FPS, 5,2 Hz, 0,7 px, ruído 1 | Detectar orientação declarada, erro ≤ 0,25 Hz com Δf=0,5 Hz e erro RMS da trajetória centrada ≤ 0,10 px |
| S3 | Controle parado sem ruído, depois ruído 2 e modulação global de brilho de 5 níveis a 5 Hz sem movimento | Nenhuma classificação de movimento próprio, identificar modulação na série de intensidade |
| S4 | Translação global comum ao alvo e à referência, 0,7 px a 5 Hz, sem movimento relativo | Resíduo corrigido com RMS ≤ 0,05 px e nenhum movimento relativo detectado |
| S5 | Série constante, ROI sem contraste, PTS repetido, lacuna, taxa inválida e banda tocando Nyquist | Erro interpretável ou estado inconclusivo, sem pico físico publicado |
| S6 | Seno amostrado matematicamente a 120 FPS com frequência de entrada de 80 Hz | Demonstrar dobra a 40 Hz e rejeitar configuração acima de Nyquist no gerador. O caso é didático. |

As tolerâncias em px procuram discriminar erros da ordem de uma fração do deslocamento imposto. Se falharem, medir o limite do estimador e restringir o escopo declarado.

## G3 · Medição e decisão de detecção

- [ ] ROI revista em pelo menos três quadros e nas excursões extremas. Normal, polaridade, contraste, referência fixa e controle registrados. Exigir trecho contínuo sem falha, uma borda rastreável, sem toque na margem e sem oclusão. Guardar também as amostras rejeitadas.
- [ ] Remover média, Hann periódica e PSD unilateral. Conferir o eixo com `rfftfreq`, Δf=fₛ/N e unidades. Testar PSD integrada contra Σ(w·x_centrado)²/Σw² em série sintética, erro relativo ≤ 10⁻⁵ para energia não nula.
- [ ] Para promover um pico a candidato quantitativo, exigir ≥ 5 ciclos úteis, pico interior à banda observável, estabilidade dentro do maior Δf dos recortes de sensibilidade, e separação de controle e fundo segundo o critério abaixo. Reportar mudanças e ambiguidades.
- [ ] Proposta de triagem para séries de mesma duração e unidade em px. Calcular RMS integrado em ±2 bins do pico no alvo, na referência e no controle. Exigir alvo > 3 × maior RMS entre fundo, controle e piso sintético de ruído medido com estimador comparável. Sem piso aplicável ou com referência inválida, classificar como exploratório. A razão 3 é heurística conservadora a testar em S1–S4, sem interpretação probabilística. Comparar frequência do brilho separadamente. Coincidência sem explicação, harmônicos ambíguos ou pico que desaparece na correção impedem alegação de fundamental.

## G4 · Pirâmide e filtro

- [ ] Imagem constante, impulso, rampa e ruído em tamanhos 128×192 e 127×191. Verificar coeficientes negativos quando esperados, residual, formas e máximo erro absoluto de reconstrução ≤ 10⁻⁵ em [0,1] antes de recorte ou codec, sem NaN/Inf.
- [ ] Teste multissinal temporal com pixels distintos, 120 FPS, 4 s, tons de 5 e 15 Hz, platô 4–6 Hz e transições de 0,5 Hz. Na parte central, após margens de 1 s em cada ponta, razão de amplitude por projeção senoidal de 0,95 a 1,05 no tom de 5 Hz, ≤ 0,05 em 15 Hz. Constante rejeitada até 10⁻⁵. Repetir com comprimento ímpar verificando tamanho da inversa. A meta fora da banda corresponde a cerca de −26 dB de amplitude.
- [ ] Testar banda inválida, transição fora do domínio, eixo errado e sequência curta. Falha explícita na entrada inválida. Inspecionar bordas temporais em degrau e decidir margens antes de reutilizar o filtro.

## G5 · EVM e ganho

- [ ] α=0 no caminho completo, com mesmo limite de 10⁻⁵ de G4, sem conversão para vídeo. Validar separado do codec.
- [ ] Para textura senoidal de λ=32 px e deslocamento de pico 0,2 px a 5 Hz, α=5 e 10 satisfazem a orientação da Eq. 14. Em teste controlado de ganho uniforme nas bandas que contêm a textura, verificar aumento do componente na banda, frequência dentro de meio bin e erro relativo ≤ 15% frente a 1+α, sem clipping. Medir deslocamento aparente por fase espacial da textura ou ajuste independente. Na configuração multiescala atenuada, registrar o ganho efetivo sem impor 1+α.
- [ ] Na entrada estática sem ruído o movimento criado deve ser nulo até 10⁻⁵ em intensidade normalizada. Medir resposta em controle com ruído e cintilação. Não exigir que um amplificador elimine variações de brilho na própria banda.
- [ ] Vídeo de saída abre, contagem e dimensões correspondem à configuração, cadência de exibição declarada e sem desalinhamento. Separar erros de codificação da identidade numérica.

## G6 · Experimento real

- [ ] Pelo menos uma tomada elegível e um controle real compatível, cada um com α=0/5/10. Seis registros mínimos com parâmetros iguais, incluindo resultados negativos, por par. As dez decisões de triagem continuam obrigatórias.
- [ ] CSV, imagem de ROIs, gráfico de sinal e PSD com eixos e unidades, vídeo comparativo, versões e comando. Tabela com RMS, ruído, clipping, ganhos e flags conforme [05](05_PROTOCOLO_EXPERIMENTAL.md).
- [ ] Qualificar ganho para demonstração quantitativa apenas quando houver aumento mensurável acima da variação observada na análise de sensibilidade, sem perda de rastreio, halo que desdobre a borda ou saturação na própria borda. Relatar percentual total fora de faixa em todos os casos. Se nenhum passar, demonstrar a limitação. Sem controle real, G6 fica incompleto.

## G7 e G8 · Entrega e apresentação

- [ ] **G7, até 14/12.** Reexecutar suíte e demonstração em destino novo. Conferir cada número do relatório, slides e vídeo contra CSV/JSON. Revisar os seis blocos do relatório, referências, código, instruções, slides, PDF, impressão e privacidade. Arquivos abrem sem rede. Não encobrir G1–G6 pendentes.
- [ ] **G8, ensaio em 15/12 e gravação em 16/12.** Dois ensaios cronometrados. Autor explica método, ferramentas, contribuição, dificuldades e melhorias. Conferir áudio, tela, duração total ≤ 600 s incluindo abertura e créditos e reprodução local integral. Vídeo pronto e envio comprovado são estados distintos. Somente o aluno ou ação explicitamente autorizada pode realizar o envio.
