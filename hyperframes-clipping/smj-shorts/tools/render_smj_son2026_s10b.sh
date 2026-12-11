#!/usr/bin/env bash
# Passe son 2026 du clip 10 v2 : bash tools/render_smj_son2026_s10b.sh s10_s3
# Comme l'étape `page` de render_smj_v7.sh (composition, rendu, niveau final, aperçu, contrôles), mais avec les recettes de son
# de tools/signal_smj_v7_son2026_s10b.py. Le dossier clips/<clip> doit exister (copie du clip d'origine, sans ses sons déjà traités).
export HYPERFRAMES_SKIP_SKILLS=1
HF=/d/tools/hyperframes-0.8.141/node_modules/.bin/hyperframes.cmd
LHM=/d/clippingsystem/hyperframes-clipping/lhm-shorts
cd "$(dirname "$0")/.." || exit 1
mkdir -p finals preview
set -eo pipefail
card=$1
id=$(python -X utf8 -c "import yaml;print(yaml.safe_load(open('cartes/$card.yaml',encoding='utf-8'))['clip'])")
export PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
python -X utf8 tools/signal_smj_v7_son2026_s10b.py "$card" page | tail -9
cp "$LHM/clips/lhm_01n3/hyperframes.json" "$LHM/clips/lhm_01n3/package.json" "$LHM/clips/lhm_01n3/meta.json" "clips/$id/"
mkdir -p "clips/$id/renders"
(cd "clips/$id" && "$HF" render . --fps 30 -o "renders/${id}_v1.mp4" 2>&1 | tail -3)
python -X utf8 "$LHM/tools/master.py" "clips/$id/renders/${id}_v1.mp4" "finals/${id}_master.mp4" | tail -1
ffmpeg -v error -y -i "finals/${id}_master.mp4" -vf scale=720:-2 -c:v libx264 -crf 24 -preset fast -c:a aac -b:a 160k "preview/${id}.mp4"
python -X utf8 tools/check_pacing_rl.py "$id" || echo "ANTI-ENNUI : ECHEC"
echo "fini : $id"
