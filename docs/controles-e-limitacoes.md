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

- GPU, UUID e PCI Bus ID (identidade cruzada com `docs/inventario-maquinas.md` — o job também registra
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
  `rocm-smi --showpids`) — verificação informativa de que a alocação exclusiva do Slurm
  (`--gres=gpu:1`) está de fato sendo respeitada, em vez de só presumir isso;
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

Isso afeta potencialmente qualquer node com mais de uma GPU do inventário (`docs/inventario-maquinas.md`):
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

A ausência desses dados não impede a campanha. Ela deve ser registrada no manifesto e considerada na interpretação. Os resultados caracterizam a configuração observada pelo job, não necessariamente toda a topologia física do host.
