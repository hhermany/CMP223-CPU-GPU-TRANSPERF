#!/usr/bin/env bash
# Preflight AMD/ROCm — espelha scripts/gpu_transfer_preflight_nvidia.sh na
# estrutura e no conjunto de informações coletadas, trocando nvidia-smi por
# rocm-smi e mantendo lspci/sysfs (independentes de fabricante) como a fonte
# de PCIe caso os campos de rocm-smi não estejam disponíveis nesta versão.
#
# NAO VERIFICADO EM HARDWARE REAL: os nomes exatos de flag do rocm-smi variam
# entre versões do ROCm (algumas usam --showbus/--showproductname, versões
# mais novas migraram funcionalidade para `amd-smi`). Este script tenta as
# variantes mais comuns e degrada para "unavailable" em vez de falhar quando
# uma flag não existe — mas a primeira execução em um nó AMD real do PCAD deve
# conferir a saída linha a linha contra `rocm-smi --help` (ou `amd-smi --help`
# se for essa a ferramenta instalada) e corrigir os nomes de campo abaixo se
# necessário, análogo ao que foi feito para nvidia-smi em 2026-09.

set -euo pipefail

DEVICE_INDEX="${1:-0}"

ROCM_TOOL=""
if command -v rocm-smi >/dev/null 2>&1; then
  ROCM_TOOL="rocm-smi"
elif command -v amd-smi >/dev/null 2>&1; then
  ROCM_TOOL="amd-smi"
else
  echo "ERROR: nem rocm-smi nem amd-smi encontrados" >&2
  exit 2
fi

echo "preflight=cmp223_gpu_transfer_rocm"
echo "timestamp=$(date --iso-8601=seconds)"
echo "hostname=$(hostname)"
echo "device_index=$DEVICE_INDEX"
echo "rocm_tool=$ROCM_TOOL"

GPU_NAME="unknown"
GPU_BDF=""

if [[ "$ROCM_TOOL" == "rocm-smi" ]]; then
  # -Eio (case-insensitive): a saida real do rocm-smi usa "Card Series:"
  # (S maiusculo) - confirmado em teste real no lunaris em 2026-09-07. Um
  # grep sensivel a caixa aqui simplesmente nao casava nada e devolvia
  # gpu_name=unknown mesmo com a GPU identificada corretamente pelo comando.
  GPU_NAME="$(rocm-smi --showproductname 2>/dev/null | grep -m1 -Eio 'Card series:.*' | sed -E 's/[Cc]ard [Ss]eries:[[:space:]]*//' || true)"
  GPU_BDF="$(rocm-smi --showbus 2>/dev/null | grep -m1 -Eo '[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-9]' || true)"
else
  GPU_NAME="$(amd-smi list 2>/dev/null | grep -m1 -Eo 'ASIC:.*' | sed 's/ASIC:[[:space:]]*//' || true)"
  GPU_BDF="$(amd-smi list 2>/dev/null | grep -m1 -Eo '[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-9]' || true)"
fi

echo "gpu_name=${GPU_NAME:-unknown}"
echo "gpu_bus_id=${GPU_BDF:-unknown}"

echo
echo "[gpu_identity_raw]"
if [[ "$ROCM_TOOL" == "rocm-smi" ]]; then
  rocm-smi --showproductname --showuniqueid --showdriverversion 2>/dev/null || echo "rocm-smi identity query failed"
else
  amd-smi static 2>/dev/null || echo "amd-smi static query failed"
fi

echo
echo "[gpu_pcie_raw]"
if [[ "$ROCM_TOOL" == "rocm-smi" ]]; then
  rocm-smi --showpcieinfo 2>/dev/null || echo "rocm-smi --showpcieinfo indisponivel nesta versao (ver lspci/sysfs abaixo)"
else
  amd-smi metric --pcie 2>/dev/null || echo "amd-smi metric --pcie indisponivel nesta versao (ver lspci/sysfs abaixo)"
fi

