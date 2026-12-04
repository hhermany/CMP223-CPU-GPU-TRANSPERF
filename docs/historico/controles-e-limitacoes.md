# Controles e limitações

## Controles possíveis sem root

- manter o código e o comando constantes;
- usar memória pinned em todas as campanhas comparáveis;
- fixar tamanhos, repetições, aquecimento e seed;
- alternar a ordem H2D/D2H;
- executar uma GPU por job;
- registrar driver, CUDA/ROCm, GPU, PCIe exposto, CPU e memória visíveis;
- usar o mesmo esquema de colunas do CSV independente do fabricante do acelerador (NVIDIA/AMD), para comparabilidade direta entre campanhas;
- usar `$SCRATCH` no PCAD para arquivos temporários.

## Informações observadas

- GPU, UUID e PCI Bus ID (identidade cruzada com `docs/historico/inventario-maquinas.md` — o job também registra
  `GPU_MODEL=` explicitamente no log, a partir de 2026-09-07, para conferência rápida sem abrir o
  manifesto);
- geração e largura PCIe expostas ao sistema convidado (via `nvidia-smi --query-gpu=pcie.link.*` no
  caminho NVIDIA, via `rocm-smi --showpcieinfo`/`lspci`/sysfs no caminho AMD — ambos os preflights, ver
  `scripts/gpu_transfer_preflight_nvidia.sh` e `scripts/gpu_transfer_preflight_rocm.sh`);
- **estado de ASPM (link power management) do link PCIe**, tentado a partir de 2026-09-07 via `lspci
  -vv`, campo `LnkCtl` (ex. "ASPM Disabled"/"ASPM L1 Enabled") — mas ver limitação confirmada abaixo:
  em teste real (`lunaris`, 2026-09-07) essa seção veio **vazia**, porque `lspci -vv` sem privilégio de
  root não expõe as capabilities estendidas do PCIe (`LnkCap`/`LnkSta`/`LnkCtl`) neste cluster. A
  captura autoritativa de geração/largura do link (não de ASPM) continua confiável — ver
  `pcie_confirmed` abaixo;
- **geração/largura PCIe autoritativa por bus_id real** (`manifest["pcie_confirmed"]` em
  `scripts/coletar_campanha.py`, a partir de 2026-09-07): lida via sysfs, endereçada pelo `pci_bus_id`
  que o próprio benchmark reportou no CSV — não pelo índice "0"/"1" que `nvidia-smi`/`rocm-smi` usam por
  padrão. Ver limitação confirmada abaixo sobre por que isso importa;
- **modo de persistência da GPU** (`nvidia-smi persistence_mode`, caminho NVIDIA) — afeta se o driver
  mantém contexto residente entre execuções, o que pode mudar a latência da primeira transferência;
- **processos concorrentes na GPU no momento da coleta** (`nvidia-smi --query-compute-apps`/
  `rocm-smi --showpids`) — verificação informativa de que a GPU não está sendo usada por outro
  processo, em vez de só presumir isso. **Atenção**: isso verifica só a GPU, não o nó inteiro —
  `--gres=gpu:1` sozinho reserva a GPU, mas **não** garante isolamento de CPU/memória/PCIe do
  resto do nó; ver "Limitação confirmada (2026-09-08)" abaixo sobre `--exclusive`;
- CPU e NUMA visíveis;
- memória e swap;
- virtualização;
- contexto Slurm;
- variáveis de visibilidade de dispositivo (`CUDA_VISIBLE_DEVICES`, `HIP_VISIBLE_DEVICES`,
  `ROCR_VISIBLE_DEVICES`) — registradas mesmo quando vazias, para as duas famílias de acelerador.

## Informações possivelmente indisponíveis

- slot físico e root port;
- topologia PCIe completa do host;
- placement físico de vCPU em pCPU;
- reserva de CPU/memória no hypervisor;
- carga de outras VMs ou jobs;
- nomes exatos de flag do `rocm-smi`/`amd-smi` podem variar entre versões do ROCm — o preflight AMD
  degrada para `lspci`/sysfs quando um campo específico não existe, em vez de falhar (ver comentário no
  topo de `scripts/gpu_transfer_preflight_rocm.sh`);
