"""Sequential final-ROM checks after the signed-field stack fix."""
from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
routes='inventory onehand shield armor accessory accessory2 accessory3 overview2 partybase actors saveyes reload saveno formation history discard syshelp boot dice skillbase skills'.split()
for script,args in [
    ('run_v09_extra.py',['v09_c13_extra',*routes]),
    ('run_v09_ui.py',['v09_c13_ui']),
    ('run_v08_hud.py',['v09_c13_hud'])]:
    subprocess.run([sys.executable,'-X','utf8',str(R/'analysis'/script),*args],cwd=R,check=True)