# lspci e sysfs sao independentes de fabricante: usados como fonte primaria de
# geracao/largura PCIe quando a ferramenta especifica de vendor nao expoe isso
# de forma direta, e como checagem cruzada quando expoe.
if [[ -n "$GPU_BDF" ]]; then
  GPU_BDF_SHORT="${GPU_BDF#0000:}"
  GPU_SYSFS="/sys/bus/pci/devices/0000:${GPU_BDF_SHORT}"
  if [[ ! -d "$GPU_SYSFS" ]]; then
    GPU_SYSFS="/sys/bus/pci/devices/$GPU_BDF"
  fi

  echo
  echo "[pci_device]"
  lspci -s "$GPU_BDF_SHORT" -nn 2>/dev/null || true

  echo
  echo "[pci_link]"
  # Inclui LnkCtl (sem o "2") propositalmente: e ali, nao em LnkCtl2, que o
  # lspci reporta o estado de ASPM (ex. "ASPM Disabled" / "ASPM L1 Enabled").
  # ASPM e a principal hipotese nao verificada para a anomalia de throughput
  # observada no cidia, NVIDIA (ver analysis/resultados-comparativos.md) -
  # capturar isso tambem no caminho AMD, desde a primeira campanha de validação,
  # evita o mesmo ponto cego que so foi percebido depois nas campanhas NVIDIA.
  lspci -s "$GPU_BDF_SHORT" -vv 2>/dev/null |
    grep -E \
      '^[[:space:]]*(LnkCap|LnkSta|LnkCtl:|LnkCtl2|DevCap|DevCtl2|Physical Slot|NUMA node)' \
    || true

  echo
  echo "[pci_sysfs]"
  if [[ -d "$GPU_SYSFS" ]]; then
    echo "sysfs_path=$(readlink -f "$GPU_SYSFS")"
    echo "numa_node=$(cat "$GPU_SYSFS/numa_node" 2>/dev/null || echo unknown)"
    echo "current_link_speed=$(cat "$GPU_SYSFS/current_link_speed" 2>/dev/null || echo unknown)"
    echo "current_link_width=$(cat "$GPU_SYSFS/current_link_width" 2>/dev/null || echo unknown)"
    echo "max_link_speed=$(cat "$GPU_SYSFS/max_link_speed" 2>/dev/null || echo unknown)"
    echo "max_link_width=$(cat "$GPU_SYSFS/max_link_width" 2>/dev/null || echo unknown)"
  else
    echo "sysfs_path=unavailable"
    echo "numa_node=unknown"
    echo "current_link_speed=unknown"
    echo "current_link_width=unknown"
    echo "max_link_speed=unknown"
    echo "max_link_width=unknown"
  fi
else
  echo
  echo "[pci_device] gpu_bus_id indisponivel; pulando lspci/sysfs"
fi

echo
echo "[gpu_exclusivity_check]"
# Verificacao informativa (nao falha o preflight): o Slurm ja garante
# alocacao exclusiva da GPU via --gres=gpu:1, mas registrar quais processos
# a GPU enxerga no momento da coleta documenta essa premissa em vez de so
# assumi-la - relevante porque contencao de GPU e um fator que pode
# interferir na medicao. Espelha a mesma checagem do caminho NVIDIA.
if [[ "$ROCM_TOOL" == "rocm-smi" ]]; then
  rocm-smi --showpids 2>/dev/null || echo "gpu_processes=unavailable"
else
  amd-smi process 2>/dev/null || echo "gpu_processes=unavailable"
fi

echo
echo "[rocm]"
if command -v hipcc >/dev/null 2>&1; then
  hipcc --version
else
  echo "hipcc=not-found"
fi

echo
echo "[virtualization]"
if command -v systemd-detect-virt >/dev/null 2>&1; then
  echo "virtualization=$(systemd-detect-virt || true)"
else
  echo "systemd-detect-virt=not-found"
fi

echo
echo "[cpu_numa]"
if command -v lscpu >/dev/null 2>&1; then
  lscpu | grep -E \
    '^(CPU\(s\)|On-line CPU|Thread|Core|Socket|NUMA node|Virtualization)' \
    || true
fi

if command -v numactl >/dev/null 2>&1; then
  numactl --hardware 2>/dev/null || true
fi

echo
echo "[memory_swap]"
free -h

if command -v swapon >/dev/null 2>&1; then
  swapon --show || true
fi

echo
echo "preflight_status=PASS"
