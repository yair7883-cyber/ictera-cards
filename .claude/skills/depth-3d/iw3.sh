#!/usr/bin/env bash
# Runs iw3 on CPU with the commercial-safe default model; installs on first use. Extra args pass through.
# Usage: iw3.sh -i IN.mp4 -o OUT.mp4 [--half-sbs|--tb|--half-tb|--anaglyph dubois|--vr180] [--start-time 00:05 --end-time 00:08]
set -euo pipefail
V="${DEPTH3D_HOME:-$HOME/.local/share/depth3d}"
bash "$(dirname "$0")/setup.sh"
abs=(); for a in "$@"; do [ -e "$a" ] && a=$(realpath "$a"); abs+=("$a"); done  # iw3 runs from its own dir
case " $* " in *" -o "*) ;; *) echo "pass -o OUT" >&2; exit 2;; esac
out=""; prev=""; for a in "${abs[@]}"; do [ "$prev" = "-o" ] && out="$a"; prev="$a"; done
[[ "$out" = /* ]] || out="$PWD/$out"
args=(); prev=""; for a in "${abs[@]}"; do [ "$prev" = "-o" ] && a="$out"; args+=("$a"); prev="$a"; done
cd "$V/nunif" && exec "$V/venv/bin/python" -m iw3.cli --gpu -1 --depth-model VDA_S --ema-normalize --scene-detect --yes "${args[@]}"
