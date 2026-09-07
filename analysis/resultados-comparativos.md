# Resultados comparativos: campanhas formais nas máquinas do laboratório PCAD (5 NVIDIA + 1 AMD)

## Metodologia
- N=30 repetições nas 5 máquinas NVIDIA, **N=50 na máquina AMD (`lunaris`)**, warmup=5, seed=22301 — N decidido por um procedimento uniforme de duas etapas (projeção a partir de piloto curto + verificação da precisão real atingida a partir dos dados da própria campanha formal), detalhado em `docs/metricas.md`. **A precisão real atingida não é a mesma para todas as máquinas** — ver seção "Precisão real atingida (IC95%)" abaixo; em particular, o `cidia` não atinge a meta de 5% em 7 das 20 condições.
- Cada máquina corresponde a um job Slurm formal isolado (`jobs/pcad_transfer_formal.slurm`, gerado por `pcad/executar_campanha_pcad.py`), com `--gres=gpu:1` e partição dedicada (uma partição por nome de máquina física no cluster PCAD), com detecção automática de acelerador (NVIDIA/CUDA ou AMD/ROCm).
- Métrica: throughput (GB/s) de `cudaMemcpy`/`hipMemcpy` H2D e D2H, memória host pinned (`cudaMallocHost`/`hipHostMalloc`), tempo isolado via `std::chrono::steady_clock` (nenhuma alocação/kernel incluído na medição). Mesmo esquema de colunas de CSV para as duas famílias de acelerador.
- Dados brutos, proveniência completa (git commit, driver, topologia PCIe, `nvidia-smi`/`rocm-smi`, `lscpu`, checksums SHA-256) em `campaigns/<id>/manifest.json` para cada uma das 6 campanhas.
- Script de análise: `analysis/analisar_campanhas.py` (biblioteca padrão do Python apenas). Saída: `analysis/resumo_estatistico.csv` (inclui, por `(máquina, bytes, direção)`, a meia-largura do IC95% real e se a meta de 5% foi atingida) e `analysis/maquinas.json`.

## Precisão real atingida (IC95%)

Diferente de uma alegação única de "margem de segurança" calculada a partir de
um piloto de uma única máquina (prática anterior, corrigida em 2026-09-07 —
ver `docs/metricas.md`), a precisão de cada campanha formal é reportada aqui a
partir dos dados **reais** de cada máquina (N=30 nas NVIDIA, N=50 no AMD),
seguindo a prática recomendada por Georges, Buytaert & Eeckhout (2007) — ver
`docs/referencias.md`, referência 10.

| Máquina | Condições dentro da meta (5%) | Pior caso (meia-largura IC95%) |
|---|---:|---|
| beagle | 20/20 | 4,73% (bytes=1024, H2D) |
| poti2 | 20/20 | 4,53% (bytes=262144, D2H) |
| tupi3 | 20/20 | 3,16% (bytes=65536, H2D) |
| grace1 | 19/20 | 5,46% (bytes=65536, D2H) — limítrofe |
| **lunaris** (AMD, N=50) | 19/20 | 5,47% (bytes=65536, D2H) — limítrofe |
| **cidia** | **13/20** | **18,09%** (bytes=16384, H2D) |

O `cidia` é a única máquina cuja campanha formal não atinge a meta de precisão
em uma parcela relevante das condições (todas nos tamanhos menores, ≤65536
bytes) — consistente com a alta variabilidade já observada nesta máquina (ver
seção seguinte). Isso não invalida os dados coletados, mas significa que
comparações envolvendo o `cidia` nos tamanhos pequenos devem ser lidas com essa
imprecisão em mente, e não como uma medição igualmente confiável às demais
máquinas. O `lunaris` (AMD, N=50) confirma que a escolha de N=50 — maior que o
N=30 das NVIDIA, decidida a partir da projeção do piloto real dessa máquina —
foi bem calibrada: apenas 1 de 20 condições fica levemente acima da meta
(5,47% vs. 5% alvo, `bytes=65536, D2H`), no mesmo patamar do caso limítrofe do
`grace1` (5,46%), e nada perto da falha do `cidia`. Tabela completa por
condição em `analysis/resumo_estatistico.csv`.

