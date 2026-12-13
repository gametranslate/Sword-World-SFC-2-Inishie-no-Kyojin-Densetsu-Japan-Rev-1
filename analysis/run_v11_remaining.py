"""Remaining exact-build routes after the field and Battle Mode diagnostic."""
from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
prefix=sys.argv[1]
for args in [('run_v11_options.py','speed','display'),('run_v11_regressions.py',)]:
    subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/args[0]),prefix,*args[1:]],cwd=R,check=True)
