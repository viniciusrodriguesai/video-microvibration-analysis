# 05 · Protocolo experimental proposto

**Versão de 12/12/2026, após a coleta. Aguardando aprovação.** O ensaio principal compara, em uma mesma cena, a visibilidade de uma oscilação, o deslocamento aparente e o ruído ao variar α. A análise de frequência usa os quadros originais. A EVM produz uma demonstração e permite avaliar artefatos. A unidade observacional é a tomada. Ganhos, recortes, quadros e cópias da mesma tomada são medidas relacionadas.

## O que se sabia e o que está sendo escolhido agora

| Momento | Conteúdo | Limite da evidência |
|---|---|---|
| Orientações de novembro | Tema 1, contribuição individual, proposta de pirâmide e FFT temporal | Fonte do professor. Ver [matriz](02_MATRIZ_DE_REQUISITOS.md). |
| Roteiro de 02/12 e plano de 04/12 | Régua, controle parado, FFT com Hann, comparação com banda fixa e ganhos 0/5/10 já constavam do planejamento | Não se comprovou a precedência de cada decisão em relação a cada filmagem ou a sua execução. |
| Coleta relatada pelo aluno | iPhone 14 Pro, 3 + 3 tomadas da régua e 4 do ventilador, incluindo desligado e três velocidades | Não pressupor tripé, travamento, repetição, comprimento livre, ordem, orientação nem rota de exportação. |
| **Pós-coleta, nesta auditoria** | Lista candidata por subpasta, exclusão provisória de variantes, preferência pela régua, regra de seleção de trecho, referências de fundo, formas de estimar erro, limiares G1–G6 e ordem de corte de escopo | Propostas para aprovação, sem pré-registro retrospectivo. Registrar toda mudança com data, motivo e resultados que a motivaram. |

Nenhum espectro real foi produzido nesta auditoria. Eventuais picos vistos em análises anteriores são exploratórios. Documentar quais tomadas já foram examinadas. Usar outra tomada compatível como verificação somente se realmente houver uma não utilizada para ajustar o método. Sem essa separação, declarar a análise exploratória.

## 1 · Seleção e rastreabilidade

1. Partir das dez linhas de [inventário](00_AUDITORIA_INICIAL.md). Usar o sufixo como ID, com prefixo R ou V. Conferir SHA-256 local. Manter `IMG_E`, 7269, versões avulsas e duplicatas em registro separado. Registrar fornecedor, exportação e identificação da condição sem inferir a ordem.
2. Registrar para cada arquivo se houve corte, edição de câmera lenta, interpolação ou conversão. Confirmar FPS configurado, contagem, duração do arquivo, FPS de reprodução da demonstração e relação temporal com a aquisição. Não copiar a cadência do diretório para o campo de valor confirmado.
3. Separar PTS de apresentação, em ordem de exibição, de DTS de decodificação. Conferir contagem no leitor efetivamente utilizado, PTS repetidos, saltos, trechos com velocidade alterada e diferenças quadro a quadro. Confirmar visualmente trechos suspeitos. Assinaturas diferentes não descartam quadros repetidos após recompressão.
4. Aplicar G1. Se houver mapeamento físico sustentado e uniforme, usar o tempo de aquisição. Para pequenas variações de PTS, confrontar a malha uniforme com a malha dos timestamps. Reamostrar apenas com justificativa e validar a sensibilidade. Se houver lacunas não resolvidas, restringir a um trecho contínuo. Se só a ordem for confiável, usar ciclos/quadro, identificar a base da banda e vedar interpretação em Hz físicos. Se nem a ordem for demonstrável, excluir da FFT e registrar o motivo.
5. Elaborar dez fichas. Para a demonstração, entre pares de mesma cena e taxa com condições verificadas, preferir a régua com referência fixa, controle comparável, borda única visível e maior intervalo contínuo válido. Desempatar pelo menor ID. Decidir antes de comparar alturas dos picos. Se não houver par da régua, avaliar carcaça ligada/desligada com a mesma regra. Fundo isolado não substitui controle real.

## 2 · ROIs e intervalo

- Salvar coordenadas (x,y,w,h), origem superior esquerda após orientação do quadro, normal da borda, polaridade e retângulo maior de processamento com margem. Fixar coordenadas entre ganhos. Conferir primeiro, meio, fim, instantes de maior excursão e perda de qualidade.
- **Régua.** Identificar engaste, ponta livre, mão e momento da soltura. Perto da ponta, escolher uma única transição de alto contraste, sem marcações concorrentes. Para borda horizontal medir y, para vertical medir x. Para oblíqua, projetar na normal se validado ou excluir. Confirmar se o movimento é visível no plano. Uma borda mede uma componente projetada.
- **Ventilador.** ROI principal numa borda rígida da carcaça sem varredura das pás ou sombras dominantes. Identificar o desligado por registro ou inspeção humana. Manter V7280–V7283 sem rótulos individuais até confirmação. ROI separada de pás, se usada, só informa modulação visual. BPF = número de pás × frequência de eixo e RPM = 60 × frequência de eixo apenas sob identificação independente e sem ambiguidade de alias ou harmônico. Nenhuma dessas grandezas demonstra vibração da carcaça.
- **Duas referências distintas.** Uma borda fixa do ambiente, não solidária ao objeto, com normal compatível, para deslocamento em px. Outra região homogênea para variação de intensidade, em níveis de cinza. Na falta de referência geométrica adequada, relatar movimento aparente e a limitação. Não subtrair intensidade de posição.
- **Regra temporal proposta.** Para a régua usar o primeiro intervalo de até 2 s sem oclusão após soltura e antes de outra intervenção. Para ventilador, após estabilização identificável da condição, ou para controle estável, usar até 2 s centrais do trecho estável. Igualar a duração útil dentro do par. Fixar índices [início,fim) e margens do filtro. Os 2 s se referem à região útil. Ler contexto adicional de ambos os lados quando viável, sem incorporar a mão ou a soltura. Se as margens exigirem encurtar o trecho, recalcular N e Δf para a nova região comum. Inspecionar decaimento e documentar cauda estática. Exigir cinco ciclos úteis para destaque quantitativo em G3. Se a janela impedir análise, registrar e separar uma janela alternativa como exploratória.

