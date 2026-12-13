# 12 · Contratos matemáticos para aprovação

**00A · 12/12/2026.** Estes contratos especificam o que testar antes de aceitar algoritmos. Complementam a [dedução do diagnóstico](01_DIAGNOSTICO_TECNICO.md) e os [casos G2–G5](06_CRITERIOS_DE_APROVACAO.md). Os limites adicionais são escolhas de engenharia pós-coleta. Nenhum novo algoritmo foi validado.

## C1 · Tempo e unidade

Entrada com N quadros em ordem de apresentação, índices a partir de zero, PTS inteiros e escala do arquivo. Para os MOV candidatos, tᵢ = (PTSᵢ−PTS₀)/2400 s de arquivo. Calcular h=(tₙ₋₁−t₀)/(N−1), fₛ=1/h, εₜ=máx|tᵢ−t₀−ih|. A malha pelos extremos é verificável e sensível a erro nas pontas. Refazer o cálculo no trecho efetivamente usado, inclusive suas margens. PTS repetidos, lacunas, alteração de velocidade ou correspondência quadro/tempo incerta impedem aceitação automática.

1. **Só ordem demonstrada.** fₛ=1 amostra/quadro, frequência em ciclos/quadro. Nenhuma conversão implícita.
2. **Relógio do arquivo documentado.** Usar Hz de arquivo explicitamente identificados para a análise computacional, se 2π f_máx εₜ ≤ 0,1 rad em todo o suporte do filtro, incluídas transições, e sem alerta de integridade. Para o espectro quantitativo restringir também a faixa interpretada. Acima do limite, reduzir a faixa justificada ou obter um trecho íntegro. Reamostragem só após teste específico de viés.
3. **Tempo de aquisição sustentado.** Converter para Hz da cena se a procedência demonstrar o mapeamento da captura aos quadros usados. Se t_captura=a·t_arquivo+b, com a positivo conhecido, f_captura=f_arquivo/a. Taxa nominal e USB reforçam a procedência. Ainda é preciso excluir edição e conversão com alteração de tempos. Mesmo com tempo válido, frequência dominante continua sendo estimativa.

O limite de 0,1 rad, cerca de 5,7°, restringe a discrepância de fase de um tom na substituição por malha uniforme. Não limita erro de relógio da câmera frente ao tempo real. Nyquist é fₛ/2. Um pico abaixo desse limite também pode ser alias. Não inferir fundamental sem examinar concorrentes, harmônicos e interferências.

## C2 · Deslocamento, borda e referência

Quadro orientado, x à direita, y para baixo, ROI (x,y,w,h), índices de matriz [y,x]. Posição ao longo da normal unitária **n** em px originais. Uma borda horizontal informa dy e uma vertical informa dx. Projeção tangencial não observável em uma reta sem textura. Para oblíqua, amostrar perfis na normal com interpolação validada ou devolver orientação não suportada.

Usar uma única transição. No perfil médio p(j), definir gⱼ=s[p(j+1)−p(j)] com s=±1 fixado pela polaridade original. Centroide c=Σ(j+½)gⱼ/Σgⱼ mais origem na normal. Manter polaridade e eixo separados. A inversão de contraste não deve inverter o deslocamento. Se o recorte se mover, somar a origem correspondente a cada quadro. Um perfil contendo as duas faces da régua pode ter Σg próximo de zero. Rejeitar baixo contraste, segunda transição concorrente, inversão inesperada, oclusão e saída da janela. Para G3, limiares operacionais precisam passar pelos negativos T02 de [10](10_PROTOCOLO_DE_REGRESSAO.md).

Definir d=c−média(c) no trecho válido, RMS=√média(d²). Guardar alvo, fundo e diferença com a mesma orientação e escala. Só subtrair referências compatíveis com translação comum. Para seno estacionário em ciclos inteiros, amplitude de pico A, pico a pico 2A e RMS A/√2. Para oscilação amortecida, relatar janela e RMS, sem assumir essa conversão. Intensidade, px e mm não são intercambiáveis.

## C3 · Contrato espectral de medição

Para sinal real centrado d e N útil, wⱼ=(1−cos(2πj/N))/2, X=rFFT(wd,N), fₖ=k fₛ/N. A [Hann periódica](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.windows.hann.html) corresponde a `sym=False`. Definir cₖ=1 em DC e em N/2 somente quando N par, 2 nos demais bins positivos.

- Amplitude unilateral Aₖ=cₖ|Xₖ|/Σw, em px para tom isolado centrado em bin interior. PSD Pₖ=cₖ|Xₖ|²/(fₛΣw²), em px²/Hz se o tempo for em segundos. Validar ΣPₖΔf=Σ(wd)²/Σw².
- Δf=fₛ/N=1/T com T=N/fₛ. O intervalo entre extremos é (N−1)/fₛ. Hann alarga o lóbulo principal. Para tom isolado, os primeiros zeros ficam aproximadamente a ±2 bins. Δf não é capacidade garantida de separar dois tons, nem intervalo de confiança.
- Não confundir N útil, tamanho do filtro estendido M e comprimento da FFT com zeros adicionais. Zeros adicionais refinam a grade de exibição. O RMS integrado em banda é ponderado pela janela. Comparar os mesmos índices, janela e duração.
- Calcular no original sem escolher previamente uma banda a partir do vídeo amplificado. Para série nula ou evidência insuficiente devolver “sem detecção” ou “inconclusivo”. Pico isolado não comprova vibração da carcaça.

