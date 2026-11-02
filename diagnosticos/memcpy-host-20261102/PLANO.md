# A cópia pela CPU explica a banda paginável? Plano registrado antes da coleta (02/11/2026)

**Pergunta.** Com memória paginável, o driver copia os dados pela CPU entre a memória do usuário e um buffer
intermediário fixado, e o DMA move o buffer (NVIDIA, CUDA C++ Best Practices Guide). Se for assim, a banda paginável
de cada host deve depender da velocidade de cópia de memória de uma CPU (uma thread) naquele host.

**Medição** (`coletar.sbatch`, um job exclusivo por host, sem GPU na medição): cópia de 256 MiB entre dois buffers
já tocados (`dst[:] = src` em Python, que usa `memcpy`), 3 aquecimentos e 15 repetições, fixada na CPU 0 (a mesma da
campanha formal) e, nos hosts com dois soquetes, também na primeira CPU do nó NUMA da GPU. Resultado: mediana em GB/s
(bytes copiados / tempo).

**Previsões, com m = banda da cópia pela CPU 0 e β = banda fixada formal (256 MiB, K = 1), por direção:**
- **P1, cópia e DMA em série:** banda paginável ≈ 1 / (1/β + 1/m).
- **P2, cópia e DMA sobrepostos:** banda paginável ≈ min(β, m).
- **Critério:** um modelo é compatível se prevê a banda paginável formal a menos de 25% em pelo menos 7 dos hosts
  medidos, numa direção. Se nenhum for, a velocidade de cópia da CPU sozinha não explica a banda paginável.
- **P3, ordem:** a razão paginável/fixada cresce com m entre os hosts (correlação de postos de Spearman > 0).

**Hosts:** os disponíveis entre os onze (Poti2 está fora do ar). Exploratório; não altera a campanha formal.
