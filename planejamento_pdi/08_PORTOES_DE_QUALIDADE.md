# 08 · Portões de qualidade do Projeto Fortaleza

**Parecer de 12/12/2026 · 00A · APROVADO COM RESSALVAS para planejamento.** A revisão técnica permite submeter a fundação à decisão do aluno. Não libera implementação, interpretação física ou publicação. Os oito documentos de 00 permanecem válidos como registro histórico. Usar os adendos 08–14 para os pontos refinados nesta revisão.

## Regra de decisão

- **APROVADO** — todas as provas exigidas para aquele escopo existem e passaram.
- **APROVADO COM RESSALVAS** — nenhuma falha crítica no uso delimitado. Registrar restrição, responsável, ação e prazo. Só pode alimentar dependências que não usem a parte pendente.
- **REPROVADO** — requisito crítico violado ou teste obrigatório falhou. Interromper o ramo e corrigir. Nenhuma média compensa o veto.
- **SEM EVIDÊNCIAS** — prova necessária ausente ou teste não executado. Bloquear o uso dependente até verificação. Uma recusa correta de medição pode aprovar a triagem e deixar sem evidências a frequência física.

## Dez verificações para cada fase futura

| Ordem | Verificação | Registro mínimo |
|---|---|---|
| 1 | Contratos e requisitos | Escopo R/C, versão, entradas, unidades, tolerâncias congeladas e dependências liberadas |
| 2 | Implementação | Mudança mínima, arquivos afetados, comando e versão |
| 3 | Testes específicos | T aplicáveis com valores esperados e observados |
| 4 | Regressão | T00 e suíte completa, logs e código de saída |
| 5 | Revisão matemática | Equações e dimensões confrontadas com um caso independente |
| 6 | Revisão adversarial | Uma tentativa documentada de produzir falso positivo, erro silencioso ou perda de dados |
| 7 | Correção de falhas | Causa, correção e teste protetor, ou ausência documentada de falhas |
| 8 | Revalidação | Repetir ensaio e regressão em destino inédito sobre versão final |
| 9 | Evidências de aprovação | Resultado por escopo, artefatos, ressalvas e revisão humana disponível |
| 10 | Checkpoint estável | ID, referência recuperável e limites de promoção conforme [11](11_CHECKPOINTS_E_ESTABILIDADE.md) |

Se uma fase não mudar código, documentar o produto equivalente e verificar seu conteúdo. Não simular aprovação de testes não executados.

## Estado inicial por portão

Os G mantêm o sentido de [06](06_CRITERIOS_DE_APROVACAO.md). Os testes T são detalhados em [10](10_PROTOCOLO_DE_REGRESSAO.md).

| Portão e dependência | Parecer técnico em 00A | Escopo liberável ou bloqueio |
|---|---|---|
| G0 · requisitos e integridade | APROVADO COM RESSALVAS | Tema e integridade conferidos. O aluno decide sobre o Prompt 01. Logística dos anexos aberta até G7. |
| G1 · inventário, após G0 | APROVADO COM RESSALVAS | Manifesto, PTS e inspeção visual permitem planejar pares. Falta T01 no leitor do projeto, validar ROIs e esclarecer condições. |
| G1 · Hz da cena | SEM EVIDÊNCIAS | Falta comprovação suficiente da relação temporal no trecho de interesse. Manter unidade de arquivo ou ciclos/quadro conforme C1. |
| G1 · usar 7269 inteiro como controle estático | REPROVADO | Contato e flexão observados. Excluir esta possibilidade sem bloquear as dez candidatas. |
| G2 · sintético legado | APROVADO | Somente casos executados em 00 no commit inalterado. |
| G2 · orientações e negativos ampliados | SEM EVIDÊNCIAS | T02–T04 pendentes. O estimador atual não sustenta medição em y. |
| G3 · medição real, após G1 e G2 ampliado | SEM EVIDÊNCIAS | Sem série original aprovada, estabilidade do fundo, controle ou detecção. |
| G4 · pirâmide e filtro, após G0 e contratos | SEM EVIDÊNCIAS | T05–T06 pendentes. Pode ser desenvolvido em sintéticos quando autorizado, sem consumir um G3 inválido. |
| G5 · EVM sintética, após G4 e referência conhecida | SEM EVIDÊNCIAS | Faltam identidade, ganho, estabilidade de fronteira e orçamento medido T07–T08. |
| G6 · comparação, após G3 e G5 | SEM EVIDÊNCIAS | Falta par real elegível com os três ganhos e T09. |
| G7 · pacote, após evidências e registro das lacunas | SEM EVIDÊNCIAS | Pode documentar resultado negativo, sem declarar aprovação de G6. |
| G8 · apresentação e entrega, após G7 | SEM EVIDÊNCIAS | Ensaio, vídeo final e comprovante são futuros. |

## Critérios de aprovação do Prompt 01

