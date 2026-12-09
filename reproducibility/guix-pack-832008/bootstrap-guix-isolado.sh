#!/bin/bash
# Cópia fiel do primeiro passo (bootstrap do Guix isolado, sem root) que precede construir-pack-guix.sh.
set -euo pipefail
set -x
root=$1
mount --bind "$root/root/gnu/store" /gnu/store
mount --bind "$root/root/var/guix" /var/guix
export GUIX_DAEMON_SOCKET=/var/guix/daemon-socket/socket
profile=/var/guix/profiles/per-user/root/current-guix
export PATH="$profile/bin:$PATH"
unset GUILE_LOAD_PATH GUILE_LOAD_COMPILED_PATH LD_LIBRARY_PATH
guix --version
guix describe -f channels > "$root/bootstrap-channels.scm"
guix-daemon --build-users-group= > "$root/daemon.stdout" 2> "$root/daemon.stderr" &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do test ! -S /var/guix/daemon-socket/socket || break; sleep 1; done
guix archive --authorize < "$profile/share/guix/ci.guix.gnu.org.pub"
guix archive --authorize < "$profile/share/guix/bordeaux.guix.gnu.org.pub"
guix shell hello -- hello
printf 'BOOTSTRAP_PASS\n' > "$root/status.txt"
