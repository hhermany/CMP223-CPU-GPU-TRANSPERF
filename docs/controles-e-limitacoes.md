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
- **estado de ASPM (link power management) do link PCIe**, a partir de 2026-09-07: `lspci -vv`, campo
  `LnkCtl` (ex. "ASPM Disabled"/"ASPM L1 Enabled"). Adicionado especificamente porque é a principal
  hipótese não verificada para a anomalia de throughput observada no `cidia` (ver
  `analysis/resultados-comparativos.md`) — reentreinamento de link por ASPM entre transferências
  isoladas e não saturadas explicaria tempos mais instáveis em tamanhos pequenos. As 5 campanhas NVIDIA
  já executadas são anteriores a essa captura e não têm esse dado; campanhas novas (incluindo a
  primeira em AMD) já terão;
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
  topo de `scripts/gpu_transfer_preflight_rocm.sh`).

A ausência desses dados não impede a campanha. Ela deve ser registrada no manifesto e considerada na interpretação. Os resultados caracterizam a configuração observada pelo job, não necessariamente toda a topologia física do host.
