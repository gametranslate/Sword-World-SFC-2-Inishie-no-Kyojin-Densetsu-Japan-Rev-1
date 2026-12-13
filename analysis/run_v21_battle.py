"""Repeat the known battle fixture with its required dungeon save, exact v21 ROM."""
from pathlib import Path
import subprocess,sys,json
R=Path(__file__).resolve().parents[1]
for script,args in [('analysis/run_v19_boot.py',['v21b','field']),('analysis/run_v19_nativecombat.py',['v21b'])]:
 p=subprocess.run([sys.executable,'-X','utf8',script,*args],cwd=R,capture_output=True,text=True,encoding='utf8')
 print(p.stdout,flush=True)
 assert p.returncode==0,p.stderr
events=(R/'analysis/v21b_nativecombat/battle.tsv').read_text()
for address in ['8DCC3A','8FC5BD','8FC779','8FC725']:
 assert address in events, 'Battle fixture did not reach '+address
print('Reached native command, attack, damage and dodge.',flush=True)
