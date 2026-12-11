cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
python -X utf8 tools/style_rl.py s08_s2 base > review/s08s2_base.log 2>&1
PYTHONPATH="" /d/clippingsystem/clipping-system/.venv/Scripts/python.exe tools/matte_rl.py s08s2 > review/s08s2_matte.log 2>&1
echo "TOUT FINI" >> review/file_s08s2.log
