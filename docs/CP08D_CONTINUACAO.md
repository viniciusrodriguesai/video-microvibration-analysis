# Fortaleza · CP08D interrompido em 14/12/2026

> Registro histórico da interrupção. A retomada e a decisão final local
> estão no [parecer CP08D](cp08d.md). Publicação pendente de aprovação.

**Progresso estimado de 50% da investigação.** O objetivo é recuperar evidências
das dez gravações e buscar a maior nota defensável na rubrica original, sem
alterar os critérios. A última avaliação concluída é [CP08C](cp08c.md),
79,75/100. Não houve reavaliação final nem início do Prompt 09.
As revisões desta fase são simulações por IA.

## O que ficou pronto

O [protocolo congelado](cp08d-protocol.md) vincula as três frentes de campo
e os ensaios numéricos. A pasta pública é [fortaleza_08d](evidencias/fortaleza_08d/).
Os diretórios locais abaixo ficam em `outputs/fortaleza_08d/` e são ignorados pelo Git.

| Frente | Evidência e resultado | Limite |
|---|---|---|
| A/B · tempo | [Matriz dos dez originais](evidencias/fortaleza_08d/tempo/matrix.csv), tabelas de tempo, trilhas e variantes em `tempo-a2`. 32.533 correspondências. A tentativa `tempo-a1` parou ao comparar a duração do filme e a do vídeo de E7271. A segunda separou as durações. | O marcador de reprodução e os PTS não determinam o relógio de aquisição. G1 físico bloqueado. |
| B/C · imagem | [Sintéticos](evidencias/fortaleza_08d/imagem/synthetic.csv) de `imagem/syn`. 28 condições nominais passaram. Seis desafios com sombra produziram movimento aparente em repouso. As inscrições longitudinais da régua não calibram a normal da borda. | Sem conversão para mm. Releitura real interrompida. |
| D · sinais | [Triagem](evidencias/fortaleza_08d/sinais/screen.csv), espectros, ajustes, coerência e dois gráficos em `sinais`, derivados de `sinais/d2-01`. 73 de 75 séries processadas, duas exclusões na carcaça de V7280. Conferidos 132 contrastes. | O pico da régua persiste em 20 Hz de arquivo. Coincidência entre suporte e pás não identifica causa, fundamental ou RPM. G3 exploratório. |
| E/G · matemática | [21 contrastes](evidencias/fortaleza_08d/matematica/fronteiras.csv) de `math01`, impulso, matrizes espaciais e projeção por Bessel. As sete condições prospectivas com guardas simétricas de 240 e 480 quadros passaram. Pior diferença relativa de 0,2083%. O estático limpo usou o teste absoluto. | Resultado sintético. A continuação constante não resolveu os seis contrastes mensuráveis com guardas antigas. Persistem as reprovações reais de 1,1890% e 4,7388% e a sintética de 2,7695%. |
| H · software | Em `src/ingest.py`, `measurement.py` e `spectral.py`, corrigidas perdas de máscaras, conversões complexas e energia não representável. Em `red`, oito falhas antes da correção. Em `green`, 87 testes direcionados passaram. Em `red-math` e `green-math`, três testes antes e depois da implementação, todos passaram no final. | Testes em `tests/test_cp08d.py` e `tests/test_cp08d_numerics.py`. Instalação em `clean` interrompida. Sem regressão completa local do CP08D. Os 255 testes externos eram de `63a3894`. |

## Retomada somente após autorização

1. **Primeira ação** — conferir os arquivos locais `imagem/readback/R7273_central.csv`
   e `R7273_tardia.csv` quanto a completude e vínculo com CP01. Faltam os selos
   finais `inventory.csv` e `readback.json`. Em [readback.py](evidencias/fortaleza_08d/imagem/readback.py),
   preparar retomada em pasta inédita somente para janelas ausentes ou incompletas.
   Não sobrescrever a primeira tentativa. Reutilizar os resultados fechados.
2. Concluir C com [auxiliary.py](evidencias/fortaleza_08d/imagem/auxiliary.py) e o protocolo de imagem.
   Verificar geometria, piso transferível, luz e translação comum. Sem evidência física,
   interromper a alegação correspondente. G6 segue bloqueado. F não executada.
   Não amplificar em campo sem todos os pré-requisitos, inclusive 1% em ambos.
3. Preservar G0 e G1 de arquivo com ressalvas, G2/G4/G5 nos domínios anteriores.
   G7/G8 pendentes. Finalizar instalação isolada em pasta nova, T00 e uma única
   regressão completa no fechamento. Consolidar revisão adversarial, rastreabilidade,
   parecer e rubrica em `docs/cp08d.md`. Não contabilizar produtos acadêmicos pendentes.

## Git e privacidade

Na interrupção, `main` estava cinco commits à frente de `origin/main` em
`63a3894`. CP08C inclui `788308e`, `07d59ce` e `cb4e225`. O CP08D começou com
`822f713` (protocolos) e `dfbcdec` (correções). O commit deste documento reúne
os scripts, gráficos e tabelas agregadas então disponíveis nas subpastas
`tempo`, `imagem`, `sinais` e `matematica`, além do teste numérico. Para localizar
o checkpoint, usar `git log -1 --diff-filter=A --format=%H -- docs/CP08D_CONTINUACAO.md`.
Originais, séries por quadro, caches, ambiente e tentativas incompletas ficam locais.
