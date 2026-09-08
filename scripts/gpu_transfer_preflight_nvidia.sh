#!/usr/bin/env bash
set -euo pipefail

DEVICE_INDEX="${1:-0}"

command -v nvidia-smi >/dev/null 2>&1 || {
  echo "ERROR: nvidia-smi não encontrado" >&2
  exit 2
}

has_query_field() {
  local field="$1"
  nvidia-smi --help-query-gpu 2>/dev/null |
    grep -Fq "$field"
}

query_gpu_field() {
  local field="$1"
  nvidia-smi \
    --query-gpu="$field" \
    --format=csv,noheader,nounits \
    -i "$DEVICE_INDEX" \
    2>/dev/null |
    head -n1 |
    sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
}

select_field() {
  local first="$1"
  local second="${2:-}"

  if has_query_field "$first"; then
    printf '%s\n' "$first"
  elif [[ -n "$second" ]] && has_query_field "$second"; then
    printf '%s\n' "$second"
  else
    printf '%s\n' ""
  fi
}

GEN_CURRENT_FIELD="$(
  select_field \
    "pcie.link.gen.gpucurrent" \
    "pcie.link.gen.current"
)"

GEN_MAX_FIELD="$(
  select_field \
    "pcie.link.gen.max"
)"

WIDTH_CURRENT_FIELD="$(
  select_field \
    "pcie.link.width.current"
)"

WIDTH_MAX_FIELD="$(
  select_field \
    "pcie.link.width.max"
)"

GPU_NAME="$(query_gpu_field name)"
GPU_BDF="$(query_gpu_field pci.bus_id)"

if [[ -z "$GPU_BDF" ]]; then
  echo "ERROR: não foi possível obter o PCI bus ID da GPU" >&2
  exit 3
fi

GPU_BDF_SHORT="${GPU_BDF#0000:}"
GPU_SYSFS="/sys/bus/pci/devices/$GPU_BDF"

echo "preflight=cmp223_gpu_transfer_nvidia"
echo "timestamp=$(date --iso-8601=seconds)"
echo "hostname=$(hostname)"
echo "device_index=$DEVICE_INDEX"
echo "gpu_name=$GPU_NAME"
echo "gpu_bus_id=$GPU_BDF"

echo
echo "[query_fields_selected]"
echo "generation_current_field=${GEN_CURRENT_FIELD:-unavailable}"
echo "generation_max_field=${GEN_MAX_FIELD:-unavailable}"
echo "width_current_field=${WIDTH_CURRENT_FIELD:-unavailable}"
echo "width_max_field=${WIDTH_MAX_FIELD:-unavailable}"

echo
echo "[gpu_identity]"
nvidia-smi \
  --query-gpu=name,uuid,driver_version,pstate,persistence_mode,temperature.gpu,clocks.current.graphics,power.draw,power.limit \
  --format=csv,noheader \
  -i "$DEVICE_INDEX"

echo
echo "[gpu_pcie]"
if [[ -n "$GEN_CURRENT_FIELD" ]]; then
  echo "generation_current=$(query_gpu_field "$GEN_CURRENT_FIELD")"
else
  echo "generation_current=unknown"
fi

if [[ -n "$GEN_MAX_FIELD" ]]; then
  echo "generation_max=$(query_gpu_field "$GEN_MAX_FIELD")"
else
  echo "generation_max=unknown"
fi

if [[ -n "$WIDTH_CURRENT_FIELD" ]]; then
  echo "width_current=$(query_gpu_field "$WIDTH_CURRENT_FIELD")"
else
  echo "width_current=unknown"
fi

if [[ -n "$WIDTH_MAX_FIELD" ]]; then
  echo "width_max=$(query_gpu_field "$WIDTH_MAX_FIELD")"
else
  echo "width_max=unknown"
fi

echo
echo "[pci_device]"
lspci -s "$GPU_BDF_SHORT" -nn 2>/dev/null || true

echo
echo "[pci_link]"
# Inclui LnkCtl (sem o "2") propositalmente: e ali, nao em LnkCtl2, que o
# lspci reporta o estado de ASPM (ex. "ASPM Disabled" / "ASPM L1 Enabled").
# ASPM e a principal hipotese nao verificada para a anomalia de throughput
# observada no cidia (ver analysis/resultados-comparativos.md) - capturar
# isso no preflight de toda campanha de validação, a partir de agora, permite
# checar a hipotese diretamente em vez de so especular sobre ela.
lspci -s "$GPU_BDF_SHORT" -vv 2>/dev/null |
  grep -E \
    '^[[:space:]]*(LnkCap|LnkSta|LnkCtl:|LnkCtl2|DevCap|DevCtl2|Physical Slot|NUMA node)' \
  || true

echo
echo "[gpu_exclusivity_check]"
# Verificacao informativa (nao falha o preflight): o Slurm ja garante
# alocacao exclusiva da GPU via --gres=gpu:1, mas registrar quais processos
# a GPU via nvidia-smi enxerga no momento da coleta documenta essa premissa
# em vez de so assumi-la - relevante porque contencao de GPU e um fator que
# pode interferir na medicao.
nvidia-smi --query-compute-apps=pid,process_name,used_memory \
  --format=csv,noheader -i "$DEVICE_INDEX" 2>/dev/null || echo "gpu_processes=unavailable"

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

echo
echo "[cuda]"
if command -v nvcc >/dev/null 2>&1; then
  nvcc --version
else
  echo "nvcc=not-found"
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
