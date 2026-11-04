#!/usr/bin/env bash
# Leitura sem privilégio do que o kernel expõe sobre o PCIe das GPUs (nada é escrito no sistema).
set -u
echo "host=$(hostname) user=$(id -un) kernel=$(uname -r)"
echo "== cmdline (parâmetros pci/iommu do boot)"; tr ' ' '\n' < /proc/cmdline | grep -iE "pci|iommu|aspm|mps" || echo "(nenhum)"
echo "== política ASPM"; cat /sys/module/pcie_aspm/parameters/policy 2>&1
echo "== dmesg acessível?"; dmesg 2>&1 | head -2; echo "dmesg_restrict=$(cat /proc/sys/kernel/dmesg_restrict 2>&1)"
for g in $(ls /sys/bus/pci/devices/ | while read d; do c=$(cat /sys/bus/pci/devices/$d/class); case $c in 0x030*) echo $d;; esac; done); do
  D=/sys/bus/pci/devices/$g; echo "== GPU $g ($(cat $D/vendor):$(cat $D/device))"
  ls $D | tr '\n' ' '; echo
  n=$(wc -c < $D/config 2>/dev/null); echo "bytes do config space legíveis: $n (256 ou 4096 = completo; 64 = só o cabeçalho)"
  cp=$(python3 -c "
import sys
b=open('$D/config','rb').read(); p=b[0x34] if len(b)>0x34 else 0; seen=0
while p and p+1<len(b) and seen<48:
    if b[p]==0x10: print(hex(p)); break
    p=b[p+1]; seen+=1
else: print('fora do alcance')
" 2>&1); echo "capacidade PCIe (0x10) em: $cp"
  for a in current_link_speed current_link_width max_link_speed max_link_width numa_node local_cpulist d3cold_allowed; do printf "  %s=%s\n" $a "$(cat $D/$a 2>&1)"; done
  P=$(readlink -f $D/..); echo "  porta acima: $(basename $P)"; for a in current_link_speed current_link_width max_link_speed; do printf "    %s=%s\n" $a "$(cat $P/$a 2>&1)"; done
  ls $P | grep -iE "aer|payload|mps|mrrs" | tr '\n' ' '; echo
done
echo "== lspci como usuário (uma GPU)"; g1=$(ls /sys/bus/pci/devices/ | while read d; do case $(cat /sys/bus/pci/devices/$d/class) in 0x030*) echo $d; break;; esac; done)
lspci -vvv -s $g1 2>&1 | grep -iE "DevCtl|MaxPayload|MaxReadReq|access denied|LnkSta" | head -8
echo "== nvidia-smi (campos de PCIe disponíveis)"; nvidia-smi -q -d PCI 2>&1 | grep -iE "Gen|Width|Replay|Tx|Rx|Bus" | head -20
