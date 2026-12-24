#!/usr/bin/env bash
# Create a local VCDIFF from the two audited read-only images; no firmware upload.
set -euo pipefail
(( EUID != 0 )) || { echo "Run as the build user, not root." >&2; exit 1; }
[[ $# == 2 ]] || { echo "Usage: $0 OLD_VENDOR.img NEW_VENDOR.img" >&2; exit 1; }
old=$(realpath -e -- "$1")
new=$(realpath -e -- "$2")
check_image() {
    [[ -f "$1" && $(stat -c %s "$1") == "$2" ]] &&
        [[ $(sha256sum "$1" | cut -d' ' -f1) == "$3" ]] || {
        echo "STOP: unexpected size or SHA256: $1" >&2; exit 1; }
}
check_image "$old" 1285353472 259f7bc6162c3b556e71c3cea87a6d935f7e270ded7124af3123a43d826706eb
check_image "$new" 1369305088 cfa2b38c8a330f2b2fd06ad550d6eb61191c13c55503e825c89287bc09eab5fa
command -v xdelta3 >/dev/null || { echo "Install xdelta3 (sudo apt install xdelta3)." >&2; exit 1; }
umask 077
unset XDELTA
cache="$HOME/.cache/nx809j/vendor-11.5.6"
mkdir -p "$cache"
tmp=$(mktemp -d "$cache/.delta.XXXXXXXX")
trap 'rm -rf -- "${tmp:?}"' EXIT
xdelta3 -e -B 536870912 -s "$old" "$new" "$tmp/vendor.xdelta"
xdelta3 -d -B 536870912 -s "$old" "$tmp/vendor.xdelta" "$tmp/reconstructed.img"
check_image "$tmp/reconstructed.img" 1369305088 cfa2b38c8a330f2b2fd06ad550d6eb61191c13c55503e825c89287bc09eab5fa
if [[ -e "$cache/vendor.xdelta" ]]; then
    echo "STOP: delta already exists: $cache/vendor.xdelta"; exit 1
fi
mv -Tn "$tmp/vendor.xdelta" "$cache/vendor.xdelta"
[[ ! -e "$tmp/vendor.xdelta" ]] || { echo "STOP: delta publication raced"; exit 1; }
sha256sum "$cache/vendor.xdelta"
du -h "$cache/vendor.xdelta"
echo "Verified byte-for-byte reconstructed stock vendor. No device operations."
