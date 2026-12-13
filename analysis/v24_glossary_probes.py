"""Mesen fixtures for the v0.24 glossary terminology."""
from pathlib import Path
import sys,re
root=Path.cwd()
sys.path[:0]=[str(root/'tools'),str(root/'adapter')]
import lean,layout
from codec import encode
exec((root/'analysis/run_v09_ui.py').read_text().split("user='analysis/")[0].replace("R=Path(__file__).resolve().parents[1]", "R=Path.cwd()"))
run('field',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),'analysis/creation_v03_user_report/user-save.srm')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
data={r['id']:r['text'] for r in lean.read_tsv(root/'build/readback.tsv')}
template=text('analysis/v21a_M006_010_v1_controller.lua')
for label,ids in [('places',['U00A05B','U00A064','U00A06D']),('temples',['U00A306','U00A320','G0198EA']),('lake',['M128_006']),('prisis',['M078_0D5']),('faith',['M169_002'])]:
 phrase='[n]'.join(data[i] for i in ids)
 if not phrase.endswith('[wait]'):phrase+='[wait]'
 payload=(bytes.fromhex('8000')+encode(phrase)).hex()
 lua=re.sub("local hex='[0-9a-f]+'","local hex='"+payload+"'",template)
 run(label,1250,dict(load_state=state,input=[[100,109,1,'x'],[300,309,1,'a']]),lua)
