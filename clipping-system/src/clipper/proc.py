import subprocess
from collections.abc import Sequence
from pathlib import Path


class ToolError(Exception):
    pass


def run(command: Sequence[object], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run([str(part) for part in command], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kwargs)


def run_checked(command: Sequence[object], **kwargs) -> subprocess.CompletedProcess:
    result = run(command, **kwargs)
    if result.returncode != 0:
        tool = Path(str(command[0])).name
        raise ToolError(f"{tool} a échoué (code {result.returncode}) : {result.stderr.strip()[-500:]}")
    return result
