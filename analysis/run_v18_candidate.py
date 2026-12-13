from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1];prefix=sys.argv[1]
steps=[('run_v18.py','field'),('run_v18_history.py','historylogged historylong2'),('run_v18_choices.py','choice0 choice1'),('run_v18_more.py','thief goodsall'),('run_v18_creation.py','boot_s1r1 dice_s1r1 boot_s0r0 dice_s0r0')]
for script,args in steps:subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),prefix,*args.split()],cwd=R,check=True)
