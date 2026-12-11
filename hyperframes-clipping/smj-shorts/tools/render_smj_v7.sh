#!/usr/bin/env bash
# Prototype v7 (copie de render_smj.sh, étape page = signal_smj_v7.py) : bash tools/render_smj_v7.sh s02_v7 [base|matte|page|snap t1,t2]
# Sans deuxième argument, tout est refait. `page` ne refait que la composition, le rendu et les contrôles ; `snap t1,t2` ne fait que des images isolées.
export HYPERFRAMES_SKIP_SKILLS=1
HF=/d/tools/hyperframes-0.8.141/node_modules/.bin/hyperframes.cmd
LHM=/d/clippingsystem/hyperframes-clipping/lhm-shorts
PY=/d/clippingsystem/clipping-system/.venv/Scripts/python.exe
cd "$(dirname "$0")/.." || exit 1
mkdir -p finals preview
set -eo pipefail
card=$1
from=${2:-base}
id=$(python -X utf8 -c "import yaml;print(yaml.safe_load(open('cartes/$card.yaml',encoding='utf-8'))['clip'])")
export PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
if [ "$from" = base ]; then python -X utf8 tools/style_rl.py "$card" base | tail -3; fi
if [ "$from" = base ] || [ "$from" = matte ]; then PYTHONPATH="" "$PY" tools/matte_rl.py "$id" | tail -14; fi
python -X utf8 tools/signal_smj_v7.py "$card" page | tail -9
cp "$LHM/clips/lhm_01n3/hyperframes.json" "$LHM/clips/lhm_01n3/package.json" "$LHM/clips/lhm_01n3/meta.json" "clips/$id/"
if [ "$from" = snap ]; then
  (cd "clips/$id" && "$HF" snapshot . --at "$3" --no-end -o "../../review/snap_$id" 2>&1 | tail -4)
  exit 0
fi
(cd "clips/$id" && "$HF" render . --fps 30 -o "renders/${id}_v1.mp4" 2>&1 | tail -3)
python -X utf8 "$LHM/tools/master.py" "clips/$id/renders/${id}_v1.mp4" "finals/${id}_master.mp4" | tail -1
ffmpeg -v error -y -i "finals/${id}_master.mp4" -vf scale=720:-2 -c:v libx264 -crf 24 -preset fast -c:a aac -b:a 160k "preview/${id}.mp4"
python -X utf8 tools/check_pacing_rl.py "$id" || echo "ANTI-ENNUI : ECHEC"
echo "fini : $id"