## 3 · Medição e controles

1. Converter para luminância consistente. Em faixa estreita, calcular perfil médio tangencial à borda, verificar polaridade, contraste, distância às margens e unicidade da transição. Usar centroide da derivada orientada com sinal consistente. Guardar posição, qualidade e falha por quadro. Não concatenar trechos separados por perdas.
2. Registrar deslocamento do alvo s e da referência b. Quando ambas captarem translação comum no mesmo eixo e escala, comparar s com s−b. Preservar as duas séries. Rotação de câmera, paralaxe e estabilização digital podem invalidar uma subtração simples.
3. Remover média, Hann periódica, FFT unilateral e PSD em px²/Hz ou px² por ciclo/quadro, conforme a base. Relatar N, T, passo espectral, Nyquist, três maiores máximos locais quando existirem e decisão de detecção. Avaliar controle, fundo e luminosidade separadamente. Nunca tomar o máximo do controle como detecção automática.
4. Escolher a banda em sinal original exploratório. Proposta para pico elegível f₀ e passo Δf do intervalo útil comum, usar platô [f₀−2Δf, f₀+2Δf] e transições de largura Δf de cada lado. Exigir suporte inteiro estritamente entre DC e Nyquist e examinar interferentes nessa faixa. Sem pico elegível, não procurar banda até produzir efeito. Usar demonstração sintética ou apenas resultado qualitativo identificado. Fixar banda por comparação e documentar eventuais diferenças entre cenas.
5. Processar o mesmo recorte original e controle com α = 0, 5, 10, parâmetros de escala iguais e a mesma reprodução. A banda escolhida a partir do sinal não fornece confirmação independente desse pico. Preservar as falhas de ganho alto na tabela. Não substituir o original por α=0 sem comprovar identidade.
6. Aplicar G5–G6. Mostrar trecho lado a lado, com ID, ganho, banda e indicação de câmera lenta, se houver. Comparar halos, dupla borda, cintilação, saturação e instabilidade. Marcar como inadequado o ganho que corromper o rastreamento.

## 4 · Métricas e incerteza

- Calcular RMS centrado e RMS na banda (raiz da soma da PSD unilateral na banda multiplicada por Δf), com mesma duração e normalização. Registrar energia no fundo e no controle. Para cada ganho, medir separadamente saída flutuante e, se disponível, vídeo recodificado. Ganho aparente = RMS na banda da saída / RMS na banda original, apenas se o original atende G3. Para controle em repouso, usar RMS absoluto. Divisão sem referência confiável fica indefinida.
- Fração fora da faixa = amostras de luminância < 0 ou > 1 antes da saturação / total no recorte útil. Especificar denominador. Guardar também fração no fundo. Revisar clipes com mesma escala espacial e temporal. Registrar avaliação humana como observação qualitativa.
- Repetir a estimativa deslocando a ROI dois pixels na direção tangencial e retirando os últimos 10% do intervalo, uma mudança por vez. Reportar mínimo e máximo, falhas e mudança de bin. Separar esse teste de sensibilidade dos erros sintéticos e da contribuição de tempo discutida no [diagnóstico](01_DIAGNOSTICO_TECNICO.md).
- Comparar 120 e 240 apenas se geometria, comprimento livre, excitação, duração útil e banda comum forem defensáveis. Mesmo objeto não implica tomadas pareadas. Para uma tomada por velocidade não há estimativa de repetibilidade por velocidade. Sem referência independente, evitar acurácia física, milímetros, aceleração, causalidade e intervalos de confiança fabricados.

## 5 · Registros mínimos futuros

| Produto privado em `outputs/<execução>/` | Campos mínimos |
|---|---|
| `inventario.csv` e `parametros.json` | ID, hash, condição e evidência, cadências e unidades, arquivo, corte, PTS, N, decisão, motivo, ambiente, revisão do código e comando |
| `<id>/rois.png` e `<id>/serie.csv` | ROI, orientação, quadro, tempo e base, alvo, fundo, diferença, intensidade, qualidade e flag |
| `<id>/espectro.csv` e figura | Frequência, unidade, PSD, ROI, janela, Δf, pico candidato, critério e interferentes |
| `comparacao.csv` e demonstração | ID, condição, intervalo, FPS, N, banda, níveis, α pedido e efetivo, RMS, ganho aparente, clipping, falhas, interpretação, caminhos e observação do aluno |

Quaisquer resultados publicáveis exigem revisão específica de privacidade. O conjunto bruto permanece local e fora dos artefatos de entrega.
