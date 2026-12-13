# 01 · Diagnóstico técnico e matemático

**Base auditada em 12/12/2026 · `814576a` · PDI/UFPB**
Há evidência reprodutível de que uma borda sintética oscilante pode ser medida no caso programado. A lacuna central é transformar essa prova de conceito em uma medição controlada em vídeo real e implementar a amplificação multiescala. Os resultados atuais e os parâmetros propostos estão separados abaixo.

## Nota de prontidão do projeto

Estimativa de engenharia sobre o trabalho existente **antes** dos oito documentos. Os pesos vêm do pedido do aluno. Não é nota oficial, cobertura de linhas, probabilidade de sucesso ou fração do prazo. Julgamento em passos de 5, com âncoras em 0 (sem trabalho identificável), 25 (base inicial), 50 (parcial com evidência), 75 (integrado, com lacunas) e 100 (escopo completo e verificado). Avalia-se o alcance da matemática implementada para a missão completa. Ausência demonstrável de uma etapa reduz prontidão. Desempenho de um algoritmo ainda inexistente fica sem avaliação. As [fontes A–F](02_MATRIZ_DE_REQUISITOS.md) permitem julgar as oito dimensões.

| Dimensão | Peso | Nota /100 | Contribuição | Evidência e motivo |
|---|---:|---:|---:|---|
| Atendimento aos requisitos do professor | 20% | 20 | 4,00 | R01 confirmado, início de R02, R06 e R07. Faltam R03–R05 e os produtos finais R08–R10. |
| Correção matemática | 15% | 35 | 5,25 | `synthetic.py:31–62` e `validation.py:16–65` sustentam a síntese, centroide e periodograma no caso limitado. Falta o núcleo matemático de EVM e a validação temporal real. |
| Implementação computacional | 15% | 35 | 5,25 | Três subcomandos funcionais, saídas estruturadas e proteção de pasta. Nenhum caminho de medição real, pirâmides, filtro temporal ou comparação. |
| Validação experimental | 15% | 15 | 2,25 | Dez candidatas disponíveis e par sintético controlado. Zero tomadas reais com controle identificado, estimativa e interpretação rastreáveis no repositório. |
| Qualidade e cobertura dos testes | 10% | 45 | 4,50 | Nove casos aprovados. Exercitam erros, integridade e um tom alinhado. Sem casos reais, perdas, polaridade, ganho ou rejeição espectral. Cobertura percentual de linhas não medida. |
| Reprodutibilidade | 10% | 65 | 6,50 | Semente, manifesto, comandos e réplica local consistente. Faixas de versões, configuração pytest herdada, diretórios fixos já ocupados e ausência de registro real limitam reprodução independente. |
| Qualidade das evidências e resultados | 10% | 30 | 3,00 | JSON, PNG, AVI e CSV sintéticos conferíveis. Faltam séries, espectros exportados, resultados reais, incertezas e demonstração. |
| Documentação | 5% | 50 | 2,50 | README, STATUS e protocolo úteis e honestos sobre a primeira etapa. Situação das gravações desatualizada, sem protocolo executado em dados reais, relatório ou defesa final. |
| **Total** | **100%** | | **33,25** | Soma de peso × nota. A precisão decimal decorre da soma. |

Ficam **não avaliados** a exatidão física, o ganho real, a confiabilidade por objeto e a nota que o professor daria. Uma repetição bem-sucedida no mesmo computador não comprova portabilidade.

## Auditoria da implementação

| Elemento | Estado | O que foi verificado e o que limita a conclusão |
|---|---|---|
| Vídeo e metadados | Implementado para inspeção básica | `video.py:30–77` libera captura, conta frames até falha e amostra início, meio reportado e fim. Um erro de leitura pode parecer fim normal. Sem PTS, mapa de edição ou validação de duplicatas. `N/fps_arquivo` é nominal. |
| Geração | Implementada para o caso descrito | `synthetic.py:45–72` integra um degrau ideal de 48 a 208 por pixel, com movimento em x, quantização, ruído comum e FFV1. Mesma semente torna o par comparável, mas não independente. A função limita amplitude a 12 px e exige frequência abaixo de Nyquist. |
| ROIs | Parcial | `video.py:80–110` busca máximo de gradiente x suavizado na faixa central do primeiro quadro. Basta resposta positiva, até ruído pode sugerir borda. O fundo menos texturizado ajuda a medir iluminação, mas pode ser inadequado para registrar deslocamento da câmera. |
| Subpixel | Parcial | `validation.py:16–34` calcula o perfil médio por coluna e diferenças assinadas g. Posição = Σ[(x+i+½)gᵢ]/Σgᵢ. A soma telescópica depende dos extremos. Borda invertida falha, duas bordas podem cancelar e contraste pequeno torna a divisão instável. Não há rastreamento geral em y ou oblíquo. |
| Análise espectral e FFT | Parcial | `validation.py:37–65` usa o FPS conhecido do gerador, mínimo de dois ciclos e `periodogram(...,window="hann")`. Remove constante e produz PSD unilateral por padrão para dados reais. Só busca o máximo fora de DC no alvo. Sem critério de ausência de pico ou comparação espectral com fundo e controle. |
| Controle e ruído | Parcial | O mesmo recorte de borda do alvo é usado no controle. `std(ddof=0)` equivale ao RMS após centrar, não à amplitude de pico. Aprovado se erro ≤ Δf/2 + 10⁻⁹ Hz e RMS do controle < ⅓ do alvo. Isso valida aquele ensaio. O código não mede a ROI de fundo sugerida. |
| Pirâmides, reconstrução, filtragem por pixel, EVM | Ausentes | Nenhuma rotina espacial multiescala ou transformada inversa temporal. O filtro gaussiano de 5×5 prepara o Sobel. O periodograma reduz a informação à potência e não reconstrói sinal filtrado. |
| Comparação de ganhos, incerteza, gráficos reais e vídeo final | Ausentes | `validation.py:80–94` só exporta resumo sintético e manifesto. A dependência Matplotlib declarada não gera figuras no fluxo existente. |

