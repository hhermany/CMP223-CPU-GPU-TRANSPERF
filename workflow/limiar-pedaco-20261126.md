# Plano: teste confirmatório do limiar de tamanho de pedaço (registrado antes da coleta, 26/11/2026)

## Por que

A investigação dos resíduos (`docs/INVESTIGACAO-RESIDUOS-20261126.md`) mostrou que o custo de cada chamada depende do
tamanho do pedaço c = B/K. A forma se repete entre campanhas e não acusa o experimento. O que falta é a causa: hoje ela
é "compatível com" a troca de caminho do driver NVIDIA em 24 KiB (Yan, Karlin e Grant, 2026). A grade da campanha só
tem pedaços em potências de 4 (16 KiB e 64 KiB em volta do limiar), então não localiza o degrau. Este teste localiza o
degrau e testa a causa. Não substitui nem corrige a campanha 3.

## Desenho

- **Fator:** tamanho de uma única cópia c, com K = 1, nos valores
  8, 12, 16, 20, 24, 28, 32, 40, 48 e 64 KiB (`--sizes`, em bytes).
- **Fixos:** memória pinned e pageable, H2D e D2H, N = 30, 5 aquecimentos por condição, ordem embaralhada por semente
  registrada, processo na CPU 0 (como na campanha).
- **AMD (Sirius e Lunaris):** fator a mais, `HSA_ENABLE_SDMA` = 1 (padrão) ou 0 (desliga os motores de DMA da ROCm),
  alternado dentro do mesmo job (blocking) e em ordem alternada a cada par.
- **Hosts:** NVIDIA Cidia, Grace2, Saude e Tupi4 (gerações e drivers diferentes); AMD Sirius e Lunaris.
  - Poti2 só se o nó voltar.
  - Os demais hosts NVIDIA (Beagle, Draco3, Blaise, Hype5) ficam de fora: GPUs antigas, para as quais não há fonte
    sobre o mecanismo; incluí-los só se o resultado nos 4 primeiros pedir.
- **Jobs:** 5 por host, código `benchmark/v3` (o mesmo da campanha 3), sementes 4200000 + índice.

## Previsões e regras de decisão (fixadas antes)

- **P1 (NVIDIA):** em pinned H2D, o tempo de uma cópia menos c/β (β da campanha 3) muda de patamar entre 16 e 32 KiB.
  Critério: diferença entre as médias de pedaços vizinhos, com IC95% entre jobs, maior que zero só num par vizinho
  dentro de 16–32 KiB, e esse salto maior que qualquer outro salto entre vizinhos.
  - Se P1 se confirmar em 3 ou 4 dos hosts NVIDIA: o texto passa de "compatível com" para "confirma o limiar".
  - Se não se confirmar: o texto diz que o limiar descrito não aparece nos nossos hosts, e a causa fica em aberto.
- **P2 (AMD):** com `HSA_ENABLE_SDMA=0`, o degrau de custo por chamada entre 16 e 64 KiB desaparece (diferença entre 16
  e 64 KiB com IC incluindo zero). Com `HSA_ENABLE_SDMA=1`, aparece, como na campanha 3.
  - Se P2 se confirmar: o degrau AMD é a troca entre cópia por kernel e motor de DMA.
  - Se não se confirmar: a causa AMD fica em aberto.
- **Nenhum resultado deste teste muda a campanha 3, o ranking ou o modelo corrigido.** Ele só muda a força da frase
  sobre a causa.

## Execução e análise

- Script: `scripts/limiar_pedaco.sbatch` (por host).
- Análise: `analysis/limiar_pedaco.R`, escrita antes dos resultados (saída em
  `dados/campanhas/limiar-pedaco-20261126/`).
