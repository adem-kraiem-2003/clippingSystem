#!/usr/bin/env bash
# Étape « base » (montage serré, cadrage, voix) des clips 2, 3 et 4, l'un après l'autre. Les journaux sont dans review/.
export HYPERFRAMES_SKIP_SKILLS=1
LHM=/d/clippingsystem/hyperframes-clipping/lhm-shorts
cd /d/clippingsystem/hyperframes-clipping/smj-shorts || exit 1
export PYTHONPATH="tools:$LHM/tools"
for c in s02 s03 s04; do
  echo "debut $c $(date +%H:%M:%S)"
  python -X utf8 tools/style_rl.py "$c" base 2>&1 | tail -3
  echo "fini base $c $(date +%H:%M:%S)"
done
echo "fini toutes les bases $(date +%H:%M:%S)"
