"""Post-change checks for shared staging, save compatibility and affected menus."""
from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1];prefix=sys.argv[1]
plans=[
 ('run_v18_creation.py',''),
 ('run_v17_shops.py','goods instruments'),
 ('run_v17_enhance.py','enhance'),
 ('run_v11_regressions.py','magic equipment status'),
 ('run_v11_options.py','speed display battleoptions'),
 ('run_v16_verify.py','savefixture reloadfixture'),
 ('run_v18_save_compat.py','reload64'),
]
for script,args in plans:
 subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),prefix,*args.split()],cwd=R,check=True)
