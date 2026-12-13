"""Test tracked source with a host compiler. No hardware needed."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault("MPLBACKEND","Agg")
if not __debug__:
    raise SystemExit("Run Python without -O")
zig = shutil.which("zig")
with tempfile.TemporaryDirectory() as tmp:
    target = Path(tmp) / "test.exe"
    compiler = [zig,"c++","-nostdlib++"] if zig else ["g++"]
    subprocess.run(compiler + "-Wall -Wextra -Werror tests/test.cpp -o".split() + [str(target)], check=True)
    subprocess.run([str(target)],check=True)
subprocess.run([sys.executable,"-m","unittest","discover","-v"],check=True)
