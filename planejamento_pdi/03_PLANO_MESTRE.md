# 03 · Plano mestre de desenvolvimento

**Proposta para aprovação · projeto individual · 12/12/2026**
Até 14/12, o objetivo é demonstrar EVM linear por pirâmide Laplaciana e FFT temporal e sustentar uma estimativa de movimento no original com comparação controlada. Se a medição real falhar, demonstrar separadamente o resultado sintético e a falha experimental. Ensaio exclusivo em 15/12 e apresentação assíncrona em 16/12. Ver [cronograma](07_CRONOGRAMA.md).

A base é o pacote `src` existente em Python 3.11, com OpenCV, NumPy, SciPy, Matplotlib e pytest. Estender a CLI. A medição escalar no original e a amplificação por pixel são caminhos separados que compartilham a entrada, o intervalo temporal e as ROIs. Todos os nomes novos abaixo são propostas. Nada nesta lista autoriza implementação, instalação, commit, publicação ou envio.

**Prioridades.** P0 é obrigatório para a missão ou para sustentar a conclusão indicada. P1 é melhoria relevante após estabilizar P0. P2 é opcional e fica fora da entrega de 14/12. As estimativas são horas de trabalho focado do aluno com assistência, sem garantia de tempo de processamento. Executar os blocos em sequência, deixando o computador processar enquanto se prepara a documentação, se houver memória.

## Visão de execução

| Fase | Prioridade | Depende de | Trabalho base | Decisão de saída |
|---|---|---|---:|---|
| F0 · confirmar escopo | P0 | aprovação do aluno | 0h30 | G0 |
| F1 · inventário experimental | P0 | F0 | 1h30 | G1 |
| F2 · medição no original | P0 | F0, F1 para clipes reais | 2h30 | G2 e G3 |
| F3 · pirâmide e FFT temporal | P0 | F0, independe das classificações reais | 2h00 | G4 |
| F4 · amplificação e demonstração sintética | P0 | F3 e referência sintética | 2h00 | G5 |
| F5 · comparação real | P0 no par mínimo, P1 na extensão | F1–F4 | 2h00 | G6 |
| F6 · relatório e pacote | P0 | F2–F5 para fechar números | 3h00 | G7 |
| F7 · ensaio e apresentação | P0 | F6 | 1h00 + 2h00 | G8 |

Total base de 13h30 até 14/12, mais 3h para ensaio e gravação. Prever reserva no [cronograma](07_CRONOGRAMA.md). Não há margem confortável para reescrita. Se faltarem rótulos ou metadados, seguir com F3, F4 e a estrutura do relatório após aprovação, preservando a restrição em F5.

## Procedimento comum após aprovação

Para cada função científica, registrar o comportamento esperado, escrever o teste que evidencia a lacuna, executar o teste isolado e só então implementar o mínimo necessário. Repetir o teste e a suíte integral em pasta inédita. Para regressões, registrar entrada, falha reproduzida e causa antes de corrigir. Documentar versão, comando, resultado e localização da evidência em `STATUS.md` nas fases futuras. Manter revisão humana e, se disponível, revisão independente. Não marcar uma etapa pelo simples fato de existir um arquivo.

Cinco pontos de revisão recebem testes explícitos em [06](06_CRITERIOS_DE_APROVACAO.md). F1 cobre tempo irregular e artefatos de exportação. F2 cobre borda invertida, mais de uma transição e falso pico. F3 cobre dimensão ímpar e eixo temporal. F4 cobre saturação, amplificação de ruído e identidade. F5 cobre movimento de câmera e interpretações equivocadas do ventilador.

## F0 · Delimitar o ensaio e a entrega

**P0 · 30 min.** Esta fase depende da aprovação do PROMPT 00. Skills pertinentes — `writing-plans`, `scientific-critical-thinking` e `video-microvibration-analysis`. Arquivos — este plano, `02_MATRIZ_DE_REQUISITOS.md`, `STATUS.md` e `docs/inspecao.md`.

- [ ] Registrar resposta sobre procedência dos arquivos, condições da régua, ordem do ventilador, existência de controle e horário disponível. Marcar desconhecidos sem preencher por inferência.
- [ ] Confirmar logística dos anexos e impresso. Fixar pergunta sobre ganho, ruído e frequência estimável, hipóteses, critérios de inclusão e versão do protocolo.
- [ ] **Entregável e teste.** Checklist datado de escopo, comparação de `git status` com a base, lista de fontes e integridade inicial G0. Aprovar com permissão de trabalho e limites documentados. A falta de confirmação do impresso permanece pendência de entrega.
- **Risco.** Confundir roteiro histórico com aviso novo. Usar a precedência registrada em R08–R10.

