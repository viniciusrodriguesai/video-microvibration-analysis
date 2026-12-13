# 02 · Matriz de requisitos e fontes

**UFPB · GDSCO0055 · turma 02 · 2026.2 · 12/12/2026**
A orientação de 12/12 muda o formato e a data da apresentação. Permanecem as demais exigências enquanto não houver dispensa expressa. A matriz distingue regras da disciplina, proposta do tema, compromissos do projeto e critérios de engenharia. O professor não forneceu nos materiais consultados uma rubrica numérica com os pesos do PROMPT 00.

## Fontes conferidas

| Ref. | Fonte e localização | O que sustenta |
|---|---|---|
| A | `~/Estudo/UFPB/PDI/PDI2026.2.pdf`, lâminas 2 e 4, Avaliações e reposição | Projeto de pesquisa e desenvolvimento, até cinco integrantes, participação de todos, código e relatório impresso com seis partes até a apresentação. Cita entrega dos slides e não prevê reposição das entregas. |
| B | SIGAA, notícia de 24/11, “Sugestões de temas para o projeto final”, item 1, recebida no e-mail acadêmico | Medição por vídeo sem acelerômetro, pirâmide espacial Laplaciana ou orientável, passa-banda por FFT no tempo por pixel, amplificação e estimativa da fundamental. A notícia admite adaptação das sugestões. |
| C | E-mail “PDI — Disponibilidade dos temas para o projeto final”, 27–28/11, e planilha da turma, aba Projeto Final, A10:D10 | Equipe 8, um nome, tema 1 registrado em 27/11 e confirmado pelo professor em 28/11. Mostrar realização, ferramentas, contribuição própria além de replicação, dificuldades e melhorias. Estimativa anterior de cerca de sete minutos. |
| D | SIGAA, “Apresentação dos projetos finais”, 12/12, 13h21 e atualização das 13h23, horário de Brasília, recebidas no e-mail acadêmico | Vídeo assíncrono, participação de todos, máximo de 10 minutos para trabalho individual. Entrega do vídeo para o endereco institucional indicado pelo professor até 17/12 às 10h. Definição de equipe e tema até domingo, 13/12. |
| E | Roteiro de 02/12, índice de 04/12 e planos diários 04, 07 e 09 no Drive | Comparar ganhos e controle, entregar gráficos, vídeo, tabela, relatório, slides e pacote reproduzível. São registros de planejamento. |
| F | PROMPT 00, `README.md`, `STATUS.md`, `docs/inspecao.md` e código, base `814576a` | Laplaciana escolhida, FFT temporal, dez gravações informadas, segurança, auditoria e metas internas. |

O aviso de 28/11 sobre apresentações antecipadas de 30/11 concerne a outro grupo de apresentações. O prazo de 16/12 às 10h do roteiro E passa a ser meta interna. O aviso D não detalha formato de entrega do código e slides, substituição do impresso por PDF, nem se esses anexos seguem o novo prazo. **Preparar os três até 14/12 e esclarecer a logística antes de depender do dia 17.** Não houve contato, envio ou alteração de registros externos.

## Rastreabilidade inicial

A coluna de evidência esperada descreve trabalho futuro. Os códigos G remetem aos [critérios de aprovação](06_CRITERIOS_DE_APROVACAO.md).

| ID | Origem e compromisso | Base observada em 12/12 | Evidência esperada para fechar |
|---|---|---|---|
| R01 | A, C, D · projeto individual, tema registrado | Confirmado pela linha 10 e resposta do professor | G0 · manter identificação correta no pacote |
| R02 | B, F · detectar movimento sem sensor e estimar frequência | Parcial, borda sintética em `validation.py`. Nenhum espectro real no projeto | G1–G3, G6 · sinal original, espectro, controle, limites da interpretação da fundamental |
| R03 | B, F · pirâmide Laplaciana e reconstrução | Ausente. `GaussianBlur` e Sobel só localizam ROI | G4 · níveis assinados e erro numérico |
| R04 | B, F · FFT temporal por pixel em cada escala ativa, passa-banda | Ausente. Periodograma de uma série em `validation.py:60` | G4 · resposta a sinais dentro e fora da banda, frequência de corte e eixo |
| R05 | B, F · amplificação Euleriana de movimento | Ausente | G5–G6 · ganho zero, ganho positivo, vídeo comparativo e deformações |
| R06 | C, E · contribuição individual identificável | Parcial. Gerador, par com ruído comum e validador já existem. Comparação real pendente | G6–G7 · questão experimental, comparação própria com controle, ferramentas, falhas, melhorias e autoria explicitadas |
| R07 | A · código-fonte entregue em condição de execução | Parcial. CLI e testes da primeira etapa | G7 · fontes, dependências, instruções testadas e dados sintéticos reproduzíveis |
| R08 | A · relatório impresso | Sem relatório final do PF identificado | G7 · introdução, fundamentação, material e métodos, resultados, discussão e conclusão. Incluir referências, PDF e via impressa salvo orientação posterior |
| R09 | A, C, D · slides e exposição pelo aluno | Roteiro existente. Sem slides finais nem gravação verificada | G7–G8 · slides legíveis, fala do autor e vídeo final reproduzível com duração ≤ 600 s |
| R10 | D · entrega final | Pendente. Canal confirmado para vídeo | G8 · decisão do aluno, envio autorizado e comprovante. Conferir anexos separadamente |
| R11 | E, F · controlar fundo, orientação, ruído e cadência das dez tomadas | Arquivos localizados. Condição individual e tempo físico pendentes | G1–G3 · dez decisões de inclusão, exclusão ou inconclusão, com motivos |
| R12 | E · comparar α = 0, 5 e 10 | Planejado anteriormente. Sem resultados | G5–G6 · mesma banda e escalas por comparação, tabela dos três ganhos no alvo e controle |
| R13 | E, F · reprodutibilidade, privacidade e supervisão | Parcial. Git limpo no início, exclusões restritas por caminho | G0, G7 · revisar arquivos, evitar originais e dados pessoais no pacote, aprovar antes de executar novas fases |
| R14 | F · oito documentos locais e registro dos testes | Escopo desta auditoria | [Inventário](00_AUDITORIA_INICIAL.md), verificação dos oito arquivos, nenhuma implementação |

**Limite de interpretação.** Um pico dominante pode ser harmônico, ruído ou alias. Se não houver evidência para a fundamental, R02 fica parcial mesmo com demonstração visual convincente. A escolha de α, da janela de Hann, dos limiares e das duas cenas é do projeto. O escopo mínimo de contingência não altera as obrigações da disciplina.
