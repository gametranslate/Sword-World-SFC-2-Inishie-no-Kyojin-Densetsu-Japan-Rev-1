"""Exact-ROM regression with separate town and Guild private SRAM fixtures."""
from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
town=sys.argv[1];guild=sys.argv[2]
steps=[
 ('run_v17_transactions.py',town,'field sellitems goodspoor sellequipment'),
 ('run_v17_enhance.py',town,'enhance'),
 ('run_v17_shops.py',town,'arms goods instruments'),
 ('run_v17_matrix.py',town,'dagger sword1 sword2 axe spear blunt bow arrows shield armor itemsagain crystalcost'),
 ('run_v17_transactions.py',town,'goodsbuy instrumentfull saveback'),
 ('run_v16.py',guild,'field'),
 ('run_v17_regression.py',guild,'guild menus help options creation'),
]
for script,prefix,selected in steps:
 subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),prefix,*selected.split()],cwd=R,check=True)