- **estado de ASPM via `lspci -vv` — confirmado indisponível sem root neste cluster** (smoke test real
  em `lunaris`, 2026-09-07: a seção `[pci_link]` do preflight voltou vazia, embora `lspci -s ... -nn`
  simples funcione normalmente). A hipótese de ASPM para a anomalia do `cidia` continua em aberto, mas
  não é mais verificável por essa via sem acesso root ao node — permanece como limitação documentada,
  não como dado coletado.

## Limitação confirmada (2026-09-07, teste real em `lunaris`): índice de GPU do preflight pode não corresponder à GPU que o benchmark de fato usa, em nodes com mais de uma GPU

No smoke test em `lunaris` (2 GPUs físicas no mesmo node), o preflight identificou a GPU via
`rocm-smi --showbus` (que lista a GPU de índice "0" do ponto de vista do `rocm-smi`, sem respeitar
necessariamente a alocação do Slurm) como bus `0000:03:00.0`. O benchmark, rodando na mesma alocação
Slurm logo em seguida, reportou no CSV `pci_bus_id=0000:43:00.0` — **uma placa física diferente**. Ou
seja, `rocm-smi`/`nvidia-smi` sem índice explícito podem enxergar as duas GPUs do node mesmo quando o
Slurm concedeu exclusividade de uma só, e a ordem de índice deles não é garantidamente a mesma que o
runtime HIP/CUDA escolhe internamente como "device 0".

Isso afeta potencialmente qualquer node com mais de uma GPU do inventário (`docs/historico/inventario-maquinas.md`):
`beagle` (2), `cidia` (2), `saude` (3) no lado NVIDIA; `blaise` (4), `hype4`/`hype5` (2 cada) no lado
Tesla; `lunaris` (2), `sirius` (1, não se aplica) no lado AMD. Isso inclui potencialmente as campanhas
já formais em `beagle` e `cidia` — **não temos como confirmar retroativamente se o preflight dessas
campanhas capturou a PCIe da placa certa**, e isso é uma nova hipótese (além de ASPM) para a anomalia
do `cidia` registrada em `analysis/resultados-comparativos.md`.

**Correção aplicada**: `scripts/coletar_campanha.py` agora captura a geração/largura PCIe de forma
autoritativa via sysfs, endereçada pelo `pci_bus_id` **real**, confirmado a partir do próprio CSV do
benchmark (`manifest["pcie_confirmed"]`) — não pelo índice de `nvidia-smi`/`rocm-smi`. Essa é a fonte
que deve ser usada em qualquer análise de PCIe daqui para frente; a leitura do preflight (que roda antes
do benchmark e por isso não pode saber ainda qual placa será usada) deve ser tratada como checagem
rápida/aproximada, não autoritativa, em nodes multi-GPU.

## Limitação confirmada (2026-09-07, testes reais em `hype5` e `draco1`): preflight não captura geração/largura PCIe em drivers NVIDIA mais antigos, mesmo em node com uma única GPU

Nos smoke tests e pilotos em `hype5` (Tesla K80, driver 450.248.02) e `draco1` (Tesla K20m, mesmo
driver), o preflight (`scripts/gpu_transfer_preflight_nvidia.sh`) não conseguiu capturar geração/largura
PCIe **de forma alguma** — nem via `nvidia-smi --query-gpu=pcie.link.*` (campos vieram `unavailable`),
nem via o fallback de sysfs do próprio preflight (`sysfs_path=unavailable`). Isso é diferente da limitação
já documentada para o `lunaris` (que era sobre qual GPU física é endereçada em nodes com mais de uma
GPU): aqui o problema apareceu mesmo com uma única GPU alocada pelo Slurm.

