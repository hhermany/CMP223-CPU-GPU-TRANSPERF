#!/bin/bash
test -n "$SLURM_JOB_ID" || exit 2
set -x
hostname
type -a guile || true
file /usr/local/bin/guix /gnu/store/fzcmrsgazr5bfdvsr3grimm2zq42rwxj-guix-command
for candidate in /var/guix/profiles/per-user/root/current-guix/bin/guix /usr/bin/guix /bin/guix; do
 if test -x "$candidate"; then timeout 15 "$candidate" --version; printf 'candidate_exit=%s\n' "$?"; fi
done
python3 - <<'PY'
from pathlib import Path
p=Path('/gnu/store/2dqynvxbfhw39bq8phw3kbpxcpd5yg0a-guile-3.0.9/lib/libguile-3.0.so.1')
print('target',p.resolve(),'stat',p.stat())
for f in Path('/gnu/store').glob('*-guile-3.*/bin/guile'): print('guile_candidate',f)
PY