## Achado principal: a configuração real do link PCIe explica a maior parte da variação de throughput de pico

| Máquina | GPU | Link PCIe real (medido via `nvidia-smi`/sysfs) | Teórico aproximado | H2D medido (256 MiB) | D2H medido (256 MiB) | Eficiência (H2D) |
|---|---|---|---:|---:|---:|---:|
| beagle | GTX 1080 Ti | **Gen2 x8** | ~4,0 GB/s | 3,18 GB/s | 3,41 GB/s | ~80% |
| cidia | RTX 2080 Ti | Gen3 x16 | ~15,75 GB/s | 7,20 GB/s | 7,84 GB/s | ~46% |
| poti2 | RTX 4070 | Gen4 x16 | ~31,5 GB/s | 23,90 GB/s | 26,31 GB/s | ~76% |
| tupi3 | RTX 4090 | Gen4 x16 | ~31,5 GB/s | 23,88 GB/s | 26,25 GB/s | ~76% |
| grace1 | L40S (CPU ARM Grace) | Gen4 x16 | ~31,5 GB/s | 26,51 GB/s | 26,30 GB/s | ~84% |
| **lunaris** (AMD) | Radeon RX 7900 XT | Gen4 x16 (16,0 GT/s x16, sysfs) | ~31,5 GB/s | **27,45 GB/s** | 27,54 GB/s | **~87%** |

O link PCIe real de cada GPU foi obtido automaticamente por campanha via `nvidia-smi --query-gpu=...,pcie.link.gen.current,pcie.link.width.current,...` (caminho NVIDIA) ou via leitura de sysfs endereçada pelo `pci_bus_id` real reportado pelo benchmark (caminho AMD, `manifest["pcie_confirmed"]` — ver `docs/controles-e-limitacoes.md`) — **não foi assumido a partir da especificação nominal da placa**. Isso revelou que o `beagle`, apesar de a GTX 1080 Ti suportar PCIe 3.0 x16, está fisicamente conectado a um link **Gen2 x8** nessa máquina do laboratório — a causa direta do throughput baixo observado, e exatamente o tipo de efeito de topologia física que motivou o pedido original do professor por medições em hardware real e diverso.

O `lunaris` (AMD, Gen4 x16 real) teve a **maior eficiência de pico de todas as 6 máquinas** (~87%, contra ~84% do `grace1` e ~76% das RTX 4070/4090) — um resultado que só pôde ser afirmado com confiança porque a geração/largura do link foi lida via sysfs endereçada pelo `pci_bus_id` real do benchmark (`0000:43:00.0`), não pelo índice ambíguo do preflight (`0000:03:00.0` — ver a limitação de índice de GPU documentada em `docs/controles-e-limitacoes.md`, que motivou essa correção).

## Observação não totalmente explicada: throughput anômalo no `cidia`

Apesar de o `cidia` ter um link PCIe nominalmente completo (Gen3 x16), sua eficiência de pico (~46-50%) ficou bem abaixo das demais máquinas com link "cheio" (76-84%). Além disso, nas 30 medições de H2D para o tamanho mais sensível a latência (1 KiB), os tempos variaram entre 3,3 ms e 15,8 ms (CoV = 41,9%) — ordens de magnitude maiores e muito mais instáveis do que nas outras 4 máquinas no mesmo tamanho (dezenas a poucas centenas de microssegundos, CoV entre 2% e 13%).

Hipóteses não confirmadas (não investigadas a fundo nesta rodada):
- Gerenciamento de energia do link PCIe (ASPM), causando re-treinamento do link entre transferências isoladas e não saturadas.
- Contenção de recursos com a segunda GPU RTX 2080 Ti presente no mesmo node (não utilizada nesta campanha, mas fisicamente compartilhando o mesmo root complex/chipset).
- Particularidade de topologia ou chipset específica dessa máquina do laboratório.
- **(adicionada em 2026-09-07)** O preflight pode ter capturado a geração/largura PCIe da GPU errada:
  `cidia` tem 2 GPUs físicas no mesmo node (ver `docs/inventario-maquinas.md`), e um teste real em
  outro node multi-GPU do cluster (`lunaris`, ver `docs/controles-e-limitacoes.md`) confirmou que o
  índice "0" que `nvidia-smi`/`rocm-smi` usam por padrão não é garantidamente a mesma placa física que
  o job de fato usou. Não temos como confirmar isso retroativamente para a campanha já executada no
  `cidia`.

