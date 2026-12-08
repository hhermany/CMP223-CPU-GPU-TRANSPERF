# Cola da apresentação (gerada pelo build; não editar)

Gerada por `scripts/gerar_cola.py` a partir de `entrega-e3/tabelas/numeros.csv` a cada `sbatch entrega-e3/construir.sbatch`.
Não editar `entrega-e3/COLA-APRESENTACAO.md`: editar `entrega-e3/cola/COLA-template.md`. Base: campanha 3
(22/11/2026 a 24/11/2026), jobs aprovados, salvo onde dito. Números entre colchetes vêm de diagnósticos fora do build,
com a fonte ao lado.

## Host mais rápido em cada faixa de tamanho (pinned e pageable, CPU→GPU e GPU→CPU, uma chamada)

- Pinned: Poti2 de 1 KiB a 64 KiB; Tupi4 em 256 KiB; Grace2 de 1 MiB a 16 MiB; Sirius de 64 MiB a 256 MiB.
- Pageable: Poti2 de 1 KiB a 64 KiB; Tupi4 em 256 KiB; Poti2 em 1 MiB; Grace2 de 4 MiB a 64 MiB; Lunaris em 256 MiB.
- GPU→CPU, pinned: Poti2 de 1 KiB a 256 KiB; Lunaris de 1 MiB a 256 MiB. GPU→CPU, pageable: Poti2 de 1 KiB a 16 KiB; Tupi4 em 64 KiB; Lunaris de 256 KiB a 1 MiB; Tupi4 em 4 MiB; Sirius em 16 MiB; Lunaris de 64 MiB a 256 MiB.

- 1 KiB: Poti2 em 3,60 µs. 1 MiB: Grace2 em 49,22 µs. 256 MiB: Sirius em 9,59 ms (28,0 GB/s).
- **Por quê:** em cópias pequenas manda o custo fixo de cada chamada; nas grandes, a largura do enlace.
- **As AMD são o extremo:** as mais lentas em 1 KiB (40,6 a 41,7 µs) e as mais rápidas em 256 MiB.
- **Nas 160 condições, quem é 1º:** Poti2 em 86, Grace2 em 23, Lunaris em 23, Tupi4 em 16, Sirius em 12. Nunca lideram: Beagle, Draco3, Blaise, Cidia, Hype5, Saude.
- **O 1º se distingue do 2º?** Em 134 das 160 condições, sim (Welch com Holm nos 55 pares); nas outras 26, a diferença não foi detectada (não é empate).

## Slide por slide: a frase e o número

| Slide | Frase | Número na ponta da língua |
|---|---|---|
| 1 | Pergunta da proposta; tabela com o host mais rápido por memória, direção e faixa de tamanho, e onde a diferença para o 2º não foi detectada. | as faixas acima |
| 2 | 11 hosts, 160 condições sorteadas a cada repetição, 30 vezes por job; a réplica é o job. | de 9 a 115 jobs aprovados por máquina, dimensionados por piloto; 485 jobs, 14.550 ordens, todas distintas |
| 3 | Regras R1 e R2 no fim de cada job, por conta, sem inspeção visual. | 57 de 485 reprovados (11,8%) e repostos; meta de ±5% em 1.751 de 1.760 combinações |
| 4 | Tempo de cada host em 4 KiB, 1 MiB e 256 MiB, com IC95%. | Poti2 3,60 µs em 1 KiB; Sirius 9,59 ms em 256 MiB |
| 5 | t = Σₛ [B/K ∈ s]·(fₛ + (K−1)·nₛ) + B/β(B): custo da primeira chamada e de cada chamada seguinte pelo tamanho do pedaço, bytes divididos pela banda (nós em 1, 4, 16 e 64 MiB). | erro mediano de 0,72% nos jobs fora do ajuste (v4: 0,92%), contra 5,1% do modelo de 3 parâmetros e 19,1% da ANOVA |
| 6 | Diferenças no mesmo job: pageable − pinned e K chamadas − 1. | pinned economiza de 2,63 a 49,5 ms em 256 MiB (CPU→GPU); nas cópias pequenas a pageable é mais rápida por 0,16 a 1,51 µs; dividir 1 KiB em 64 chamadas custa de 207 µs a 1,31 ms a mais |
| 7 | Seis dificuldades, cada uma com a solução e o arquivo. | |
| 8 | Quantas condições cada host lidera por faixa de tamanho, recomendações e o comando que refaz tudo. | `sbatch entrega-e3/construir.sbatch` |

