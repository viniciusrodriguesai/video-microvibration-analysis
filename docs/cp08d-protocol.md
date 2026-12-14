# CP08D · Plano de investigação e implementação

14/12/2026, Brasília. Revisão simulada por IA. Base local
`cb4e2251dbe92102b067d25c40baff165e388501`. Análise pós-coleta, com
conhecimento de CP01 a CP08C. Congelamento por família antes do ensaio.
A execução segue o pedido 08D, os documentos [05](../planejamento_pdi/05_PROTOCOLO_EXPERIMENTAL.md),
[06](../planejamento_pdi/06_CRITERIOS_DE_APROVACAO.md), [08](../planejamento_pdi/08_PORTOES_DE_QUALIDADE.md),
[10](../planejamento_pdi/10_PROTOCOLO_DE_REGRESSAO.md), [12](../planejamento_pdi/12_CONTRATOS_MATEMATICOS.md),
[14](../planejamento_pdi/14_ESTRATEGIA_DE_MEMORIA.md) e os
[contratos CP02](contratos_cp02.md). A pergunta é se ao menos um par sustenta
medição no original e comparação 0/5/10, e quais limitações persistem depois
de testar explicações concorrentes.

## Ordem e limites

- [ ] A e B. [Auditar os dez originais](evidencias/fortaleza_08d/tempo/protocolo.md)
  e procurar registros contemporâneos do aparelho e da geometria. Rejeitar
  calibração circular. Separar tempo do arquivo e tempo físico.
- [ ] B e C. [Desafiar a medição](evidencias/fortaleza_08d/imagem/protocolo.md)
  e investigar a escala espacial. Conservar os originais, C2 e as exclusões.
- [ ] D. [Comparar sinais e interferentes](evidencias/fortaleza_08d/sinais/protocolo.md).
  Preservar o bin C3. Recortes de uma tomada são dependentes.
- [ ] E e G. Medir as respostas analíticas, a extensão do filtro e a estabilidade
  em sintéticos em `evidencias/fortaleza_08d/matematica/`. Não ajustar parâmetros
  aos resultados. Publicar a matriz inteira, inclusive contrastes reprovados.
- [ ] F. Aplicar a regra condicional abaixo antes de amplificar no real.
- [ ] H. Corrigir somente falhas reproduzidas. Comparar resultados com a base.
- [ ] I e J. Revisar por especialistas simulados, reconciliar divergências e
  aplicar [a rubrica original](../planejamento_pdi/01_DIAGNOSTICO_TECNICO.md).
  Confrontar R01–R14 e T00–T09 com as tabelas. Sem pontos por contagem.

Windows x64, CPython 3.11, [versões fixas](../requirements-win311.lock).
Para os ensaios de imagem, pirâmide Laplaciana, OpenCV e SciPy, 1 thread de
cálculo por biblioteca quando possível. Preservar 512 MiB livres, pico por
processo até o menor entre 768 MiB e 45% da disponibilidade inicial. Evitar
concorrência pesada. Interromper o ramo em caso de evidência corrompida,
estouro ou divergência numérica. Repetir só por falha técnica documentada,
sempre em pasta nova. Originais apenas para leitura. Registros locais em
`outputs/fortaleza_08d/`, sem enviar dados privados, publicar ou alterar
o relatório.

## E1 · Impulso e periodicidade

Hipótese. Para o H de CP06, o erro de fronteira é compatível com a troca de
contexto real por continuação mesmo com aritmética exata. Avaliar a série de
Fourier analítica do cosseno elevado (centro 20, largura equivalente 6,
transição 2, taxa 240), conferir por integração independente e dobrar as
caudas nos períodos 888, 1056, 1440 e 1920. Comparar a impulso pela FFT de
produção. Raio de truncamento de 65536 para o oráculo. Exigir máximo
absoluto ≤10⁻⁸. Estimar energia e soma absoluta além de 48, 96, 120, 240 e
480 amostras. Medir a discrepância de H dos FIR truncados nesses raios em
grade de 16384. Reportar DC e 20/40, fase em 20 e maior desvio. Truncamento
é diagnóstico. Não substituir o filtro, ainda que alguns tons passem T06.

## E2 · Contexto verdadeiro e continuação

Hipótese. Reservar um e dois segundos reais em cada lado pode estabilizar
o mesmo filtro em exemplos com decaimento e ruído. Refletir mais amostras
sintéticas não equivale a observar as guardas. Usar 1200 quadros sintéticos
a 240/s, miolo [480,720), textura de CP04 de 29×41 com λ=32 px, média 0,5,
contraste senoidal 0,3 e deslocamento em x. Comparar no mesmo miolo

