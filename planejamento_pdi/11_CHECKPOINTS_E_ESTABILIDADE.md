# 11 · Checkpoints e estabilidade

**Base inicial, 12/12/2026.** `CP00` identifica o estado lógico de inspeção e sintético em `814576a476decfcedf68e409bcc88395ae1f4862`. Os oito documentos de 00 são arquivos locais fora desse commit. Nenhum commit, tag ou restauração foi criado aqui. `CP00A` identifica a proposta documental e as evidências de inspeção, sem liberar código novo.

## Como registrar um checkpoint

Cada fase terá uma pasta nova e um registro curto de decisão. Reutilizar `outputs/<execução>/` e registrar em `STATUS.md` apenas um resumo sanitizado quando houver autorização para a fase. Um commit sozinho não identifica resultados ignorados nem edições sem commit.

| Campo | Conteúdo obrigatório |
|---|---|
| Identidade | Etapa, data e hora, responsável, checkpoint anterior, revisão Git e alterações locais relevantes |
| Contrato | IDs R, C, T e G, versão dos limites, hipóteses, mudança pós-coleta e motivo |
| Entradas | IDs e hashes, configuração, ambiente, backend, comando e sementes |
| Verificação | Esperado, observado, código de saída, falhas, revisão matemática e adversarial, correções e nova execução |
| Artefatos | Caminhos relativos, SHA-256 dos produtos usados, unidades, tempo, memória e status de conclusão |
| Decisão | Um dos quatro estados de [08](08_PORTOES_DE_QUALIDADE.md), escopo liberado, bloqueios, revisão humana e decisão pendente |

## Checkpoints previstos

| Marco | Só promover após | Limite de uso |
|---|---|---|
| CP01 | G0 e G1 de inspeção, T00 e T01, conferência das dez linhas e revisão das ROIs | Autoriza usar apenas os intervalos e unidades aprovados. Não libera medição física automaticamente. |
| CP02 | G2 com T02–T04 e G3 por tomada quando aplicável | Separar êxito sintético de aptidão real |
| CP03 | G4 com T05–T06 | Operadores espaciais e temporais, sem atribuir ganho |
| CP04 | G5 com T07–T08 | EVM sintética testada nas condições verificadas |
| CP05 | G6 com T09 e revisão dos controles | Congelar CSV, figuras e clipe por configuração |
| CP06 | G7 | Congelar material técnico e registrar pendências de impressão |
| CP07 | G8 | Distinguir arquivo de apresentação revisado e comprovante de envio |

## Falha e recuperação

1. Em falha crítica, interromper somente o caminho dependente. Preservar a tentativa, o erro e o último checkpoint estável. Não marcar uma execução truncada como concluída.
2. Reproduzir a menor entrada que expõe o problema, fixar teste, corrigir na fase autorizada e repetir teste específico, regressão e verificação de impacto. Criar novo ID. Reabrir os portões dependentes quando mudar entrada, rótulo, tempo, ROI, filtro ou tolerância.
3. Para recuperar resultados, ler a última versão aceita e reconstruir em destino novo. Não usar `reset --hard`, `clean`, descarte de arquivos, restauração sobre trabalho local ou reutilização de `--basetemp`. Se o código antigo precisar ser recuperado, preparar uma cópia separada com autorização.
4. Se a interpretação mudar, corrigir toda a cadeia de tabela, figura, relatório e fala. Reter os resultados anteriores identificados como superados. Nenhum checkpoint dá permissão para publicação, envio ou nova etapa sem a autorização correspondente.