## F1 · Qualificar arquivos e selecionar o par

**P0 · 1h30.** Requer F0 e leitura local dos MOV. Skills — `python-opencv`, `video-microvibration-analysis` e `verification-before-completion`. Arquivos — `src/video.py`, `src/__main__.py`, `tests/test_video.py`, `docs/inspecao.md` e `outputs/<execução>/inventario.csv`. Manter `data/raw/manifest.csv` sem caminhos privados.

- [ ] Reutilizar `inspect` com destino exclusivo por ID. Confrontar dimensões, índice inicial e final, contagem decodificada, timestamps e hashes com [00](00_AUDITORIA_INICIAL.md). Conservar as três imagens de revisão e o estado da base temporal.
- [ ] Revisar manualmente condições e ROIs. Registrar origem de cada rótulo. Selecionar par compatível e segmento conforme [05](05_PROTOCOLO_EXPERIMENTAL.md). Marcar se a reprodução ou a câmera lenta impede interpretação física.
- [ ] **Entregáveis.** Dez decisões documentadas, recortes de referência e configuração contendo ID, intervalo [início,fim), taxa/tempo, unidade e coordenadas.
- [ ] **Testes e aprovação.** G1 e regressão de inspeção. Exercitar FPS ausente, PTS irregulares, arquivo ausente e colisão de destino. Dez decisões encerram o inventário. Só as entradas elegíveis sustentam análise física.
- **Risco.** OpenCV pode expor outra orientação ou cadência. Comparar com FFmpeg local e retornar inconclusivo se persistir dúvida.

## F2 · Estimar deslocamento e pico no original

**P0 · 2h30.** Requer F0 para síntese e F1 para uso real. Skills — `signal-processing`, `scipy`, `python-opencv` e `test-driven-development`. Arquivos — `src/validation.py`, `src/synthetic.py`, novo `src/measurement.py`, `src/__main__.py` e `tests/test_measurement.py`.

- [ ] Preservar `validate_pair`. Extrair função comum de posição para perfil x ou y e polaridade definida, retornando posição em px e indicador de qualidade. Usar ROI manual registrada quando Sobel falhar. Rejeitar recorte ambíguo.
- [ ] Implementar espectro de série uniforme com média removida, Hann, PSD, Δf, RMS e resultado sem pico. Medir alvo, referência e luminosidade em separado. A CLI proposta `measure` consome configuração F1 e produz `serie.csv`, `espectro.csv`, `metricas.json` e figura.
- [ ] **Testes e aprovação.** Rodar `tests/test_measurement.py` para S1–S6, unidade da PSD, deslocamento nulo e variação de ROI. G2 habilita o estimador nas condições testadas. G3 qualifica cada resultado real.
- **Risco.** O sinal pode decair ou o maior pico não ser a fundamental. Guardar série e interferentes. Não forçar resultado em Hz.

## F3 · Construir pirâmide e filtro temporal

**P0 · 2h.** Requer F0. Pode avançar com dados sintéticos enquanto F1 aguarda informações. Skills — `python-opencv`, `scipy`, `signal-processing` e `test-driven-development`. Novos arquivos — `src/pyramid.py`, `src/temporal.py`, `tests/test_pyramid.py` e `tests/test_temporal.py`.

- [ ] Implementar `decompose(frame, levels)` → bandas mais residual e `reconstruct(bands, residual)` → quadro flutuante. Conferir sinais e dimensões.
- [ ] Implementar `bandpass(stack, fs, low, high, transition)` no eixo 0 com `scipy.fft.rfft/irfft`, extensão refletida e transição de cosseno. Registrar tamanho da extensão e retirar margens contaminadas. Preservar o comprimento ímpar. Checar suporte da banda.
- [ ] **Entregáveis e testes.** Funções isoladas, tabela de erro e resposta de frequência. G4 para reconstrução e dois tons independentes. Executar ambos os módulos de teste e suíte.
- **Risco.** FFT de toda a cena excede a memória. Adotar primeiro recorte em luminância, por exemplo 192×128 com margem incluída e duração curta, ajustado à cena. Medir custo e evitar manter todas as cópias de todos os ganhos.

## F4 · Integrar EVM e testar ganhos

**P0 · 2h.** Requer F3 e sintético controlado. Skills — `video-microvibration-analysis`, `python-opencv`, `test-driven-development` e `systematic-debugging` se houver erro. Arquivos — novo `src/evm.py`, `src/__main__.py` e `tests/test_evm.py`.

