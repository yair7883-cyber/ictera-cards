#!/usr/bin/env bash
# Installs iw3 (nunif, MIT) for CPU-only 2D->3D: a Python 3.12 venv with PyTorch CPU, pinned source, and
# only Apache-2.0 depth models. Idempotent; first run ~1.5 GB, about a minute.
# torch.hub's GitHub zip/API downloads are refused here (403), so the model-code repos are git-cloned into its cache.
set -euo pipefail
V="${DEPTH3D_HOME:-$HOME/.local/share/depth3d}"
UV=$(command -v uv || echo "$HOME/.local/bin/uv")
[ -f "$V/.ready-1" ] && exit 0

gitget() { # gitget <dest> <owner/repo> <commit>
  rm -rf "$1"; git init -q "$1" && git -C "$1" remote add origin "https://github.com/$2.git"
  git -C "$1" fetch -q --depth 1 origin "$3" && git -C "$1" checkout -q FETCH_HEAD && rm -rf "$1/.git"
}

"$UV" venv -q --allow-existing --python 3.12 "$V/venv"
"$UV" pip install -q --python "$V/venv/bin/python" --index-url https://download.pytorch.org/whl/cpu \
  torch==2.14.1+cpu torchvision==0.29.1+cpu
"$UV" pip install -q --python "$V/venv/bin/python" requests==2.34.2 tqdm==4.70.1 scipy==1.18.1 diskcache==5.6.3 \
  psutil==7.2.2 pyyaml==6.0.4 platformdirs==4.14.9 packaging==26.4 filelock==4.2.4 timm==1.0.31 av==19.0.2 \
  simpleeval==1.0.8 safetensors==0.8.0 einops==0.8.2 omegaconf==2.4.0 addict==2.4.0 numpy==2.5.4 pillow==13.0.0
gitget "$V/nunif" nagadomi/nunif 210578f122559672cd28f97b718f67cb883ed753
H="$V/nunif/iw3/pretrained_models/hub"
gitget "$H/nagadomi_Video-Depth-Anything_iw3_main" nagadomi/Video-Depth-Anything_iw3 e9541668c380524f128a3a75886c5f9143214554
gitget "$H/nagadomi_Depth-Anything_iw3_main" nagadomi/Depth-Anything_iw3 77edeb13b20a08b74ca914f2c691ae0b2cd24f6c
touch "$V/.ready-1"
echo "depth-3d ready in $V"
