# CP08 · Base científica para o relatório e a apresentação

**Pergunta.** Quanto do ganho programado se observa no deslocamento aparente e onde a interpretação deixa de ser defensável?

**Resumo.** A amplificação Euleriana linear recuperou um movimento periódico conhecido com ganho aparente de 10,181× para um total ideal de 11× no ensaio nominal de 20 Hz. O ruído em banda também cresceu. Com excursão maior, a imagem se deformou mesmo antes de saturar. O reaproveitamento dos níveis filtrados reduziu em 53,9% a mediana de tempo no benchmark sintético. As dez gravações permitem discutir rastreio, contexto temporal e explicações concorrentes. Permanecem inconclusivas para medição física e validação da amplificação real.

**Objetivos.** Implementar a cadeia espacial e temporal de Wu et al., medir o deslocamento nos originais, comparar ganhos com verdade conhecida e controles, caracterizar falhas e verificar se a otimização conserva os pixels. A contribuição própria é a avaliação quantitativa e computacional do projeto. Não há demonstração de novidade científica.

[Resultados, gráficos e matriz de conclusões](resultados.md) · [Parecer, requisitos e reprodução](../../cp08.md)

## Método executado e equações

1. **Mensuração independente da EVM.** Nas janelas reais seladas do CP01, a análise usa os PTS do arquivo e o critério de fase $2\pi f\max|\epsilon_t|\leq0{,}1$ rad. Uma falha de cadência ou amostra inválida impede a FFT daquela série. Em uma borda, o perfil médio ao longo da tangente é orientado pelo contraste e normalizado pelos patamares. Com $q_0=0$, $q_{m-1}=1$ e valores limitados a $[0,1]$, a coordenada local é $u=\sum_{j=0}^{m-2}(j+1/2)(q_{j+1}-q_j)$. A projeção da origem e o centro da grade situam a medida na normal em px. O [estimador C2](../../../src/measurement.py) testa contraste, margem, orientação e transições concorrentes. Não mede a componente tangencial. A geometria real não justificou subtrair o fundo.
2. **Espectro de medição.** Para posição centrada $d$, Hann periódica $w$ e $X=\mathrm{rFFT}(wd)$, usar $\Delta f=f_s/N$, $A_k=c_k|X_k|/\sum w$ e $P_k=c_k|X_k|^2/(f_s\sum w^2)$. O fator vale 2, salvo DC e Nyquist de N par, onde vale 1. Amplitude de pico em px para tom isolado no bin, densidade em px²/Hz e $R_k=\sqrt{\Delta f\sum_{j=k-2}^{k+2}P_j}$ em px RMS. A potência integrada corresponde à média quadrática ponderada por $w^2$. O RMS temporal tem pesos uniformes. O [C3](../../contratos_cp02.md) busca máximo local com pelo menos cinco ciclos e vizinhança inteira na faixa até 30 Hz de arquivo. Passo de bin não é intervalo de confiança. A interpolação foi avaliada no sintético.
3. **Decomposição.** Para luminância normalizada $G_0=I$, $G_{l+1}=D(G_l)$ com suavização separável $[1,4,6,4,1]/16$ por eixo e decimação por dois. $L_l=G_l-U(G_{l+1})$ guarda detalhes assinados. A expansão usa o tamanho exato do pai, inclusive ímpar, com fronteira espacial `REFLECT_101`. A síntese $G_l=L_l+U(G_{l+1})$ parte do residual gaussiano. [Código](../../../src/pyramid.py) e [ensaios](../../../tests/test_pyramid.py).
4. **Amplificação.** Para $I(x,t)=f(x-d(t))\approx f(x)-\nabla f(x)\cdot d(t)$, a perturbação filtrada por pixel é $B_l=\mathrm{irFFT}(H\,\mathrm{rFFT}_t(L_l))$. A [máscara real](../../../src/temporal.py) tem platô unitário e transições de meio cosseno. A inversa preserva o comprimento. Os lotes dividem o espaço e mantêm toda a série. A Hann pertence à medição. Na EVM a DFT supõe contexto periódico, opcionalmente estendido por reflexão antes do corte. A extensão não cria observações.
5. **Síntese e ganho.** Com peso $a_l$, o adicional é $\alpha_l=\alpha a_l$. A [implementação](../../../src/evm.py) soma à entrada a síntese dos detalhes $\alpha_l B_l$ com residual de correção zero. Isso preserva o residual original. Para um tom, o ideal por nível é $1+\alpha_l H(f)$. O total $1+\alpha$ é a referência em banda com pesos unitários nos detalhes. O ganho efetivo é a razão entre RMS aparentes de saída e entrada na mesma banda. Nos ensaios de textura, a posição vem de $-\lambda\,\mathrm{unwrap}(\arg C)/(2\pi)$, com $C$ o coeficiente espacial do cosseno conhecido. O piso de entrada é 0,01 px RMS. Sem movimento imposto nos controles, não se atribui ganho.
6. **Domínio.** A Eq. 14 de Wu orienta $(1+\alpha_l)\max_t|d(t)|<\lambda/8$ por componente espacial. A verificação usa todo o contexto. Uma borda mistura escalas. Um nível não determina sozinho $\lambda$. Medir também erro da trajetória, RMSE de luminância contra translação ideal e fração fora de $[0,1]$ antes da saturação. O projeto adapta o método linear com cinza, máscara FFT e pesos explícitos. Não reproduz automaticamente a curva de atenuação por comprimento de onda da Fig. 6. A fase espacial aqui serve à medição sintética.