**Referência calculável à mão.** N=240, fₛ=120, seno de 5 Hz e 0,7 px, k=10, Δf=0,5 Hz. Σw=120, Σw²=90, |X₁₀|=42, A₁₀=0,7, P₁₀≈0,326667 px²/Hz e potência integrada de 0,245 px². Caso analítico ideal, sem compressão ou erro de rastreamento.

## C4 · Pirâmide e reconstrução

G₀ com luminância normalizada, em ponto flutuante e sem saturação intermediária. Gₗ₊₁=D(Gₗ), Lₗ=Gₗ−U(Gₗ₊₁,shape(Gₗ)). D suaviza e reduz por dois, U expande para o tamanho exato do pai. Guardar níveis assinados, tamanhos, regra de borda e G_K. Reconstruir R_K=G_K, Rₗ=Lₗ+U(Rₗ₊₁). Com os mesmos operadores, a soma cancela a subtração nível por nível. Testar também se a decomposição é efetiva, pois uma implementação que só devolve a entrada poderia passar por uma identidade trivial.

## C5 · Filtro por pixel e por escala

Pilha Lₗ com forma (M,Hₗ,Wₗ), dimensão temporal 0. Bₗ=irFFT(H·rFFT(Lₗ, eixo 0), n=M, eixo 0), multiplicando H somente na frequência temporal. Preservar fase complexa. Passar [comprimento explícito à inversa](https://docs.scipy.org/doc/scipy/reference/generated/scipy.fft.irfft.html) inclusive para M ímpar. Proposta de H real, par na extensão bilateral, unitário no platô [f₁,f₂], zero fora de [f₁−b,f₂+b], transições de meio cosseno de largura b. Exigir 0 < f₁−b < f₁ < f₂ < f₂+b < fₛ/2. Na subida usar (1−cos πu)/2 com u de 0 a 1, na descida seu complemento. A malha precisa conter bins no platô e resolver as transições. Medir resposta e margens conforme [14](14_ESTRATEGIA_DE_MEMORIA.md).

A Hann de C3 não deve modular a reconstrução temporal. O tema adotou FFT por pixel. O trabalho original também discute filtros ideais por DCT e alternativas IIR. Alterar o método efetivo exige nova validação.

## C6 · Amplificação Euleriana linear

[Wu et al. (2012), ``2–4, Eqs. 1–8 e 14](https://people.csail.mit.edu/mrub/papers/vidmag.pdf#page=4) · [registro MIT](https://dspace.mit.edu/entities/publication/7b417c4a-5a6b-42c5-9dd0-078dca8db4bd).

O artigo usa f(x+δ). Aqui d positivo desloca a imagem para a direita ou para baixo, então δ=−d. Com luminância local aproximadamente conservada e movimento pequeno, I≈f−∇f·d. O passa-banda extrai B≈−∇f·d_banda e a soma I+αB representa aproximadamente d+αd_banda. O termo de segunda ordem depende da curvatura espacial e cresce com o quadrado do deslocamento ampliado. Cintilação pode ser amplificada mesmo sem movimento.

Na implementação proposta, L′ₗ=Lₗ+αₗBₗ, αₗ=α·aₗ com 0≤aₗ≤1, residual preservado. Para tom de frequência ν, o fator por escala é 1+αₗH(ν). O fator 1+α só vale no regime linear em banda com ganho uniforme. Em α=0, 5, 10 os fatores ideais seriam 1, 6, 11. Ganho aparente medido é razão de RMS em banda saída/entrada, indefinida quando a entrada não supera o critério G3. Não dividir pelo controle em repouso.

**Regra de segurança para a interpretação.** Para uma componente espacial senoidal, (1+αₗ)·máx|d| < λₗ/8 é a orientação da Eq. 14, com ambas as grandezas em px na mesma escala. Usar limite conservador de excursão em todo o contexto usado pelo filtro. Para λ=32 px e d=0,2 px, o caso α=10 dá 2,2 < 4 px. Para λ=32 e α=10 o limite de entrada é aproximadamente 0,364 px. Uma borda contém várias frequências espaciais e não possui um único λ. Não igualar λ à largura da ROI nem atribuir automaticamente um comprimento a cada nível. Justificar níveis com resposta a texturas sintéticas e atenuar ou excluir escalas finas. Medir clipping antes da quantização. Este critério não certifica exatidão.

**Consequência da inspeção.** As primeiras excursões da régua são visíveis sem EVM. Usar o trecho de maior amplitude só para a medição original se houver rastreio válido. Para a EVM procurar um trecho posterior de pequeno movimento ainda detectável, validando também as margens. Se não houver interseção entre detectabilidade e linearidade, manter a demonstração real qualitativa e a verificação quantitativa no sintético. Registrar separadamente os dois intervalos.
