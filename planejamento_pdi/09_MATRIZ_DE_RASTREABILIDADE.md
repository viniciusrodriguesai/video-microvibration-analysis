# 09 · Rastreabilidade e evidência experimental

**Adendo de 12/12/2026.** As letras A–F e R01–R14 seguem a [matriz original](02_MATRIZ_DE_REQUISITOS.md). O aluno confirmou neste prompt equipe 8, linha 10, trabalho individual, vídeo assíncrono de até 600 s, prazo de 17/12 às 10h, transferência por USB de arquivos sem E e grupos nominais da régua. A ordem das velocidades foi informada como provável. Esses fatos atualizam a base anterior sem reescrevê-la.

## Do requisito à prova de atendimento

| ID e fonte | Classe e responsável | Contrato, teste e portão de [08](08_PORTOES_DE_QUALIDADE.md) | Evidência verificável e pendência |
|---|---|---|---|
| R01 · A,C,D | Professor · aluno | G0 | Inscrição individual conferida em 00 e reconfirmada. Manter autoria nos materiais. |
| R02 · B,F | Tema adotado · medição | C1–C3, T01–T04, G1–G3 | Trajetória original, PSD, controle, decisão sobre fundamental e limites. Só há validação sintética inicial. |
| R03 · B,F | Tema adotado · pirâmide | C4, T05, G4 | Erro por forma, nível e imagem. Pendente. |
| R04 · B,F | Tema adotado · temporal | C5, T06, G4 | FFT no eixo do tempo por pixel e banda, fase e bordas verificadas. Pendente. |
| R05 · B,F | Tema adotado · EVM | C6, T07–T09, G5–G6 | Identidade, amplificação, artefatos e clipe. Pendente. |
| R06 · C,E | Professor exige contribuição própria · aluno | G6–G8 | Identificar ferramentas, autoria, dificuldades, resultados, melhorias e diferenças em relação a Wu. Estratégia própria em R12. |
| R07 · A | Professor · aluno | T00, T09, G7 | Código, instruções e ambiente reproduzível. CLI parcial. |
| R08 · A | Professor · aluno | G7 | Relatório, seis seções listadas em 02, números rastreáveis e impressão salvo dispensa. Confirmar canal e data dos anexos. |
| R09 · A,C,D | Professor · aluno | G7–G8 | Slides, participação do autor, reprodução integral com áudio e duração ≤600 s. Pendente. |
| R10 · D | Professor · aluno | G8 | Vídeo entregue no canal de D até 17/12 às 10h, com comprovante. Não enviado. |
| R11 · E,F | Projeto · inspeção | C1–C2, T01–T02, G1 | Dez linhas com hashes e base de tempo. Rótulos, referências e adequação final ainda condicionais. |
| R12 · E | Contribuição proposta · experimento | C6, T07,T09, G6 | Mesmas cenas sob α=0/5/10, alvo, fundo, controle, custo em ruído e clipping. Mínimo seis linhas, ainda ausentes. |
| R13 · E,F | Integridade e supervisão · transversal | T00,T01,T08, G0,G7 | Revalidar por execução. Sem material pessoal no histórico ou envio não autorizado. |
| R14 · F | Planejamento · aluno | G0 | Oito originais aprovados. Este adendo e os demais 08–14 aguardam decisão. |

A sugestão B admite adaptação. A escolha de Laplaciana e FFT integra o escopo aceito pelo aluno. A comparação de ganhos é uma forma proposta de demonstrar autoria. Extensão a todos os pares, comparação entre taxas e análise das pás são P1. Métodos de fase, interface e calibração física são P2 fora do prazo. Ver [10](10_PROTOCOLO_DE_REGRESSAO.md) para T00–T09 e [12](12_CONTRATOS_MATEMATICOS.md) para C1–C6.

## Manifesto privado e cadência

[CSV com dez SHA-256 e metadados](../outputs/fortaleza_00a/manifesto.csv) · [diretório local de evidências](../outputs/fortaleza_00a/) · [tabela de hashes preservada](00_AUDITORIA_INICIAL.md). Diretório ignorado pelo Git. Os links dos derivados só funcionam onde essa pasta existir.

Os dez hashes locais coincidem com 00. Os arquivos `####-pts2400.txt` contêm os PTS do fluxo de vídeo em ordem de apresentação, um por linha. Reextração local por FFmpeg `-map 0:v:0 -c:v copy -f framecrc pipe:1`, terceiro campo das linhas de pacotes em ticks de 1/2400 s. As contagens somam 32.533. Intervalos observados de 19–21 ticks no grupo 120 e 9–11 ticks nos grupos 240. As colunas abaixo usam a malha entre extremos de C1 no arquivo integral.

