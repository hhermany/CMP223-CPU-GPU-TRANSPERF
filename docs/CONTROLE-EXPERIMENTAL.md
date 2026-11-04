# Controle experimental: variáveis de resposta, fatores e parâmetros do ambiente

Documento de referência do estudo (atualizado em 02/11/2026). Responde, para cada variável que pode afetar o tempo de cópia: o que é, se foi manipulada, fixada ou só observada, como, e **onde está registrada em cada job**. A versão para máquinas, com os mesmos itens, é `workflow/variaveis-experimentais.json`. Terminologia de Jain (1991, cap. 16): variável de resposta, fatores (primários, manipulados), fatores secundários fixados e parâmetros que não podemos controlar.

**Restrição do ambiente:** o PCAD é compartilhado e não temos acesso administrativo nos nós. Nada que exija root foi ou será alterado: frequência e turbo da CPU, SMT, clocks e potência da GPU, NUMA balancing, THP, ASPM. Seguindo o ERAD 2020 (seção 1.2.3), esses parâmetros são **lidos e registrados em todo job**, antes e depois da coleta, e tratados como condição do ambiente nas conclusões.

## 1. Variáveis de resposta

| Variável | Definição | Registro |
|---|---|---|
| Tempo t (ms) | `std::chrono::steady_clock` no host, de depois de uma sincronização prévia até o fim de uma sincronização final, cobrindo as K cópias que dividem B | `transfer.csv`, coluna `elapsed_ms` |
| Banda efetiva (GB/s) | B/t, transformação do mesmo tempo | `transfer.csv`, `GBps` |
| Integridade | conteúdo copiado conferido fora da janela | `transfer.csv`, `integrity_status` (todas PASS) |

Estimandos: média por condição entre jobs das médias de job (principal) e média das medianas por job (secundário). Unidade amostral: o job (alocação Slurm); as N repetições dentro do job não são réplicas independentes.

## 2. Fatores primários (manipulados)

| Fator | Níveis | Como | Registro |
|---|---|---|---|
| B, volume | 1 KiB a 256 MiB, ×4 (10 níveis) | fatorial completo B × M × D × K = 160 condições por job | `transfer.csv` `bytes`; tabela `workflow/projeto-experimental-formal-condicoes.csv` |
| M, memória do host | pageable, pinned | idem | `host_memory` |
| D, direção | H2D, D2H | idem | `direction` |
| K, cópias que dividem B | 1, 4, 16, 64 | idem | `k` |
| Ordem das condições | permutação aleatória das 160 a cada repetição | `mt19937_64` com a semente do job + `std::shuffle`, no benchmark | `condition_order`; semente em `IDENTIFICACAO.json` e `registro-*.jsonl` |
| Afinidade NUMA (só CMP223-E3-NUMA) | `local` (CPU no nó da GPU), `cpu0` | ordem dos níveis sorteada por host (`scripts/gerar_projeto_numa.py`) | `result.json`: `numa_level`, `cpu_bound`, `cpu_bound_numa_node`, `gpu_numa_node` |

**Configuração (host):** 11 configurações, cada uma um sistema completo (GPU, CPU, enlace, driver, runtime); é fator de bloco, não manipulável isoladamente. Comparações entre hosts são entre sistemas.

**Verificado (02/11/2026, `analysis/repeticoes_formal.py`, `analysis/projeto_experimental.R`):** nos 442 jobs formais, as 13.260 repetições são permutações válidas de 1..160 e nenhuma ordem se repete; os 442 jobs realizados correspondem aos planejados, com as sementes do plano.

## 3. Fatores secundários fixados por nós

