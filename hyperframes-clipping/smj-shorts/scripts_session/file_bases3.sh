cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
for n in 06 07 08 09; do
  python -X utf8 tools/style_rl.py s${n}_v7 base > review/s${n}v7_base.log 2>&1
  if [ "$n" = "08" ]; then
    PYTHONPATH="" /d/clippingsystem/clipping-system/.venv/Scripts/python.exe tools/matte_rl.py s08v7 > review/s08v7_matte.log 2>&1
  fi
  echo "base $n fini" >> review/file_bases3.log
done
echo "TOUT FINI" >> review/file_bases3.log