## Matemática para as próximas fases

### 1. Referência principal e limites do modelo

Wu, H.-Y., Rubinstein, M., Shih, E., Guttag, J., Durand, F. e Freeman, W. T. (2012). *Eulerian Video Magnification for Revealing Subtle Changes in the World*. ACM Transactions on Graphics 31(4). [DOI](https://doi.org/10.1145/2185520.2185561) · [artigo dos autores, ``2–4, Eq. 14 e Fig. 9](https://people.csail.mit.edu/mrub/papers/vidmag.pdf#page=4) · [registro MIT](https://dspace.mit.edu/entities/publication/7b417c4a-5a6b-42c5-9dd0-078dca8db4bd).

**Método original.** Adotando sinal positivo para deslocamento à direita, I(x,t)=f(x−δ(t))≈f(x)−δ(t)f′(x). O passa-banda temporal isola B≈−δ_banda f′. A soma I+αB equivale, em primeira ordem, a δ+αδ_banda. Para movimento inteiramente na banda, resposta unitária e ganho uniforme, o fator nominal é 1+α. Sob atenuação por escala e filtro real, o ganho aparente precisa ser medido. O rastreamento de borda é uma etapa de avaliação criada para este projeto. O processamento Euleriano ocorre em coordenadas espaciais fixas.

A Eq. 14 sugere (1+α)·|δ| < λ/8 para uma componente de comprimento de onda espacial λ no regime de pequenos deslocamentos. Usar δ e λ no mesmo sistema de pixels. Para o exemplo **sintético** de 0,7 px de pico e α=10, a desigualdade pediria λ > 61,6 px. Uma borda contém várias escalas. Amplificar tudo igualmente pode criar halos. A relação orienta a escolha das escalas e não certifica fidelidade.

### 2. Escolhas do projeto

- **Espaço.** G₀ é a luminância normalizada em ponto flutuante. Gₖ₊₁ = reduzir(Gₖ) com suavização. Lₖ = Gₖ − expandir(Gₖ₊₁, tamanho de Gₖ). Guardar G_K residual. Reconstruir de K−1 a zero por expandir e somar Lₖ. Conservar sinais negativos e tamanhos ímpares. [Pirâmides do OpenCV](https://docs.opencv.org/4.x/dc/dff/tutorial_py_pyramids.html).
- **Tempo.** Para cada Lₖ de forma (tempo, altura, largura), filtrar por `irfft(H·rfft(Lₖ,axis=0), n=M,axis=0)` com M igual ao comprimento estendido. Usar o mesmo H real nas escalas ativas, transições suaves, extensão refletida, retirada das margens e avaliação da região útil. Fixar 0 < f₁ < f₂ < fₛ/2. Conservar a fase dos coeficientes. A FFT por pixel é a escolha do tema. Wu et al. também discutem DCT e IIR.
- **Ganho.** Reconstruir com L′ₖ = Lₖ + αₖBₖ. Não amplificar o residual. Documentar atenuação ou exclusão dos níveis finos, domínio de luminância e área recortada. Medir valores fora de [0,1] antes do recorte e verificar α=0 antes do codec.
- **Medição no original.** Em amostragem uniforme, T=N/fₛ, Δf=fₛ/N e Nyquist=fₛ/2. Entre o primeiro e o último instante há (N−1)/fₛ. Para 120 e 240 FPS nominais os limites teóricos são 60 e 120 Hz. Para o mesmo T, dobrar FPS não reduz Δf. Tom acima do limite pode dobrar para |((f+fₛ/2) mod fₛ)−fₛ/2|. Exemplo teórico de 80 Hz a 120 FPS aparece em 40 Hz.
- **Espectro.** Remover a média, aplicar Hann periódica w[n]=½−½cos(2πn/N), então transformar. Para tom isolado centrado no bin, amplitude unilateral de pico ≈ 2|X[k]|/Σw em px, sem dobrar DC ou Nyquist par. Para PSD usar |X[k]|²/(fₛΣw²) e o mesmo tratamento unilateral, em px²/Hz. A janela reduz vazamento e alarga o lóbulo principal. O preenchimento com zeros só refina a malha. A Hann da estimativa escalar não deve modular indiscriminadamente o vídeo reconstruído. [Periodograma SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html) e [análise espectral](https://docs.scipy.org/doc/scipy/tutorial/signal.html).
- **Incerteza.** Meio bin é tolerância de um teste sob hipóteses explícitas. Para f=νfₛ, erro de escala relativo em fₛ se propaga diretamente a f. Sem limite conhecido do relógio, essa parcela fica indeterminada. Informar separadamente erros sintéticos, dispersão entre tomadas comparáveis e sensibilidade a intervalo e ROI. Ver [protocolo](05_PROTOCOLO_EXPERIMENTAL.md).

**Fora do caminho crítico.** Welch, espectrogramas, interpolação do pico, métodos de fase, aceleração, calibração em mm e processamento integral em alta resolução não são necessários para demonstrar a abordagem escolhida.