Optamos por registrar esta observação como uma limitação em aberto, em vez de atribuir uma causa não verificada experimentalmente. Investigação adicional (isolar o node, checar uso concorrente da segunda GPU via `nvidia-smi`/`sacct` no momento exato da coleta, repetir a campanha em horário de baixa contenção) fica como trabalho futuro.

**Atualização (2026-09-07)**: tentamos adicionar captura direta das duas primeiras hipóteses acima —
não foi possível aplicar retroativamente às 5 campanhas já concluídas, porque a coleta delas é anterior
a essa mudança, e a captura de ASPM especificamente **se mostrou indisponível** num teste real (smoke
test em `lunaris`): `lspci -vv` sem privilégio de root não expõe os campos de ASPM neste cluster, então
essa hipótese permanece genuinamente em aberto, sem forma conhecida de verificação sem acesso root. Já a
quarta hipótese (índice de GPU errado) passou a ter uma correção real: `scripts/coletar_campanha.py`
agora captura a PCIe de forma autoritativa via sysfs, endereçada pelo `pci_bus_id` que o benchmark
realmente reportou no CSV, eliminando a ambiguidade de índice para campanhas futuras — ver
`docs/controles-e-limitacoes.md`. Uma repetição futura da campanha no `cidia` com essa captura corrigida
ajudaria a descartar (ou confirmar) a quarta hipótese, mesmo sem poder testar a de ASPM.

## Rastreabilidade

Cada linha do resumo estatístico é rastreável ao commit git e ao job Slurm exato que a gerou, via o campo `git.commit` e `campaign_id` no `manifest.json` de cada `campaigns/<id>/`:

| Máquina | Campaign ID | Job Slurm | Commit |
|---|---|---:|---|
| beagle | pcad-beagle-job819583_20260907T003123Z | 819583 | bcde1d2 |
| poti2 | pcad-poti2-job819587_20260907T014231Z | 819587 | d67edb5 |
| cidia | pcad-cidia-job819588_20260907T014340Z | 819588 | a2a14d3 |
| tupi3 | pcad-tupi3-job819589_20260907T014757Z | 819589 | c220166 |
| grace1 | pcad-grace1-job819597_20260907T020311Z | 819597 | 108edd8 |
| lunaris (AMD, N=50) | pcad-lunaris-job819647_20260907T160453Z | 819647 | 4fdfed5 |

## AMD/ROCm: campanha formal concluída (2026-09-07)

O suporte a GPUs AMD via ROCm/HIP está implementado no benchmark e no job Slurm (detecção automática de
acelerador — ver `docs/objeto-e-escopo.md`), foi validado em hardware real via smoke test em `lunaris`
(job 819607) e agora tem **campanha formal completa** (job 819647, N=50, 1000 medições, todas
`operation_status=OK`) — ver tabelas acima. Inventário completo de partições NVIDIA/AMD/"Tesla" em
`docs/inventario-maquinas.md`.

## Extensão pendente: nós "Tesla"

Nós de classe "Tesla" (NVIDIA datacenter — `blaise`, `hype5`, `draco1-7`, ver
`docs/inventario-maquinas.md`): sem nenhuma campanha (piloto ou formal) executada até o momento — único
fabricante/classe do inventário ainda sem dados reais. Quando essas campanhas existirem, a extensão desta
análise é mecânica: adicionar a nova entrada ao dicionário `FORMAL_CAMPAIGNS` em
`analysis/analisar_campanhas.py` e reexecutar o script — ele já gera `resumo_estatistico.csv` e
`maquinas.json` de forma agregada para qualquer conjunto de campanhas ali listado (incluindo a
verificação de precisão real/IC95%, com o `t` de Student correto para qualquer N), sem exigir mudança de
lógica, como já demonstrado ao adicionar o `lunaris`.
