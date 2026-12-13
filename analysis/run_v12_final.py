"""Sequential exact-SHA final QA, with fresh basenames for all probes."""
from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
prefix=sys.argv[1]
for script,args in [
 ('run_v12_candidate.py',[]),
 ('run_v12_purchase.py',[]),
 ('run_v12_branches.py',[]),
 ('run_v12_ui.py',[]),
 ('run_v11_regressions.py',['examinecancel','magic','equipment','save','walk','boot','dice','skillbase','creation_skills']),
]:
 subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),prefix,*args],cwd=R,check=True)
