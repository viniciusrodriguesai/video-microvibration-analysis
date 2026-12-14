# CP08D · Imagem e escala espacial

Plano de 14/12/2026, após a coleta, a inspeção dos registros CP01–08C e de quadros
já arquivados. Revisão simulada por IA. O que segue é diagnóstico exploratório.
Nenhum resultado seleciona outra janela ou relaxa G3, G6 ou a reprovação de A do ventilador.

## I · Contraprovas sintéticas antes dos vídeos

- **Hipótese.** A normal de uma borda admite registro por correlação de perfis.
  Em regiões texturizadas, pontos 2D permitem testar a hipótese de translação comum.
- **Método.** Perfil médio na malha de C2, referência mediana no tempo. Maximizar a
  correlação cruzada normalizada com referência deslocada por interpolação cúbica,
  patamares constantes nas extremidades, busca limitada a ±8 px para A da régua e ±4 px
  nos demais. Recusar contraste entre extremos <20 níveis, pico <0,90 ou fronteira
  a menos de 0,1 px. C2 segue como método principal, com suas próprias perdas e vetos.
  Lucas–Kanade OpenCV entre primeiro quadro e cada outro, cantos Shi–Tomasi
  (até 20 por região, qualidade 0,03, distância 10 px, bloco 5), janela 21×21,
  dois níveis adicionais, 30 iterações ou 0,001 px. Exigir sucesso nos dois sentidos,
  retorno ≤0,5 px e pelo menos dois pontos para o deslocamento mediano.
- **Ensaios.** 240 amostras a 240/s, 20 Hz. Degrau Gaussiano σ=1,3 px, contraste
  140 em cinza de 8 bits, normais y invertida (30×64), x (12×18), oblíqua
  (23×23, inclinação −0,4 da normal). Seno de pico 0,2 e 0,7 px em cada uma
  e também 6 px em y. Controle estático com cintilação uniforme de 5 níveis
  e ruído de desvio 2, semente 8. Desafio adicional em repouso com sombra
  Gaussiana móvel em intensidade (σ=2 px, 0 a 60 níveis, centro na transição).
  Repetir em Lucas–Kanade com textura de cantos suavizados, translação y e
  x em quadratura (0,2 e 0,7 px), grande translação y de 6 px, controle estático
  com o mesmo regime de ruído/cintilação. Testar também o ajuste de semelhança
  planar em coordenadas exatas e com ponto espúrio.
- **Critérios de uso.** Nas condições nominais, 100% de trajetórias medianas válidas,
  RMSE centrado ≤0,10 px, erro absoluto de RMS e amplitude do bin ≤0,05 px, pico
  correto até meio bin. No estático, RMS ≤0,05 px. O desafio de sombra
  avalia vulnerabilidade e não libera uso sob sombras. O ajuste robusto de semelhança
  deve recuperar o deslocamento projetado com erro ≤0,05 px em geometria conhecida.
  Falha restringe o uso ao método e domínio sintético que passou. Nunca preencher lacunas.

## II · Imagem real, controle e recuperação espacial

- **Hipótese.** Deslocar tangencialmente a ROI, usar outro estimador ou observar um
  marcador solidário pode refutar a estabilidade ou revelar confundidores do pico.
  Conferir selos CP01, caixas e planos. Usar A e F de R7274/R7273 nas janelas
  tardia e cauda, mais central de R7273. Nos quatro ventiladores, A, S, F com
  geometria CP06, centro e cauda. Manter as dez decisões históricas do CP01.
- Medir C2, C2 com +2 px na tangente (x crescente na régua, y crescente no
  ventilador, bilinear se fracionário) e a correlação para as mesmas ROIs originais.
  Manter C1 e C3 de CP02. Relatar perdas, RMS e bin mais forte elegível sem
  interpolação, RMS em ±2 bins e diferenças de trajetórias centradas. Fixo em
  k=40/20 na régua, k de S histórico em cada janela do ventilador. Conferir
  largura 10–90%, ruído dos patamares e brilho local de cada extremo separadamente.
  A inclinação de S é específica da tomada. Não subtrair F.
- **Controle de transferência.** Em A da régua e S do ventilador injetar
  +0,2 px de pico na normal na própria sequência a 1/12 ciclo/quadro e comparar C2
  com a trajetória original, por translação Lanczos4 com borda replicada.
  Testar também em uma imagem congelada do primeiro quadro. Comparar RMSE,
  RMS e amplitude com os limites anteriores para janela de 480. Um erro
  baixo mede resposta incremental, sem reconstituir a cadeia óptica ou a compressão.
- **Referências e independência.** Na leitura seletiva de cada trecho de 480
  quadros do par e dos quatro ventiladores, verificar hashes, PTS e pixels C2
  contra CP01. Lucas–Kanade em regiões fixas (x,y,l,h), escolhidas em imagens
  CP01 sem consultar respostas dos estimadores. Na régua, ponta (1400,540,180,180),
  móvel junto à fixação (615,420,230,145), canto inferior do móvel (50,700,210,200),
  detalhe desfocado ao fundo (1640,260,120,140), batente inferior (1700,710,200,300).
  No ventilador, etiqueta (840,180,280,295), madeira esquerda (0,605,140,430),
  madeira direita (1715,80,175,960). A etiqueta é contraprova exploratória da
  estrutura, sem reabrir a carcaça excluída. Projetar em y para régua e na
  normal de S para ventilador, guardar componentes, perdas e fase no mesmo bin.
- Ajustar semelhança robusta por mediana de razões complexas entre pares de
  regiões de fundo separados por ≥100 px e mediana das translações, mínimo três
  regiões válidas. Comparar resíduos contra mera translação, informar rotação,
  mudança de escala, amplitude comum prevista e divergência entre referências.
  Falta de coplanaridade ou estabilidade conhecida impede compensação, mesmo com
  resíduo pequeno. Verificar se a perspectiva, paralaxe, sombras, leitura por
  linhas ou deformações são identificáveis. Nos seis vídeos de régua,
  verificar amostras CP01 para marcas, escala conhecida na direção da normal
  e coplanaridade. Sem esses dados, incerteza em mm indeterminada.
- **Interrupção.** Resultados descritivos apenas. Falta de RAM (monitor CP01),
  hash, sincronismo ou igualdade de pixels interrompe a releitura. Guardar tentativas
  incompletas, repetir apenas por motivo técnico em destino novo. Sem varrer janelas,
  parâmetros, classificações ou frequências. Sem EVM real ou liberação física.
  Saídas públicas agregadas, séries por quadro restritas ao diretório privado.
