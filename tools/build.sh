#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
dasm=dasm
emulator=
python=python3
if [ -f "$root/build.local.sh" ]; then
    . "$root/build.local.sh"
fi
dasm="${DASM:-$dasm}"
emulator="${EMULATOR:-$emulator}"
python="${PYTHON:-$python}"
tv=NTSC
do_run=0
do_test=0
for arg in "$@"; do
    case "$arg" in
        --run) do_run=1 ;;
        --test) do_test=1 ;;
        *) tv="$(echo "$arg" | tr '[:lower:]' '[:upper:]')" ;;
    esac
done
low="$(echo "$tv" | tr '[:upper:]' '[:lower:]')"
case "$tv" in
    NTSC) gen="$root/build/gen"; name="aladu" ;;
    PAL|PAL60|PALN|SECAM) gen="$root/build/gen-$low"; name="aladu-$low" ;;
    *) echo "unknown TV standard: $tv (use NTSC, PAL, PAL60, PALN or SECAM)" >&2; exit 1 ;;
esac
if ! command -v "$dasm" >/dev/null 2>&1; then
    echo "DASM not found: put dasm on the PATH, set DASM or set dasm in build.local.sh" >&2
    exit 1
fi
if [ "$do_run" = 1 ] && [ -z "$emulator" ]; then
    echo "No emulator set: put the path of your Atari 2600 emulator in EMULATOR or in the emulator line of build.local.sh" >&2
    exit 1
fi
mkdir -p "$gen"
"$python" "$root/tools/gen_assets.py" F800 "$tv"
"$dasm" "$root/src/aladu.asm" -f3 "-I$root/src" "-I$gen" \
    "-o$root/build/$name.bin" "-s$root/build/$name.sym" "-l$root/build/$name.lst"
size=$(( $(wc -c < "$root/build/$name.bin") ))
if [ "$size" -ne 32768 ]; then
    echo "ROM has $size bytes (expected 32768)" >&2
    exit 1
fi
echo "OK: build/$name.bin ($size bytes, $tv)"
if [ "$do_test" = 1 ]; then
    "$python" "$root/tools/vcsim.py" "$root/build/$name.bin" --frames 120 --snap 60,120 --out "$root/build/test-$low"
fi
if [ "$do_run" = 1 ]; then
    "$emulator" "$root/build/$name.bin"
fi
