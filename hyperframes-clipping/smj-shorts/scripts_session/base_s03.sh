#!/usr/bin/env bash
# Refait seulement l'étape base du clip 3 (cadres imposés modifiés).
export HYPERFRAMES_SKIP_SKILLS=1
LHM=/d/clippingsystem/hyperframes-clipping/lhm-shorts
cd /d/clippingsystem/hyperframes-clipping/smj-shorts || exit 1
export PYTHONPATH="tools:$LHM/tools"
echo "debut s03 $(date +%H:%M:%S)"
python -X utf8 tools/style_rl.py s03 base 2>&1 | tail -3
echo "fini base s03 $(date +%H:%M:%S)"
