#!/usr/bin/env bash
# Teste A/B no mesmo job: benchmark da campanha de 28/10 (v_formal) contra o da campanha 3 (v_c3), mesmo nó, mesma GPU.
# Motivo (26/11/2026): na campanha 3, Poti2 e Tupi4 entregam 18,7 GB/s em pinned H2D de 256 MiB em todos os jobs,
# contra cerca de 24 GB/s em 28/10. Driver, CUDA, kernel, nvcc e enlace (Gen4 x16) registrados são iguais nas duas
# campanhas; o trecho cronometrado do código é o mesmo (diff em docs/CADERNO-ETAPA3-PILOTO-P20.md, 26/11).
# Se as duas versões medirem o mesmo valor no mesmo job, a mudança é do nó (ambiente), não do código.
# Ordem das versões alternada a cada par (blocking; Aula 21). Só pinned e pageable, K = 1, 1 MiB e 256 MiB.
# Uso: sbatch -w <nó> -p <partição> scripts/ab_versoes_benchmark.sbatch <dir-com-v_formal.cu-e-v_c3.cu>
#SBATCH --job-name=cmp223-ab
#SBATCH --time=00:40:00
#SBATCH --exclusive
#SBATCH --output=logs-r/ab-versoes-%j.log
set -euo pipefail
SRC=${1:?diretório com v_formal.cu e v_c3.cu}
OUT=dados/campanhas/ab-versoes-20261126/$(hostname -s)-$SLURM_JOB_ID; mkdir -p "$OUT"
cp "$SRC/v_formal.cu" "$SRC/v_c3.cu" "$OUT/"
sha256sum "$OUT"/*.cu > "$OUT/fontes.sha256"
for v in formal c3; do /usr/local/cuda/bin/nvcc -O3 -std=c++17 "$OUT/v_$v.cu" -o "$OUT/bench_$v" -ccbin /usr/bin/g++-11; done
lscpu > "$OUT/lscpu.txt" 2>&1 || true
nvidia-smi -q > "$OUT/nvidia-smi-q.txt" 2>&1 || true
for f in scaling_governor scaling_max_freq scaling_cur_freq; do echo "$f=$(cat /sys/devices/system/cpu/cpu0/cpufreq/$f 2>/dev/null)"; done > "$OUT/cpufreq.txt"
uname -a > "$OUT/uname.txt"
for par in 1 2 3 4 5 6; do
  if [ $((par % 2)) -eq 1 ]; then ordem="formal c3"; else ordem="c3 formal"; fi
  for v in $ordem; do
    taskset -c 0 "$OUT/bench_$v" 30 5 $((4100000 + par)) --memory-modes pageable pinned --k-levels 1 \
      --sizes 1048576 268435456 > "$OUT/par${par}-$v.csv" 2> "$OUT/par${par}-$v.err"
  done
done
python3 - "$OUT" <<'PY'
import csv, glob, sys, statistics as st
from collections import defaultdict
d = defaultdict(list)
for f in sorted(glob.glob(sys.argv[1] + '/par*-*.csv')):
    v = f.rsplit('-', 1)[1][:-4]
    ls = open(f).read().splitlines(); i = next(j for j, l in enumerate(ls) if l.startswith('gpu_name,'))
    for r in csv.DictReader(ls[i:]):
        if r.get('status', 'OK') == 'OK':
            d[(v, r['host_memory'], r['direction'], r['bytes'])].append(float(r['elapsed_ms']))
with open(sys.argv[1] + '/resumo.csv', 'w') as o:
    o.write('versao,memoria,direcao,bytes,n,media_ms,gbs\n')
    for k in sorted(d):
        m = st.mean(d[k]); o.write(f'{k[0]},{k[1]},{k[2]},{k[3]},{len(d[k])},{m:.4f},{int(k[3])/(m*1e6):.2f}\n')
print(open(sys.argv[1] + '/resumo.csv').read())
PY
sha256sum "$OUT"/* > "$OUT/SHA256SUMS" 2>/dev/null || true
echo AB_OK
