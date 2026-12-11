cd /d/clippingsystem/hyperframes-clipping/smj-shorts
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
python -X utf8 tools/style_rl.py s08_v8 base > review/s08v8_base.log 2>&1
PYTHONPATH="" /d/clippingsystem/clipping-system/.venv/Scripts/python.exe tools/matte_rl.py s08v8 > review/s08v8_matte.log 2>&1
echo "BASE 08v8 FINI" >> review/file_bases_v8.log