| Ensaio | Guardas curtas | Longas | Extensão por lado |
|---|---|---|---|
| Legado | 120/48 | 240/96 | reflexão 324 e 240, ambas FFT 1056 |
| Controle de continuação | 120/48 | 240/96 | repetir o último ou primeiro valor 324 e 240, diagnóstico |
| Prospectivo primário | 240/240 | 480/480 | reflexão 360 e 360, FFT 1440 e 1920 |

A origem do tempo é o primeiro dos 1200 quadros. Usar seno de pico inicial
0,2 px com fase 0 a 20 Hz, tons de 18,25 e 21,75 com fase π/4, tom de 20
com envelope exp(−0,55t) e fase π/4, tom de 20 com ruído, controle estático
e estático com ruído. Ruído gaussiano independente σ=0,4/255, semente 97
no alvo e 101 no controle. Aplicar C4–C6, pesos (0, 0,5), α=1, mesma banda,
descartar 12 px por lado. Usar a correção por subtração float32. Computar
normas em float64 e erros locais no início, meio e fim. T08 exige ≤1% em
cada contraste mensurável. Se RMS longo ≤10⁻⁵, testar só máximo absoluto
≤10⁻⁵ sem razão. A hipótese primária exige todos os mensuráveis e o teste
absoluto dos demais, com alvo e controle mensuráveis para teste relativo.
Encerrar após a matriz. A configuração prospectiva não reabre CP06/08C,
não valida campo nem autoriza atravessar uma intervenção.

## G · Referências independentes

- C1–C3. Usar os controles de tempo, imagem e sinais. Verificar propagação
  de incerteza por derivadas e explicitar parâmetros sem identificação.
- C4. Construir D e U por matrizes binomiais separáveis em float64 sem
  OpenCV. Testar impulso, rampa e ruído uniforme semente 31, formas 37×49
  e 38×50, dois níveis, interior protegido, todas as fases módulo 4.
  Comparar a saída ponderada (0, 0,5) com OpenCV e verificar reconstrução
  inclusive nas bordas. T05 ≤10⁻⁵. Comparar margem 12 com contexto maior
  de mesma fase e um deslocamento deliberado de um pixel. A segunda
  diferença mede a dependência da grade decimada.
- C5–C6. E1 e E2 mais teste independente da componente temporal de uma
  senoide espacial transladada. Comparar a projeção harmônica com a
  solução por Bessel para λ=32 px e picos 0, 0,05, 0,2, 0,35 e 1 px,
  ganhos adicionais 0, 5, 10, ciclo com 240 pontos e 32 fases espaciais,
  tolerância absoluta 10⁻¹⁰ na componente. Relatar o erro da imagem frente
  à translação ideal e a orientação de Taylor sem convertê-la em garantia.
  Não avaliar um ganho por divisão no caso nulo.

## F · Parada antes de campo

Só prosseguir com par íntegro, grade e suporte C1 válidos, séries completas,
geometria comprovada, piso transferível, separação estrita >3×, estabilidade,
controle dos confundidores e regime linear em todo o suporte. Exigir
validação sintética da configuração e T08 no mesmo miolo de ambos. Sem isso,
parar antes da EVM de campo. Manter CP06 e CP08C como resultados anteriores.
Se elegível, fixar o par conforme 05, conservar a configuração de cada
comparação e executar T09 com 0, 5, 10, controle e alvo, confrontando
ganho condicionado, RMS, ruído e SNR, rastreio, clipping na borda e total,
halos, fase, sensibilidade e releitura FFV1. Sem frequência física onde
a proveniência não a sustentar.

## H · Robustez e regressão

Testar a hipótese de que conversões NumPy descartam lacunas ou componentes
imaginárias e permitem resultados inválidos. Ensaiar PTS mascarados,
normal/origem/compensação com coordenada inválida e sinais com energia
não representável, contra controles finitos válidos. Em `tests/test_cp08d.py`
exigir recusa explícita dos inválidos, sem alterar tolerâncias de C1–C3.
Registrar falhas antes das correções mínimas em `src`. Reexecutar casos,
suíte e CLI T00 em pasta nova. Instalar o lock em ambiente isolado, testar
dependências, executar cópia limpa local e comparar com a CI de 63a3894.
Registrar limites de reprodução privada. Identificar commits por etapa,
sem push. Preservar verificações negativas e revisar alterações e privacidade
antes de fechar.
