"""One sequential current-build runtime suite; no shared emulator overlap."""
from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
prefix=sys.argv[1]
for script in ['run_v11_options.py','run_v11_regressions.py']:
    subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),prefix],cwd=R,check=True)