## Perguntas prováveis e a resposta curta

- **"Por que o eixo começa em zero?"** Com a origem fora do zero, a diferença entre máquinas parece maior ou menor do que é (Aula 19, Jain).
- **"Por que não usou razão?"** Uma razão muda de conclusão conforme a referência (Aula 2); as comparações são pela diferença no mesmo job (Aula 21, blocking).
- **"Por que média e não mediana?"** O tempo total das cópias soma, e o histograma veio antes. A mediana vai ao lado: o líder é o mesmo nas duas em 157 de 160 condições.
- **"E os jobs reprovados?"** Ficam guardados. Com todos os jobs, o líder é o mesmo em 159 de 160 condições.
- **"Por que dois picos?"** 250 de 1760 combinações têm dois picos. Em 96, o pico depende da cópia feita logo antes (Tupi4, 64 KiB, pageable, GPU→CPU, K = 1: 3,2 µs mais rápida depois de uma cópia grande); em 30, cada job fica num pico; em 10, o tempo deriva no job; em 114 não achei associação (59 no Hype5). A ordem é sorteada, então a média não tem viés; a causa física não foi testada.
- **"O modelo funciona?"** t = Σₛ [B/K ∈ s]·(fₛ + (K−1)·nₛ) + B/β(B), escolhido por protocolo registrado depois de uma análise exploratória que já tinha visto um modelo da mesma família nos jobs pares (1.211 candidatos, validação cruzada repetida em outra campanha, 1 EP pareado): confirmação condicionada, não cega. É o melhor candidato dentro da grade e do protocolo registrados e está na borda da grade (9 classes ou um nó a mais erram centésimos de ponto a menos, avaliados depois). Prevê os jobs que não entraram no ajuste com erro mediano de 0,72% (0,7% NVIDIA, 1,5% AMD; 1,0% na campanha de 28/10); o pior caso é Lunaris pageable GPU→CPU (2,3%). O tamanho B explica 76,0% da variação, K 10,8%, B×K 5,6% e o host 3,8%. Exemplo: Poti2, pinned, CPU→GPU, pedaços de até 2 KiB: primeira chamada 3,6 µs, cada seguinte 3,3 µs; pedaços de 16 MiB ou mais: 23,1 e 4,6 µs. A causa do degrau não foi confirmada.
- **"O relógio pesa na medida?"** Medido nos 11 hosts: um par de leituras do `steady_clock` custa de 9 a 57 ns, contra 3,4 µs da menor cópia medida (no máximo 1,7% dela).
- **"O projeto do experimento está no código?"** Sim: `entrega-e3/R/projeto.R` gera as 160 condições e os 442 jobs do plano, e confere no build as sementes dos 485 jobs realizados (43 reposições) e as 14.550 ordens.
- **"Por que prender o processo numa CPU?"** No Grace2, a cópia pageable GPU→CPU de 256 MiB leva 11,2 ms com a CPU do nó NUMA da GPU e 24,5 ms com a CPU 0.
- **"Por que a Beagle é tão lenta?"** A GPU medida está num slot Gen2 de 8 lanes: 3,2 contra 12,0 GB/s da Saude, com a mesma GPU. [A outra GPU do mesmo nó, num slot de 16 lanes, entrega 6,22 GB/s: `docs/ACHADOS-E3.md`, B13.]
- **"E a Cidia?"** Entrega 7,3 GB/s em Gen3 ×16. Placa, slot, enlace e afinidade foram descartados. [Um kernel lendo a memória do host chega a 11,7 GB/s pelo mesmo enlace: `docs/ACHADOS-E3.md`, B11.] O limite está no motor de cópia; o resto só com os administradores.
- **"Que ferramentas usou?"** CUDA/HIP (benchmark), Slurm (todos os jobs), Guix (todo o R), R/tidyverse, RMarkdown (caderno), Python só com a biblioteca padrão, Git e LaTeX. Snakemake e Nix ficaram na Etapa 1.
- **"Usou IA?"** Sim, Claude Code e ChatGPT/Codex, em autonomia supervisionada: cada resultado em commit, nenhum número sem script; a interpretação e as decisões são minhas (seção 9 do relatório).