Escopo proposto **somente ingestão e qualificação dos arquivos**, após autorização explícita. Não iniciar redução espacial, rastreador, FFT ou EVM nesse prompt.

1. Executar o ciclo de dez verificações acima com T00/T01. Nenhuma regressão, colisão, alteração de origem ou dependência nova não autorizada.
2. Reconciliar o leitor do projeto com os dez registros de [09](09_MATRIZ_DE_RASTREABILIDADE.md). Conferir hash antes/depois, dimensões orientadas, ordem e contagem por ID. Explicar discrepâncias e rejeitar usos afetados. Não aprovar o leitor com truncamento silencioso.
3. Preencher para cada ID origem, condição e confiança, PTS, unidade permitida, evidência visual, ROI e controle candidatos, exclusões e motivo. Testar casos de tempo inválido e preservar “desconhecido”.
4. Conferir ROIs e referência no início, meio, fim e excursões. Propor ao menos um par com intervalos comuns justificáveis ou declarar formalmente que nenhum par é elegível. Nesse último caso, G3 e G6 continuam bloqueados.
5. Entregar logs de regressão, decisões por tomada, manifesto atualizado em destino novo e CP01 reproduzível. O aluno confirma os rótulos conhecidos ou registra as incertezas. Nenhum rótulo incerto pode ser promovido a fato.

## Avaliação separada da fundação

Notas de engenharia sem agregação. Planejamento avalia a clareza e a verificabilidade da proposta. Implementação avalia o que o software existente já sustenta, com as âncoras do [diagnóstico](01_DIAGNOSTICO_TECNICO.md). A inspeção adicional é evidência externa ao código. **O diagnóstico global permanece 33,25/100.**

| Dimensão | Plano /100 | Implementação /100 | Justificativa e lacuna |
|---|---:|---:|---|
| Completude dos requisitos | 90 | 20 | R01–R14 vinculados. Falta esclarecer anexos e executar o núcleo do tema. |
| Correção dos contratos matemáticos | 85 | 35 | C1–C6 e caso analítico explícitos. Falta validar filtros, escalas e limites no programa. |
| Integridade dos dados | 85 | 40 | Dez hashes e PTS disponíveis, teste anterior de preservação. A CLI não faz o vínculo completo entre quadro, PTS e condição. |
| Qualidade da arquitetura | 80 | 35 | Interfaces e fluxo definidos em [13](13_ARQUITETURA_TECNICA.md). Código existente cobre inspeção, geração e validação restrita. |
| Estratégia de testes | 85 | 45 | T00–T09 especificados, tolerâncias propostas. Apenas nove casos originais executados. |
| Viabilidade computacional | 75 | 30 | [14](14_ESTRATEGIA_DE_MEMORIA.md) prevê recortes e faixas. Leitura sequencial existe, mas nenhum pico de RAM da EVM foi medido. |
| Rastreabilidade | 90 | 40 | Matriz, IDs e evidências locais. Manifesto versionado ainda sintético e sem vínculo a execuções reais. |
| Viabilidade do cronograma | 55 | SEM EVIDÊNCIAS | Janela curta. Não há medição de produtividade ou tempo de execução da cadeia completa que sustente estimativa de viabilidade do software pronto. |

## Revisões adversariais simuladas

Não houve revisão independente externa. As quatro perspectivas abaixo são simulações da mesma autoria.

| Perspectiva | Objeção mais relevante | Resposta exigida |
|---|---|---|
| PDI | Uma ROI fixa pode perder a borda ou capturar ambas as faces. Grandes excursões violam a linearização. | Testar polaridade, perdas e intervalo tardio. Rejeitar ganho inadequado, ainda que visualmente atraente. |
| Sinais | A banda escolhida no pico e a EVM podem reforçar um artefato. PTS quase regulares não garantem tempo de captura. | Decidir no original com controle, medir erro de fase por trecho e impedir confirmação circular. |
| Metodologia experimental | R7272 deriva e R7273 tem pequenas perturbações. Eventos do mesmo vídeo não são réplicas independentes. | Revisar referências e preservar resultado central e alternativo. Manter conclusão descritiva. |
| Engenharia científica | Um corte temporal pode introduzir oscilações falsas nas emendas mesmo com baixo uso de RAM. | Preferir faixas espaciais com todo o tempo, testar T06 e T08, recusar blocos sem equivalência. |

## Prioridade e prazo

Manter a agenda de [07](07_CRONOGRAMA.md) como hipótese de 13h30 úteis até 14/12 e 2h30 de reserva. Incluir as revisões no próprio ciclo de cada fase. Em 13/12, qualificar o par e validar os caminhos sintéticos autorizados. Em 14/12, decidir cedo se há evidência para a comparação real e congelar os produtos. Preservar 15/12 para ensaio, 16/12 para vídeo individual de até dez minutos e 17/12 às 10h como limite. Se faltar tempo, cortar P1 e P2. Em falha crítica, relatar o limite e manter o portão fechado.