## Estruturas sugeridas

**Relatório em seis partes** conforme [R08](../../../planejamento_pdi/02_MATRIZ_DE_REQUISITOS.md), com referências ao fim.

| Parte | Material a desenvolver |
|---|---|
| Introdução | Tema 1, pergunta, objetivos e distinção entre visualizar e medir. |
| Fundamentação | Aproximação de Taylor, pirâmides, FFT temporal, C2/C3 e limite de Wu. |
| Material e métodos | Python, bibliotecas, dez tomadas, critérios internos, sintéticos separados, controles e benchmark. |
| Resultados | [Tabelas e figuras](resultados.md), erros, perdas e resultados negativos. |
| Discussão | Escalas, ruído, fronteiras, causas concorrentes, dependência entre janelas e protocolo futuro 07A. |
| Conclusão | Contribuição individual, domínio validado, questões em aberto e melhorias. |

**Apresentação individual assíncrona sugerida de 9 min 30 s**, com 30 s de margem.

| Tempo | Foco e recurso |
|---|---|
| 0:00–0:45 | Problema e pergunta. |
| 0:45–2:15 | Implementação, ferramentas e uma equação de ganho. |
| 2:15–3:15 | Borda de 5 Hz, textura de 5 Hz e ensaio ampliado de 20 Hz. |
| 3:15–5:15 | Figura 1 e comparação sintética local de α = 0, 5 e 10. Identificar reprodução a 1/8 da velocidade. |
| 5:15–6:15 | Escala, estresse de 1 px e clipping. |
| 6:15–7:45 | Figura 2, régua e ventilador. Explicar os dois vetos. |
| 7:45–8:40 | Reutilização da FFT, tempo mediano e igualdade dos pixels. |
| 8:40–9:30 | Contribuição própria, limitações e melhorias futuras. |

## Referências conferidas

- Wu, H.-Y., Rubinstein, M., Shih, E., Guttag, J., Durand, F. e Freeman, W. (2012). [Eulerian Video Magnification for Revealing Subtle Changes in the World](https://people.csail.mit.edu/mrub/papers/vidmag.pdf). ACM Transactions on Graphics, 31(4). Modelo linear, Eq. 14 e Fig. 6.
- [OpenCV, Image Filtering](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html). Operações `pyrDown` e `pyrUp`. [SciPy, periodogram](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html). Unidades, espectro unilateral e normalização. Versões executadas no [CP08](../../cp08.md).
- Apoio à revisão simulada com IA, sem valor de validação independente da EVM. Kassis, T., Agarwal, V., He, Y., Patel, D. e Brueckner, A. M. (2026). [Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents](https://arxiv.org/abs/2609.00065), arXiv:2609.00065, v2.
