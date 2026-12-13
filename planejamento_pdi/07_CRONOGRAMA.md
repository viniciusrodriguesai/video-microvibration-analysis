# 07 · Cronograma de recuperação e apresentação

**Referência de tempo · Brasília · 12 a 17/12/2026**
O índice de 04/12 previa pipeline funcional em 07/12, resultados congelados em 10/12 e relatório em 11/12. Esses marcos não têm evidência de conclusão no repositório auditado. A programação abaixo preserva a meta de 14/12, o ensaio de 15/12 e a apresentação em 16/12. A [fonte D](02_MATRIZ_DE_REQUISITOS.md) atualiza a entrega para vídeo assíncrono até **17/12 às 10h**.

**Viabilidade condicionada.** O plano requer aprovação a tempo de iniciar na manhã de domingo e cerca de 13h30 de trabalho focado em dois dias. Os blocos são propostas de agenda, não compromissos confirmados. Há 2h30 adicionais de reserva nos dias 13 e 14, sujeitas à disponibilidade do aluno, execução no computador e impressão. Os horários não foram adicionados a calendários.

## Agenda proposta

| Data e hora | Etapa | Resultado ou decisão ao fim do bloco |
|---|---|---|
| Sáb. 12/12 · noite | PROMPT 00 | Encerrar com os oito documentos. Nenhum desenvolvimento posterior sem aprovação. |
| Dom. 13/12 · 08h30–09h00 | F0 | Confirmar condições conhecidas, privacidade, formato de entrega e agenda. Tema já consta na linha 10. Não reenviar inscrição automaticamente. |
| 09h00–10h30 | F1 | Dez decisões de uso, par candidato e base temporal. Se houver dúvidas, marcar e seguir com sintéticos. |
| 10h30–12h30 | F3 | Pirâmide com reconstrução numérica, passa-banda por FFT temporal testado e limites de memória conhecidos. |
| 13h30–16h00 | F2 | Trajetória, PSD, controles e estado da frequência original. Incluir teste em y se a borda exigir. |
| 16h15–18h15 | F4 | Demonstração sintética, identidade e ganhos positivos avaliados. Ao fim, verificar G2–G5. |
| 18h15–19h15 | Reserva de 1h | Resolver falhas críticas, sem começar melhorias. Se G4 ou G5 falhar, priorizar correção e eliminar extensão. |
| Seg. 14/12 · 08h30–10h30 | F5 | Rodar o par mínimo e registrar as seis combinações. Congelar tabela, vídeo, figura e lista de resultados inconclusivos. |
| 10h30–12h00 | F6 · relatório | Seis seções, fontes, limitações, autoria e método, números vinculados aos arquivos. Preparar PDF e conferir impressão. |
| 13h30–15h00 | F6 · slides e pacote | Conferir versão, instruções, testes em diretório novo, comparação, slides e reprodução sem rede. |
| 15h00–16h30 | Reserva de 1h30 | Revisão humana, impressão e correções críticas. Somente com G7 satisfeito e tempo livre considerar extensão P1 que caiba e permita repetir a revisão. |
| **14/12 · 16h30** | **Fechamento técnico proposto** | Material técnico congelado. Guardar cópia local. Anotar qualquer exigência ainda aberta sem declarar entrega concluída. |
| Ter. 15/12 · 10h00–11h00 | F7 · só ensaio | Dois ensaios, fala, captura de tela de teste, áudio, duração e perguntas. Nenhum desenvolvimento planejado. |
| Qua. 16/12 · 09h00–11h00 | F7 · apresentação gravada | Gravar o aluno, demonstração e conclusão. Assistir ao vídeo completo. Conferir duração, privacidade, anexos e destinatário antes da entrega pelo aluno. |
| 16/12 · tarde | Margem de gravação e envio | Se necessário, refazer trecho ou reduzir duração. Meta de envio pelo aluno no próprio dia 16, com comprovante. |
| Qui. 17/12 · até 09h00 | Contingência | Conferir comprovante e resolver falha de envio se houver. Prazo oficial informado para o vídeo às 10h. Não deixar a primeira tentativa para o limite. |

## Caminho crítico

1. **Decisão do aluno → identificação do par → medição original.** O que impede a conclusão física é a falta de vínculo temporal ou de condição confiável. Identificar isso no domingo de manhã evita perder o dia escolhendo uma banda.
2. **Pirâmide → filtro temporal → identidade e ganho em sintético.** Essa sequência pode prosseguir após aprovação mesmo que os rótulos estejam incompletos. É obrigatória para demonstrar a proposta do tema.
3. **Junção dos caminhos → experimento mínimo → congelamento → relatório e slides.** Não trocar parâmetros para cada ganho. Se mudar uma configuração após congelar, refazer todos os casos afetados e revisar os números e legendas.
4. **Ensaio → gravação individual → conferência → entrega autorizada.** O prazo da apresentação mudou. O comunicado atual não dispensou explicitamente o impresso, o código ou os slides. Confirmar a logística até 14/12.

## Cortes se a execução atrasar

| Ponto de decisão | Se houver bloqueio | Preservar |
|---|---|---|
| 13/12, 10h30 | Sem controle confirmado ou cadência demonstrada | Prosseguir com validação sintética, registrar as dez decisões e permitir só inferências compatíveis com a base de tempo. |
| 13/12, 18h15 | Sem EVM confiável | Usar a reserva para identidade e filtro em recorte menor. Retirar P1 e P2. Se persistir falha, registrar R03–R05 parciais conforme o caso. |
| 14/12, 10h30 | Comparação real incompleta | Restringir ao melhor par elegível por critério pré-definido. Se não existir, apresentar a evidência obtida e a limitação. Não fabricar controle nem trocar objeto sem declarar. |
| 14/12, 15h00 | Sem pacote íntegro | Usar reserva para relatório, revisão, demonstração local e código reproduzível. Não deslocar desenvolvimento rotineiro para 15/12. |
| 16/12 | Duração > 600 s, áudio inaudível ou informação privada exposta | Regravar ou editar antes do envio. Preservar explicação da contribuição e limitações. |

## Roteiro de ensaio sugerido · 8 minutos

| Tempo | Conteúdo |
|---|---|
| 0–45 s | Problema, pergunta e hipótese testável |
| 45 s–1min45 | Aquisição, condições, tempo e controle |
| 1min45–3min15 | Pirâmides, FFT temporal, EVM, papel de cada ferramenta |
| 3min15–4min30 | Experimento sintético e frequência no original com unidades defensáveis |
| 4min30–6min15 | Demonstração lado a lado e comparação dos ganhos, inclusive falhas |
| 6min15–8min | Contribuição individual, dificuldades, incerteza, melhorias e conclusão |

Os oito minutos são uma meta interna com folga para o limite de dez. Guardar o comprovante separadamente. A auditoria não envia e-mail, não altera o Drive e não agenda nenhuma tarefa.