| Fator | Valor | Registro |
|---|---|---|
| Alocação | nó exclusivo (`--exclusive`), uma GPU, um job por vez por host (corrente `afterok`) | `slurm_environment.txt`, `registro-*.jsonl` |
| CPU do processo | uma CPU fixada por `sched_setaffinity`: a primeira permitida (CPU 0, nó NUMA 0) em todas as campanhas exceto a de afinidade NUMA | `result.json`: `cpu_bound`, `cpu_allowed_before` |
| GPU medida | dispositivo 0 do runtime, identificado pelo Bus ID | `transfer.csv` `pci_bus_id`; `gpu_identity.txt` |
| Instrumento | fontes `benchmark/v3/*` com SHA256 fixos (CUDA `ecf6d4…`, HIP `0464fa…`), protocolo `completion-sync-v3-integrity`, compilados no nó com `-O3` | `IDENTIFICACAO.json` `source_sha256`, `binary_sha256`; `compile.command.json` |
| Aquecimento | 5 execuções por condição antes das medidas | plano (`warmup`) |
| N | 30 repetições por condição e job | plano; contagem conferida pelo worker |
| Rastreamento | desligado (`CMP223_TRACE` removido do ambiente) | worker |
| Análise | R 4.5.2 do pack Guix 832008; Python 3 com biblioteca padrão | logs `render-*.log` |

## 4. Parâmetros do ambiente não controláveis (sem root): registrados

Valores lidos antes de cada job (`state-before.json`, `gpu_identity.txt`), resumidos em `manuscript/etapa3-formal/distribuicao/controles-hosts.csv` (por host) e `controles-por-job.csv` (por job). **Nenhum valor variou entre os jobs formais de um mesmo host.**

| Parâmetro | Recomendação do ERAD 2020 | Valor observado na campanha formal |
|---|---|---|
| Governor de frequência da CPU | fixar na máxima | `performance` em todos (Beagle não expõe cpufreq) |
| Turbo/boost | desligar | ligado (`boost=1`) em todos que expõem o controle; Beagle não expõe; Grace2 com `boost=0` |
| SMT (hyperthreading) | desligar | ativo em todos, exceto Grace2 (sem SMT) |
| NUMA | detectar e fixar política | GPU no nó 1 em cidia, hype5, draco3 e grace2 (CPU usada no nó 0); efeito medido na campanha CMP223-E3-NUMA |
| NUMA balancing automático | — | ligado em beagle, blaise, cidia, draco3 e grace2; desligado nos demais |
| Transparent huge pages | — | `always` (defrag `madvise`) em todos |
| ASPM do PCIe | — | política `default` em todos |
| Clocksource | — | `tsc` (Grace2: `arch_sys_counter`) |
| GPU NVIDIA: persistência e P-state | — | persistência ligada, P0 em todos; clocks e potência da GPU não fixados (exigiria root) |
| Enlace PCIe | — | atual e máximo por host na Tabela de ambiente; lido fora das cópias (uma GPU ociosa da Cidia aparece em Gen1 com máximo Gen3) |
| Versões | — | driver, runtime, compilador e kernel por host na Tabela de ambiente (`analysis/tabela_ambiente.py`) |
| Temperatura, clock e potência da GPU | — | uma vez, ao fim de cada job (`gpu_identity.txt`, consultas `nvidia-smi`/`amd-smi`), não durante as cópias; os `state-*.json` (antes e depois) têm só o estado da CPU e do nó (correção de 04/11/2026) |
| Carga e memória do nó | — | `state-*.json` (loadavg, pressure, meminfo); nas campanhas de diagnóstico, também vmstat, buddyinfo e numastat (`diag-*.json`) |

## 5. Efeitos do ambiente já identificados ou em teste

| Efeito | Evidência | Situação |
|---|---|---|
| Enlace PCIe limita a banda | Beagle em Gen2 ×8 entrega 3,2 GB/s; a mesma GPU no Saude, em Gen3 ×16, 12 GB/s | relatado (resultado e recomendação ao PCAD) |
| Afinidade NUMA | GPU no nó oposto à CPU usada em 4 hosts; Cidia satura em 7,3 GB/s em Gen3 ×16 | experimento CMP223-E3-NUMA em curso, previsão registrada antes |
| Alocação lenta no Lunaris | job 833832, só pageable D2H, dependente do tamanho de cada cópia (≤ 256 KiB) | diagnóstico CMP223-E3-LUNDIAG em curso |
| Picos raros dentro do job | 0,1% a 0,3% das repetições acima de 1,5 vez a mediana do job | motiva a mediana por job como estimando secundário (`fig-distribuicao.pdf`) |
| Estabilidade entre datas | replicação 5 jobs por host em 01–02/11 | campanha CMP223-E3-REPL em curso |
| Instrumento | medidor independente por eventos da GPU | campanha CMP223-E3-XVAL em curso |

