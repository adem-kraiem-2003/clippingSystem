#!/usr/bin/env bash
# Montage, rendu HyperFrames, niveau final et aperçu : bash tools/render_rl.sh a14 ...
export HYPERFRAMES_SKIP_SKILLS=1
HF=/d/tools/hyperframes-0.8.141/node_modules/.bin/hyperframes.cmd
LHM=/d/clippingsystem/hyperframes-clipping/lhm-shorts
cd "$(dirname "$0")/.." || exit 1
mkdir -p finals preview
for id in "$@"; do
  (
    set -eo pipefail
    python -X utf8 tools/build_rl.py "$id" | tail -2
    cp "$LHM/clips/lhm_01n3/hyperframes.json" "$LHM/clips/lhm_01n3/package.json" "$LHM/clips/lhm_01n3/meta.json" "clips/$id/"
    (cd "clips/$id" && "$HF" render . --fps 24 -o "renders/${id}_v1.mp4" 2>&1 | tail -3)
    python -X utf8 "$LHM/tools/master.py" "clips/$id/renders/${id}_v1.mp4" "finals/${id}_master.mp4" | tail -1
    ffmpeg -v error -y -i "finals/${id}_master.mp4" -vf scale=720:-2 -c:v libx264 -crf 24 -preset fast -c:a aac -b:a 160k "preview/${id}.mp4"
    echo "fini : $id"
  ) || echo "ECHEC : $id"
done
