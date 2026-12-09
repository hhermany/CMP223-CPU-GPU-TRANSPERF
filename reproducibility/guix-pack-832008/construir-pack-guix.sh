#!/bin/bash
# Cópia fiel do script que construiu o pack Guix do R (original: scripts/retomar_guix_isolado.sh do repositório
# de preparação ~/cmp223-preflight-819298, ramo codex/etapa2-auditoria-2026-10-26; rodado nos jobs Slurm 831966 e
# 831973; pack pronto em 17/10/2026). Versionado aqui em 09/12/2026 porque faltou no pacote da Etapa 2.
# Continuação do bootstrap GNU verificado. Nenhuma montagem no namespace do host.
set -euo pipefail
test -n "${SLURM_JOB_ID:-}"
project=$PWD
root=$(realpath "$1")
case "$root" in "$project"/environments/guix-isolated-*) ;; *) exit 2 ;; esac
mkdir -p "$root/private-etc" "$root/cache" "$root/private-log/guix"
for name in passwd group hosts resolv.conf nsswitch.conf services protocols; do
  test ! -f "/etc/$name" || cp -L "/etc/$name" "$root/private-etc/$name"
done
mkdir -p "$root/private-etc/ssl"
cp -aL /etc/ssl/certs "$root/private-etc/ssl/"
cp scripts/retomar_guix_isolado.sh "$root/resume-source-${SLURM_JOB_ID}.sh"
unshare -Ur -m bash -s -- "$root" "$project" <<'SH'
set -euo pipefail
set -x
root=$1; project=$2
mount --make-rprivate /
mount --bind "$root/root/gnu/store" /gnu/store
mount --bind "$root/root/var/guix" /var/guix
mount --bind "$root/private-etc" /etc
mount --bind "$root/private-log" /var/log
export GUIX_DAEMON_SOCKET=/var/guix/daemon-socket/socket
profile=/var/guix/profiles/per-user/root/current-guix
export PATH="$profile/bin:$PATH"
export XDG_CACHE_HOME="$root/cache"
unset GUILE_LOAD_PATH GUILE_LOAD_COMPILED_PATH LD_LIBRARY_PATH
guix --version
guix describe -f channels > "$root/bootstrap-channels.scm"
guix-daemon --build-users-group= > "$root/daemon-${SLURM_JOB_ID}.stdout" 2> "$root/daemon-${SLURM_JOB_ID}.stderr" &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do test ! -S /var/guix/daemon-socket/socket || break; sleep 1; done
guix archive --authorize < "$profile/share/guix/ci.guix.gnu.org.pub"
guix archive --authorize < "$profile/share/guix/bordeaux.guix.gnu.org.pub"
guix shell hello -- hello
printf 'BOOTSTRAP_PASS\n' > "$root/bootstrap-status.txt"
# The release provides an exact captured channel. Project's former channel is
# retained separately; do not claim they are the same environment.
cp "$project/reproducibility/guix-analysis-manifest.scm" "$root/analysis-manifest.scm"
guix shell -m "$root/analysis-manifest.scm" -- Rscript --vanilla -e 'for(p in c("readr","dplyr","tidyr","ggplot2","knitr","rmarkdown")) stopifnot(requireNamespace(p,quietly=TRUE)); print(sessionInfo()); cat("GUIX_R_PASS\n")' > "$root/R-validation.stdout" 2> "$root/R-validation.stderr"
guix pack -RR -m "$root/analysis-manifest.scm" -S /bin=bin > "$root/analysis-pack-path.txt"
archive=$(tail -1 "$root/analysis-pack-path.txt")
cp "$archive" "$root/analysis-runtime.tar.gz"
sha256sum "$root/analysis-runtime.tar.gz" > "$root/analysis-runtime.tar.gz.sha256"
printf 'GUIX_ANALYSIS_PACK_CREATED_RELOCATION_TEST_PENDING\n' > "$root/status-v2.txt"
SH
