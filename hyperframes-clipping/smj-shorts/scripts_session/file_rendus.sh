cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
while ! grep -q "RENDU 07 FINI" review/s07v7_render.log 2>/dev/null; do sleep 10; done
for n in 08 09; do
  bash tools/render_smj_v7.sh s${n}_v7 page > review/s${n}v7_render.log 2>&1
  echo "RENDU $n FINI" >> review/s${n}v7_render.log
done
