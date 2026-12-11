#!/usr/bin/env bash
# Comme render_style.sh, mais relit d'abord la carte sans refaire la vidéo de base ni les détourages : bash tools/render_rows.sh f04
# Ne refait jamais la base ni les détourages : seulement les lignes de la carte, la composition, le rendu et les contrôles.
export HYPERFRAMES_SKIP_SKILLS=1
HF=/d/tools/hyperframes-0.8.141/node_modules/.bin/hyperframes.cmd
LHM=/d/clippingsystem/hyperframes-clipping/lhm-shorts
PY=/d/clippingsystem/clipping-system/.venv/Scripts/python.exe
cd "$(dirname "$0")/.." || exit 1
mkdir -p finals preview
set -eo pipefail
card=$1
from=page
id=$(python -X utf8 -c "import yaml;print(yaml.safe_load(open('cartes/$card.yaml',encoding='utf-8'))['clip'])")
export PYTHONPATH="tools:$LHM/tools"
if [ "$from" = base ]; then python -X utf8 tools/style_rl.py "$card" base | tail -3; fi
if [ "$from" = base ] || [ "$from" = matte ]; then PYTHONPATH="" "$PY" tools/matte_rl.py "$id" | tail -14; fi
python -X utf8 tools/style_rl.py "$card" rows | tail -3
python -X utf8 tools/style_rl.py "$card" page | tail -9
cp "$LHM/clips/lhm_01n3/hyperframes.json" "$LHM/clips/lhm_01n3/package.json" "$LHM/clips/lhm_01n3/meta.json" "clips/$id/"
(cd "clips/$id" && "$HF" render . --fps 30 -o "renders/${id}_v1.mp4" 2>&1 | tail -3)
python -X utf8 "$LHM/tools/master.py" "clips/$id/renders/${id}_v1.mp4" "finals/${id}_master.mp4" | tail -1
ffmpeg -v error -y -i "finals/${id}_master.mp4" -vf scale=720:-2 -c:v libx264 -crf 24 -preset fast -c:a aac -b:a 160k "preview/${id}.mp4"
python -X utf8 tools/check_pacing_rl.py "$id" || echo "ANTI-ENNUI : ECHEC"
echo "fini : $id"
