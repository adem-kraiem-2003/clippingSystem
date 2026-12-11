cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
for n in 06 07 09; do
  python -X utf8 tools/style_rl.py s${n}_v7 base > review/s${n}v7_base.log 2>&1
  echo "base $n fini" >> review/file_bases2.log
done
echo "TOUT FINI" >> review/file_bases2.log