| ID | FPS pelos PTS | εₜ máx. (ms) | Inferência visual e confiança | Localizador da evidência |
|---|---:|---:|---|---|
| R7270 | 119,9190 | 0,3771 | Excitação repetida, alta. Flexões menores que em R7271 | [Dedo e régua](../outputs/fortaleza_00a/7270.jpg), retornos visíveis perto de 2,3, 5,0, 8,4 e 11,7 s |
| R7271 | 119,9188 | 0,3666 | Três flexões amplas, alta | [Seção temporal](../outputs/fortaleza_00a/7271-xt.png), solturas aparentes perto de 1,2, 6,4 e 12,1 s |
| R7272 | 119,9178 | 0,2236 | Controle candidato, média. Sem excitação manual evidente, com deriva lenta | [Seção temporal](../outputs/fortaleza_00a/7272-xt.png) e [enquadramento diferente](../outputs/fortaleza_00a/7272.jpg) |
| R7273 | 239,9744 | 0,4082 | Controle candidato, média. Pequenos desvios e mudança de intensidade | [Seção temporal](../outputs/fortaleza_00a/7273-xt.png), perturbações perto de 1,3 e 9,2 s e trecho final visualmente mais estável |
| R7274 | 239,9745 | 0,4007 | Flexões e retornos amortecidos, alta | [Seção temporal](../outputs/fortaleza_00a/7274-xt.png), eventos perto de 2,4, 7,0, 11,1 e 12,3 s |
| R7275 | 239,9806 | 0,4170 | Flexões variadas na mesma tomada, alta | [Seção temporal](../outputs/fortaleza_00a/7275-xt.png), eventos perto de 1,5, 5,2, 7,8 e 12,0 s |
| V7280 | 239,9748 | 0,3830 | Pás aparentemente paradas, alta. Desligado provável | [Recortes](../outputs/fortaleza_00a/7280-pas.jpg) |
| V7281 | 239,9747 | 0,3956 | Movimento, alta. Mínima provável, média | [Recortes](../outputs/fortaleza_00a/7281-pas.jpg) |
| V7282 | 239,9769 | 0,2350 | Movimento, alta. Intermediária provável, média | [Recortes](../outputs/fortaleza_00a/7282-pas.jpg) |
| V7283 | 239,9747 | 0,3889 | Movimento, alta. Máxima provável, média | [Recortes](../outputs/fortaleza_00a/7283-pas.jpg) |

Confiança qualitativa alta para comportamento diretamente visível em vários instantes, média para intenção ou categoria com explicações alternativas. Os horários são aproximações visuais no relógio do arquivo. Os eventos de uma tomada não são réplicas independentes. Os números não identificam a força aplicada. Em [7269](../outputs/fortaleza_00a/7269.jpg) aparece um dedo fletindo a ponta, inclusive no segundo quadro-chave, cerca de 0,97 s. **Excluir 7269 como controle integral.** Não integra o manifesto principal.

![Seis seções verticais da régua. 7270, 7271, 7274 e 7275 exibem oscilações após flexões. 7272 e 7273 mostram desvios menores.](../outputs/fortaleza_00a/regua-previa.png)

[Figura ampliada](../outputs/fortaleza_00a/regua.png). Para inspeção, FFmpeg extraiu de cada quadro as colunas x=1360–1361 e linhas 260–799, reunindo-as da esquerda para a direita e reduzindo cada par a uma coluna por média espacial. Os PNG `####-xt.png` mantêm N colunas. A figura composta mostra y=335–735 com escala comum e tempo interpolado entre PTS extremos. A reamostragem gráfica é exclusiva de exibição. Os mosaicos `####.jpg` usam quadros-chave em ordem de leitura, cinco por linha, com tempos em `####-pts.txt`. Células pretas finais são espaços vazios.

Os quatro painéis `####-pas.jpg` mostram os quadros 0, 3, 8 e 17 em (360,270,300,300). As mudanças atrás da grade distinguem aparência estática de movimento. A ordem das velocidades depende do relato e da inspeção preliminar informada pelo aluno. Não foi executada FFT experimental nesta etapa. Verificar eixo, passagem de pás e carcaça como fenômenos distintos conforme [05](05_PROTOCOLO_EXPERIMENTAL.md).

**Limite temporal.** O pior desvio integral foi 0,417004 ms em R7275. Por exemplo, a 40 Hz de arquivo, isso daria 0,105 rad, acima da meta de 0,1 rad. É um exemplo de teste, sem pico atribuído ao objeto. Recalcular no trecho escolhido. O CSV mantém todos os Hz de cena bloqueados até a decisão de C1.

## ROIs preliminares pós-coleta

Coordenadas (x,y,w,h) em 1920×1080, a partir do quadro inicial. São janelas de busca para revisão, sem validação de estabilidade. Os recortes locais `####-borda.jpg` começam em (1264,480), `####-roi.jpg` em (1220,140) para régua e (1020,120) para ventilador.

| Grupo | Alvo | Referência geométrica candidata | Intensidade de fundo |
|---|---|---|---|
| 7270 e 7271 | (1328,532,64,36) | (1748,192,36,30) | (1816,300,32,32) |
| 7272 | (1328,522,64,36) | (1680,213,36,28) | (1756,300,32,32) |
| 7273 a 7275 | (1328,620,64,36) | (1640,300,38,26) | (1716,378,32,32) |
| 7280 a 7283 | (1240,352,70,32) | (1672,344,76,48) | (1480,340,60,60) |

Na régua, medir em y na borda inferior clara→escura. As janelas estreitas destinam-se ao regime de pequena excursão. Nas solturas o alvo pode sair delas. O detalhe horizontal escuro ao fundo está desfocado e exige teste de contraste e imobilidade. Não usar tecido como referência rígida. No ventilador, testar em x a silhueta direita da carcaça contra a parede e o batente vertical como referência. Evitar grade, rótulo e pás. Reposicionar com registro se houver recorte inválido, sem ajustar os ganhos separadamente.

**Escolha pós-coleta para qualificação.** Priorizar R7274 e R7273 pela geometria visual semelhante e taxa comum. Conferir no primeiro a região após a soltura de 2,4 s até antes da próxima intervenção. No segundo, examinar o trecho central previsto em 05 e testar separadamente a região de 11–13 s devido à mudança visual. Não apagar a primeira tentativa nem escolher pelo menor espectro. R7275 é alternativa já vista, sem alegar validação cega. A diferença de enquadramento em R7272 impede supor que a ROI ou o controle sejam intercambiáveis com R7270/R7271. Se nenhum par satisfizer G1 e G3, manter G6 aberto.