- [ ] Compor `magnify(stack, config)` → quadros flutuantes e métricas. Fixar a banda, níveis ativos, atenuação e margens. Começar com três reduções se o tamanho permitir. Preservar residual e justificar níveis excluídos.
- [ ] Validar α=0, 5 e 10 antes do codec. Medir clipping e ganho aparente. Exportar comparação sincronizada e identificar explicitamente EVM restrita à ROI.
- [ ] **Entregáveis e testes.** CLI proposta `magnify`, vídeo sintético comparativo, configuração e métricas. G5 inclui identidade, aumento em banda, controle, tamanho, duração e releitura do vídeo.
- **Risco.** Ganho solicitado pode deformar a borda. Conservar caso malsucedido e reduzir apenas a seleção de demonstração. Não trocar a banda entre ganhos.

## F5 · Comparar tomadas e produzir evidência

**P0 · 2h.** Requer F1–F4, G3 para interpretação quantitativa. Skills — `video-microvibration-analysis`, `scientific-visualization`, `uncertainty-and-units` e `scientific-critical-thinking`. Arquivos — `src/measurement.py`, `src/evm.py`, `src/__main__.py`, `tests/test_experiment.py` e `outputs/<execução>/`.

- [ ] Fixar par sem consultar o efeito amplificado. Rodar três ganhos por condição, uma vez por configuração. Verificar dimensões, sincronia, comportamento do fundo e controle, margens e tabela de artefatos.
- [ ] Comparar RMS e frequência candidata original, erro sintético e sensibilidade. Identificar unidades e limitações em figura, tabela e vídeo curto. Registrar observação do aluno sobre legibilidade.
- [ ] **Entregáveis e testes.** G6, seis linhas mínimas, consistência automática de ID, banda, intervalo e ganho, figura reproduzível e clipe lado a lado. Verificar visualmente a cena. Se não houver par, documentar a lacuna e manter G6 aberto.
- **P1.** Estender análise escalar às demais tomadas elegíveis, contrastar taxas comparáveis e examinar ventilador desligado e três velocidades. Reservar 1–2h extras só se houver folga real após G7.
- **Risco.** Selecionar apenas cenas favoráveis. Manter as dez decisões e interpretações alternativas.

## F6 · Consolidar entrega técnica

**P0 · 3h.** Depende dos resultados ou da documentação explícita das falhas em F2–F5. Skills — `scientific-writing`, `scientific-slides`, `verification-before-completion`. Arquivos — `README.md`, `STATUS.md`, `requirements.txt` se necessário, `docs/relatorio.md` e pacote local privado em `outputs/<execução>/entrega/`.

- [ ] Redigir as seções R08, separar contribuição própria do método de Wu, discutir limites, elaborar seis slides como opção de síntese e salvar PDF legível e versão para impressão.
- [ ] Reproduzir CLI e testes em pasta inédita, confrontar números, preservar logs, revisar licença, nomes de arquivo, privacidade e instruções. Guardar cópia local separada dos produtos essenciais. Evitar duplicação de dados pessoais.
- [ ] **Entregáveis e testes.** G7, pacote revisado de código, relatório, slides, figuras, dados sintéticos e demonstração autorizada. Conferir abertura e execução sem internet e listar pendências. Uso futuro de material pessoal requer revisão prévia.
- **Risco.** Arquivo final com saída obsoleta. Usar uma única tabela congelada para toda a comunicação.

## F7 · Ensaiar e gravar

**P0 · 1h em 15/12 e 2h em 16/12.** Requer F6. Skills — `scientific-slides` e `verification-before-completion`. Arquivos — PDF, demonstração e gravação privada `apresentacao.mp4`.

- [ ] Ensaiar duas vezes com cronômetro e responder questões sobre Nyquist, ROI, ganho, controle e limites. Alvo de fala de 7–9 min com margem de edição.
- [ ] Gravar participação do próprio aluno, reproduzir integralmente e conferir áudio, tempo e identificação. **Entregável e teste.** G8 com duração total máxima de 10 min. Registrar prontidão separadamente do comprovante de entrega.
- **Risco.** Falha de captura ou prazo. Fazer teste curto de áudio e tela e reservar o dia 16 para nova gravação, se necessária. Nenhum envio está autorizado.

**P2, adiar.** Interface gráfica, execução em tempo real, aprendizagem profunda, método baseado em fase, reconstrução integral em 1080p, calibração mecânica e estatística inferencial. Não são pré-requisitos para esta entrega.
