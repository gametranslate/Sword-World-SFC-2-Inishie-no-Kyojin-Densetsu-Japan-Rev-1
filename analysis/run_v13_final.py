from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
for script,args in [('run_v13.py',['field','menu','innwalk','exit']),('run_v13_recruit.py',[]),('run_v13_remaining.py',[]),('run_v13_stress.py',[])]:
 subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),sys.argv[1],*args],cwd=R,check=True)
