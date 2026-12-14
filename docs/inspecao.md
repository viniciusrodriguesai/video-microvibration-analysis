# Protocolo de inspeção de vídeo

## Inspeção e aquisição

1. Mantenha os originais privados fora do repositório. Registre a condição, a origem e a evidência disponível do FPS de captura, como o modo de gravação documentado pela câmera. Use IDs que identifiquem cada tomada. Para qualificar um lote, siga o [protocolo de ingestão](ingestao.md). A inspeção avulsa não garante continuidade.
2. Execute `python -m src inspect CAMINHO_DO_VIDEO outputs/ID --id ID --condition CONDICAO` a partir da raiz do repositório e com o ambiente virtual ativo. Use `--capture-fps`, `--origin` e `--notes` quando houver informação a registrar. Use um diretório novo para cada inspeção.
3. Confira em `inspecao.json` a resolução, a contagem reportada pelo backend e a contagem efetivamente decodificada. A duração nominal em segundos corresponde aos frames decodificados divididos pelo FPS reportado do arquivo. Para vídeo com taxa de frames variável, a duração nominal é uma aproximação e não substitui a leitura dos timestamps. Quando o FPS do arquivo está indisponível, a duração fica vazia.
4. Revise os PNGs do primeiro frame, do frame intermediário baseado na contagem reportada quando disponível e do último frame decodificado. Em `rois.png`, a caixa amarela sugere uma borda predominantemente vertical de alto contraste e a caixa ciano indica uma área candidata de fundo com pouco gradiente. As coordenadas no JSON seguem a ordem `x, y, largura, altura`, com origem no canto superior esquerdo. Confirme ao longo dos frames se a borda acompanha o objeto e se a área de fundo permanece estável.
5. Mantenha o manifesto real com as evidências privadas em `outputs/`. Reserve o manifesto versionado em `data/raw/manifest.csv` aos casos sintéticos. Evite incluir credenciais ou caminhos sensíveis nos campos livres.

`fps_arquivo` vem dos metadados que o OpenCV lê. Em câmera lenta, esse valor pode indicar a cadência de reprodução. Deixe `fps_captura_informado` vazio se a taxa física ainda estiver pendente e confirme a relação entre a captura e os frames do arquivo antes de estimar uma frequência física. Cortes, duplicação de frames, transcodificação e variação da cadência podem afetar essa relação.

Em `inspect` e `validate`, a origem padrão é relativa ao diretório de execução.
Se o vídeo estiver em outra unidade do Windows, o manifesto guarda apenas o nome
do arquivo. Em `inspect`, use `--origin` para distinguir arquivos homônimos com
identificadores que não exponham diretórios privados.

## Validação inicial com vídeos sintéticos

`generate` cria dois arquivos AVI com codec FFV1, resolução de 192×128 e `config.json`. A borda se move horizontalmente com deslocamento senoidal no vídeo de vibração. A amplitude é o deslocamento de pico em pixels e pode ser fracionária. O controle tem deslocamento zero. Ambos recebem ruído gaussiano com o desvio padrão informado em níveis de intensidade, antes do arredondamento para 8 bits. A semente controla a repetibilidade. O número de frames é o inteiro mais próximo de FPS × duração.

`validate` confere a contagem e a cadência do par, estima a posição da borda sintética e usa um periodograma com janela Hann para localizar o pico acima de 0 Hz. A validação requer pelo menos dois ciclos, erro de frequência de até meio intervalo espectral e desvio RMS do controle inferior a um terço do desvio RMS do vídeo de vibração. A escala temporal vem do FPS configurado no gerador. O campo de FPS de captura fica vazio no manifesto porque o par não passou por uma câmera.

Essa validação cobre uma borda vertical simulada, com resolução, ruído e movimento controlados. O caminho de inspeção de gravações fornece metadados e ROIs candidatas. A amplificação de movimento e a medição física em vídeos reais ficam para etapas posteriores.
