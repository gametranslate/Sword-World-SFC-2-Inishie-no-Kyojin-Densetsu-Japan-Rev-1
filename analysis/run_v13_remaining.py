from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
for script,args in [('run_v13_extra.py',[]),('run_v13_populated.py',['party','pmagic','divine','pequip','leveldeep']),('run_v13_follow.py',[]),('run_v09_ui.py',['status','save'])]:
 subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),sys.argv[1],*args],cwd=R,check=True)
