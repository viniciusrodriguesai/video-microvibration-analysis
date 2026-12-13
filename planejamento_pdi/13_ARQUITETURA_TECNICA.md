# 13 · Arquitetura técnica proposta

**Decisão de projeto.** Manter o pacote `src`, a CLI `python -m src` e o ambiente Windows de [00](00_AUDITORIA_INICIAL.md). Usar funções pequenas, arrays NumPy e registros simples. Nenhum serviço, banco, pacote novo ou reorganização ampla. Os nomes abaixo definem responsabilidades futuras. Os testes de [10](10_PROTOCOLO_DE_REGRESSAO.md) precedem as mudanças.

## Fluxo e fronteiras

| Responsabilidade | Arquivo e situação | Entrada → saída | Teste |
|---|---|---|---|
| Inspeção e procedência | `video.py` existente, estender | Caminho local e ID → metadados, iterador de quadros, orientação, PTS alinhados ou motivo de indisponibilidade | T01 |
| Rastreamento | `measurement.py` proposto | Quadro original e ROI → posição, contraste, validade e motivo por índice. Versão inicial x e y, polaridades ± | T02 |
| Análise espectral | `spectral.py` proposto | Série contínua, unidade, malha e janela → frequência, PSD, RMS, candidatos ou inconclusão | T03–T04 |
| Pirâmides | `pyramid.py` proposto | Luminância e níveis → bandas, formas e residual. Inversa → luminância reconstruída | T05 |
| Filtragem temporal | `temporal.py` proposto | Pilha ou faixas de coeficientes, cadência, suporte e margens → componente na banda | T06 |
| Amplificação | `evm.py` proposto | Recorte original e configuração congelada → saída flutuante por ganho, escala e clipping | T07–T08 |
| Validação | `synthetic.py` e `validation.py` existentes | Verdade sintética, controle e observações → erros e estado. Preservar interface do par existente | T00–T04 |
| Métricas | Inicialmente funções de `spectral.py` e `validation.py` | Medidas de entrada e saída → RMS, ganho aparente ou motivo de indefinição e tabela comparativa | T07,T09 |
| Visualização | `visualization.py` proposto | Séries, PSD e métricas salvas → figuras, sobreposições e comparação sincronizada. Sem recalcular o pico | T09 |
| Orquestração | `__main__.py` existente | Argumentos → validação das opções, chamadas e escrita em destino inédito | T00,T09 |

**Separação científica.** Inspeção → rastreamento no original → PSD e decisão. Em outro caminho, recorte original → pirâmide → filtro → soma e reconstrução → vídeo. As duas saídas convergem nas métricas. Proibir que vídeo amplificado substitua o original na estimativa de frequência. Congelar a banda exploratória antes dos ganhos. O módulo de pirâmide ignora FPS, o de FFT ignora caminhos e o de visualização não decide elegibilidade.

## Contratos de dados

- **Tomada.** ID e SHA-256, origem, condição e fonte, taxa nominal, taxa de arquivo, mapa de tempo, unidade autorizada, orientação, contagem, inclusão e motivo. Separar PTS de arquivo de tempo físico. Validar correspondência entre ordem apresentada pelo backend e PTS. O FFmpeg já localizado é auxiliar de inspeção. Não pressupor `ffprobe` instalado nem caminho absoluto portátil.
- **Configuração.** ID da execução, intervalo útil [início,fim), margem real, ROIs, eixo, polaridade, parâmetros do filtro e escalas, α, taxa de exibição, versão dos contratos. Manter coordenadas em pixels do quadro original e deslocamento do recorte. Não preencher taxa de aquisição ausente com FPS do arquivo.
- **Série.** Índices, tempos, posição e validade com mesmo comprimento. Não remover linhas com falha para criar continuidade fictícia. Pontos não estimáveis ficam vazios com motivo. JSON finito, CSV em UTF-8 e convenção decimal declarada.
- **Execução.** Identificar revisão Git e diferenças locais, versões, comando e configurações. Usar `pathlib.Path`, testar espaços e acentos. Originais abertos para leitura, saídas exclusivas em `outputs/<id_execução>/`. Gravar resumo de conclusão por último. Ausência desse resumo impede aceitar produto parcial.

## Ordem mínima

O Prompt 01 trata apenas do primeiro contrato, das ROIs candidatas e da integração segura com `inspect`. Manter `generate` e `validate` íntegros. Só materializar os demais módulos na fase em que forem necessários. Separar `metrics.py` apenas se a duplicação entre validação e experimento justificar. Respeitar o orçamento de [14](14_ESTRATEGIA_DE_MEMORIA.md).
