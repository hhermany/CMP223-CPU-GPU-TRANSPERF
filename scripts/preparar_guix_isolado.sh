#!/bin/bash
# Somente em Slurm; mounts visíveis exclusivamente no namespace deste processo.
set -euo pipefail
test -n "${SLURM_JOB_ID:-}"
export PS4='+ [$(date -u +%FT%TZ)] ${BASH_SOURCE}:${LINENO}: '
set -x
ROOT="$PWD/environments/guix-isolated-${SLURM_JOB_ID}"
mkdir -p "$ROOT/download" "$ROOT/root"
cd "$ROOT/download"
curl -L --fail --retry 2 https://ftp.gnu.org/gnu/guix/guix-binary-1.5.0.x86_64-linux.tar.xz -o guix.tar.xz
curl -L --fail --retry 2 https://ftp.gnu.org/gnu/guix/guix-binary-1.5.0.x86_64-linux.tar.xz.sig -o guix.tar.xz.sig
curl -L --fail --retry 2 https://ftp.gnu.org/gnu/gnu-keyring.gpg -o gnu-keyring.gpg
gpgv --keyring "$ROOT/download/gnu-keyring.gpg" guix.tar.xz.sig guix.tar.xz > signature.stdout 2> signature.stderr
sha256sum guix.tar.xz guix.tar.xz.sig gnu-keyring.gpg > downloads.sha256
tar --no-same-owner -xJf guix.tar.xz -C "$ROOT/root"
cat > "$ROOT/inside.sh" <<'SH'
#!/bin/bash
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
SH
chmod +x "$ROOT/inside.sh"
unshare -Ur -m bash "$ROOT/inside.sh" "$ROOT"