## 6. Onde está cada registro (por job)

`results/<host>/<campanha>_<host>_i<NN>_job<ID>_<UTC>/` e o pacote `archives/<host>/*.tar.gz` (+ `.sha256`), com entrada em `registro-*.jsonl`:

- `IDENTIFICACAO.json`: campanha, fase, host, índice, semente, job Slurm, horários, SHA256 do plano, do worker e da fonte, status.
- `result.json`: CPU fixada e permitida, nível NUMA quando houver, SHA256 do binário e do CSV, controles do plano.
- `campaigns/<id>/transfer.csv`: as medições (uma linha por repetição e condição, com `condition_order` e `pci_bus_id`).
- `campaigns/<id>/manifest.json`, `state-before.json`, `state-after.json`: ambiente lido antes e depois.
- `campaigns/<id>/gpu_identity.txt`, `pcie_query.txt`, `gpu_topology.txt`, `pci_devices.txt`, `numa.txt`, `cpu_topology.txt`, `memory.txt`, `uname.txt`, `nvcc_version.txt`/`hipcc_version.txt`, `native-linked-libraries.txt`, `slurm_environment.txt`.
- Campanhas com `diagnostics: true`: `diag-before.json` e `diag-after.json`.
- Dentro do pacote de cada job: `compile.stdout/.stderr`, `collect.stdout/.stderr`, `benchmark.stderr`, `*.command.json` (comando, código de retorno, duração) e o `.stderr` de cada coleta de ambiente.
- Fora do pacote (escritos pelo Slurm depois do job): `logs/<host>-<job>_<índice>.out/.err` e `logs/corrente-<host>.log` (submissões encadeadas). Arquivados em `reproducibility/evidence-archives/logs-slurm-todas-campanhas-20261102.tar.gz` (+ `.sha256` e inventário CSV com SHA256 de cada arquivo). Em 02/11/2026: 1.582 arquivos; só 3 `.err` não vazios, os três eventos conhecidos (tempo esgotado da confirmação N = 100 na Cidia e os dois testes de SIGTERM no Lunaris). **Reempacotar ao fim das campanhas em curso.**

## 7. Como regenerar

```bash
# no PCAD, raiz de ~/cmp223-etapa3
R=~/cmp223-etapa3-runs
sbatch --qos=medium --partition=shared --exclude=bali2 --wrap "python3 analysis/repeticoes_formal.py --formal $R/formal-20261028 --out manuscript/etapa3-formal/distribuicao"
sbatch workflow/rscript-guix.sbatch analysis/projeto_experimental.R workflow/campanha-formal-etapa3-20261028.json workflow $R/formal-20261028/registro-*.jsonl
sbatch --qos=medium --partition=shared --exclude=bali2 --wrap "python3 analysis/tabela_ambiente.py --formal $R/formal-20261028 --csv manuscript/etapa3-formal/ambiente/ambiente-hosts.csv --tex report/tabelas/ambiente.tex"
```

## Não observável sem acesso administrativo (registrado em 02/11/2026)

| Item | Por que importa | Situação |
|---|---|---|
| MaxPayload e MaxReadReq do PCIe (GPU e porta raiz) | Podem limitar a banda de DMA | `lspci -vvv` como usuário responde `Capabilities: <access denied>` (diagnóstico do Cidia) |
| Modo do IOMMU na BIOS | Tradução DMA (`DMA-FQ`) pode custar banda | Só o tipo do grupo é legível em `/sys`; ativo em Beagle, Draco3, Cidia, Lunaris e Sirius |
| Frequência do *uncore* | Afeta a vazão de E/S nos Xeon | Exige MSR (root) |

Tratamento: registrado como limite; pedido de leitura aos administradores do PCAD, a título informativo.
