#!/usr/bin/env bash
# Attend la fin du rendu du clip 3, garde la version 2 du clip 2, puis refait son rendu avec les sons demandés sur les mots.
cd /d/clippingsystem/hyperframes-clipping/smj-shorts || exit 1
until grep -q "fini : s03" review/s03_render_v1.log; do sleep 8; done
cp -n finals/s02_master.mp4 finals/s02_v2_pouces_complets.mp4
cp -n preview/s02.mp4 preview/s02_v2_pouces_complets.mp4
cp -n clips/s02/renders/s02_v1.mp4 clips/s02/renders/s02_v2_pouces_complets.mp4
cp -n clips/s02/index.html clips/s02/index.html.v2_pouces_complets
bash tools/render_smj.sh s02 page