Causa provável (não totalmente confirmada, mas consistente com a evidência): nesses dois nodes,
`nvidia-smi` reporta o `pci_bus_id` com zeros à esquerda extras (ex. `00000000:83:00.0` no `hype5`,
`00000000:42:00.0` no `draco1`), um formato que não bate com o nome de diretório usado pelo sysfs do
kernel Linux (`/sys/bus/pci/devices/<bus_id>`, sem os zeros extras). O próprio benchmark, por outro lado,
sempre reportou o `pci_bus_id` corretamente formatado (`0000:83:00.0`, `0000:42:00.0`) — o mesmo padrão
já visto no `lunaris`.

**A correção já existente resolveu esse caso também**: como `scripts/coletar_campanha.py` endereça o
sysfs pelo `pci_bus_id` que o **benchmark** reportou (não o do preflight/`nvidia-smi`), a captura
autoritativa (`manifest["pcie_confirmed"]`) funcionou perfeitamente nos dois nodes — confirmando
`current_link_speed`/`current_link_width` reais (Gen3 x16 no `hype5`, Gen2 x16 no `draco1`), apesar de o
preflight não ter conseguido nada. Isso reforça que a captura via `pci_bus_id` do benchmark, adotada
originalmente por causa da ambiguidade de índice em multi-GPU (`lunaris`), também é a solução correta
para esse problema de formatação de bus-id em drivers mais antigos — dois problemas distintos, uma única
correção que cobre ambos.

A ausência desses dados no preflight não impede a campanha. Ela deve ser registrada no manifesto e considerada na interpretação. Os resultados caracterizam a configuração observada pelo job, não necessariamente toda a topologia física do host.

## Limitação confirmada e corrigida (2026-09-08): `--gres=gpu:1` não garante isolamento do nó em todas as partições

O checklist de pré-campanha (`docs/historico/checklist-pre-campanha.md`) apontava como pendente confirmar se cada
partição do PCAD garante isolamento de nó por padrão ou se depende de `--exclusive` no job. Essa
investigação foi feita rodando `scontrol show partition <nome> | grep -E "OverSubscribe|..."` para as 9
partições usadas neste projeto (as 5 NVIDIA "consumer", `lunaris`, `hype`, `shared` e `cidia`).

Resultado: **7 das 9 partições já têm `OverSubscribe=EXCLUSIVE` por padrão** (isolamento de nó garantido
pelo Slurm mesmo sem `--exclusive` explícito no job) — `beagle`, `poti`, `tupi`, `grace`, `lunaris`,
`hype`. **2 das 9 têm `OverSubscribe=NO`**: `cidia` e `shared` (esta última é a partição de `draco1`,
compartilhada entre `draco1-7`). Nessas duas, sem `--exclusive`, o Slurm pode alocar outro job de outro
usuário do laboratório no mesmo nó ao mesmo tempo — `--gres=gpu:1` reserva a GPU, mas não reserva CPU,
memória nem largura de banda do PCIe do resto do nó para uso exclusivo desta campanha.

**Correção aplicada**: `pcad/executar_campanha_pcad.py` agora inclui `#SBATCH --exclusive` em todo job
gerado, para qualquer partição — redundante mas inofensivo nas 7 partições que já eram exclusivas por
padrão, e fechando a lacuna real nas 2 que não eram. Campanhas de validação já concluídas em `cidia`
(`OverSubscribe=NO`, confirmado) foram coletadas **sem** essa diretiva — ver a quinta hipótese
adicionada à discussão da anomalia do `cidia` em `analysis/resultados-comparativos.md`. As campanhas em
`shared`/`draco1` (`hype5-formal`, `draco1-formal`) também foram coletadas sem `--exclusive`, mas
`draco1` não apresentou a mesma anomalia de variabilidade que `cidia` — a lacuna existia igualmente lá,
mas não temos evidência de que ela tenha se manifestado nos resultados.

Isso não invalida as campanhas já coletadas — os resultados continuam válidos como medições da
configuração real observada pelo job (não necessariamente isolada no nível de nó). É registrado aqui
como limitação conhecida dessas campanhas específicas e como correção para todas as campanhas futuras.
