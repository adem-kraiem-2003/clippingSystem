#!/usr/bin/env bash
# Attend la fin de la base du clip 4, puis refait la base du clip 3 (cadre étendu sur « 2021 »).
cd /d/clippingsystem/hyperframes-clipping/smj-shorts || exit 1
until grep -q "fini toutes les bases" review/base_2_3_4_v2.log; do sleep 8; done
bash scripts_session/base_s03.sh
