# A e B · Protocolo de metrologia temporal

14/12/2026. Revisão simulada por IA. Definido após conhecer CP00–08C e
antes de inspecionar novas tabelas QuickTime. Diagnóstico observacional
das dez tomadas do manifesto 00A, sem nova seleção de trechos.

1. **Hipótese**. O contêiner pode conter uma trilha, edição ou registro
   contemporâneo que determine o mapa entre instantes de exposição e
   apresentação. A igualdade de cadências é só uma das possibilidades.
2. **Método**. Ler em modo binário, sem recodificar. Conferir os SHA-256
   originais antes e depois, os selos de CP01 e o vínculo quadro a quadro
   entre as tabelas de amostras QuickTime, os PTS do FFmpeg de 00A e a
   leitura OpenCV de CP01. Separar DTS, tempo de composição e edição.
   Inventariar trilhas de vídeo, áudio e metadados, campos do dispositivo
   e listas de edição. Examinar os nomes dos campos e a estrutura das
   amostras temporizadas em busca de referência de aquisição. Examinar
   eventuais arquivos auxiliares no diretório dos vídeos. Omitir dados
   pessoais, localização, datas de captura, conteúdo sonoro e caminhos.
3. **Parâmetros**. Analisar todos os índices. Registrar distribuição de
   intervalos, resíduos em relação à grade ajustada pelos extremos, fase
   a 30 e 40 Hz de arquivo e alertas C1. Usar os indicadores de repetição
   exata e de diferença amostral selados em CP01. Listar as variantes E
   homônimas disponíveis como diagnóstico de alterações de duração.
4. **Critérios**. Preservar 0,5 e 1,5 vezes a mediana, fase ≤0,1 rad e
   Nyquist estrito, sem estender elegibilidade a outras faixas. Exigir
   concordância exata de índices e ticks de apresentação. Aprovação física
   requer evidência vinculada de cadência de captura, retenção e relação
   entre tempos com incerteza defensável no intervalo. A taxa nominal,
   o áudio multiplexado ou um pico da própria cena não bastam.
5. **Controles**. Usar CP01 e 00A como referências de arquivo e as
   variantes E como contraste de versão, nunca como réplica. Verificar
   o leitor de tempos com sequências artificiais de decodificação e
   composição, incluindo reordenação, contagens erradas e truncamento.
6. **Interrupção**. Falha de integridade ou formato não suportado impede
   concluir sobre o arquivo afetado. Registrar o motivo. Manter os limites
   de memória do CP01 e processar um arquivo por vez. Encerrar após o
   inventário se faltar vínculo temporal independente. Não ajustar
   fatores até obter uma frequência esperada.

### Extensão diagnóstica definida antes da varredura dos pacotes HEVC

A sondagem dos cabeçalhos de R7270, R7274, E7274 e V7280 encontrou um
identificador de segmento como única amostra temporizada de metadados.
Uma segunda fonte possível seria informação suplementar (SEI) dentro
do HEVC. Percorrer, sem decodificação, os cabeçalhos NAL das dez tomadas
originais. Contar unidades por tipo e verificar presença de SEI prefixada
ou sufixada (39, 40), inclusive em hvcC. Exigir cobertura das amostras,
comprimentos coerentes e pelo menos uma unidade de vídeo por amostra.
Testar presença, ausência e comprimento incorreto em pacotes artificiais.
Se houver SEI, examinar tipos, sem exportar o conteúdo. Se não houver,
encerrar essa via. Um parâmetro global do codificador não identifica
instantes individuais de exposição. Mantêm-se os critérios e controles.
