#!/bin/bash
# Read-only diagnostic; run only inside a Slurm allocation.
test -n "$SLURM_JOB_ID" || exit 2
set -x
hostname
date -u
ulimit -a
type -a guix R Rscript
readlink -f /usr/local/bin/guix
ls -ld "$HOME/.config/guix/current" "$HOME/.guix-profile" /gnu/store
findmnt -T /gnu/store
df -h /gnu/store "$HOME" /scratch
command -v quota >/dev/null && quota -s
timeout 15 env -u LD_LIBRARY_PATH -u GUILE_LOAD_PATH -u GUILE_LOAD_COMPILED_PATH guix --version
printf 'system_guix_exit=%s\n' "$?"
if test -x "$HOME/.config/guix/current/bin/guix"; then
 timeout 15 "$HOME/.config/guix/current/bin/guix" --version
 printf 'user_guix_exit=%s\n' "$?"
fi
python3 - <<'PY'
from pathlib import Path
p=Path('/gnu/store/2dqynvxbfhw39bq8phw3kbpxcpd5yg0a-guile-3.0.9/lib/libguile-3.0.so.1')
try:
 with p.open('rb') as f: print('library_first_4096_bytes=',len(f.read(4096)))
except OSError as e: print('library_read_error=',repr(e),'errno=',e.errno)
PY
Rscript --vanilla -e 'cat(R.version.string,"\n"); print(.libPaths()); for(p in c("readr","dplyr","tidyr","ggplot2","rmarkdown","knitr")) cat(p,requireNamespace(p,quietly=TRUE),"\n"); sessionInfo()'
printf 'R_exit=%s\n' "$?"
