cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
python -X utf8 tools/style_rl.py s03_s2 base > review/s03s2_base.log 2>&1
echo "BASE FINI" >> review/file_s03s2.log
PYTHONPATH="" /d/clippingsystem/clipping-system/.venv/Scripts/python.exe tools/matte_rl.py s03s2 > review/s03s2_matte.log 2>&1
echo "MATTE FINI" >> review/file_s03s2.log
