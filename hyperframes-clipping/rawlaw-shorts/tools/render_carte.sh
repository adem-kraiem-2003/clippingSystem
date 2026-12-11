#!/usr/bin/env bash
# Du fichier de carte au clip fini : bash tools/render_carte.sh a14
export HYPERFRAMES_SKIP_SKILLS=1
HF=/d/tools/hyperframes-0.8.141/node_modules/.bin/hyperframes.cmd
LHM=/d/clippingsystem/hyperframes-clipping/lhm-shorts
cd "$(dirname "$0")/.." || exit 1
mkdir -p finals preview
for card in "$@"; do
  (
    set -eo pipefail
    id=$(python -X utf8 -c "import yaml;print(yaml.safe_load(open('cartes/$card.yaml',encoding='utf-8'))['clip'])")
    PYTHONPATH="tools:$LHM/tools" python -X utf8 tools/montage_rl.py "$card" | tail -14
    cp "$LHM/clips/lhm_01n3/hyperframes.json" "$LHM/clips/lhm_01n3/package.json" "$LHM/clips/lhm_01n3/meta.json" "clips/$id/"
    (cd "clips/$id" && "$HF" render . --fps 24 -o "renders/${id}_v1.mp4" 2>&1 | tail -3)
    python -X utf8 "$LHM/tools/master.py" "clips/$id/renders/${id}_v1.mp4" "finals/${id}_master.mp4" | tail -1
    ffmpeg -v error -y -i "finals/${id}_master.mp4" -vf scale=720:-2 -c:v libx264 -crf 24 -preset fast -c:a aac -b:a 160k "preview/${id}.mp4"
    python -X utf8 tools/check_zones_rl.py "$id" | tail -1
    python -X utf8 tools/check_pacing_rl.py "$id" || echo "ANTI-ENNUI : ECHEC"
    echo "fini : $id"
  ) || echo "ECHEC : $card"
done
