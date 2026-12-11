#!/usr/bin/env bash
# Montage, rendu, mastering (-14 LUFS), contrôle des bruitages et aperçu 720p de clips LHM : bash tools/render_lhm.sh 01b 01c ...
# Un clip qui échoue est signalé (« ECHEC ») et le lot continue.
export HYPERFRAMES_SKIP_SKILLS=1
HF=/c/Users/Gigabyte/Desktop/Aurion/aurion-hyperframes/node_modules/.bin/hyperframes.cmd
cd "$(dirname "$0")/.." || exit 1
for id in "$@"; do
  (
    set -e
    python -X utf8 tools/build_lhm.py "$id" | tail -1
    mkdir -p "clips/lhm_$id/renders"
    (cd "clips/lhm_$id" && "$HF" render . -o "renders/lhm_${id}_v1.mp4" > /dev/null 2>&1)
    python -X utf8 tools/qa_sfx_lhm.py "$id" | tail -1 || true
    python -X utf8 tools/master.py "clips/lhm_$id/renders/lhm_${id}_v1.mp4" "finals_lhm/lhm_${id}_master.mp4" | tail -1
    ffmpeg -v error -y -i "finals_lhm/lhm_${id}_master.mp4" -vf scale=720:-2 -c:v libx264 -crf 26 -preset fast -c:a aac -b:a 160k "preview/lhm_${id}.mp4"
    echo "fini : lhm_$id"
  ) || echo "ECHEC : lhm_$id"
done
echo "LOT TERMINE"
