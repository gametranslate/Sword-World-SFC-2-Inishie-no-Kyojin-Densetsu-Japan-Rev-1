from pathlib import Path
import hashlib,json,shutil,sys,zipfile
R=Path(__file__).resolve().parents[1]
out=R/'analysis/v09_baseline';out.mkdir(exist_ok=False)
paths=[R/'SwordWorld2-English.sfc',R/'SwordWorld2-English-v0.8-hud-humanQA.bps',next((R/'rom').glob('*.sfc')),(Path.home()/'Documents/MesenCE/Saves/SwordWorld2-English.srm'),R/'analysis/creation_v03_user_report/user-save.srm']
manifest={str(p):{'sha1':hashlib.sha1(p.read_bytes()).hexdigest(),'size':p.stat().st_size} for p in paths}
assert manifest[str(paths[0])]['sha1']=='2fc6577190e3549dce0fba6884bf285748c3496e'
assert manifest[str(paths[2])]['sha1']=='a90412a32828fdf02968bf7b1f2efd57453ef031'
(out/'protected_inputs.json').write_text(json.dumps(manifest,indent=2),'utf8')
for p in paths:shutil.copy2(p,out/p.name if p!=paths[-1] else out/'fixture.srm')
with zipfile.ZipFile(out/'source_v08.zip','w',zipfile.ZIP_DEFLATED) as z:
    for folder in ['adapter','data','docs','tools','tests','audit','reports']:
        for p in (R/folder).rglob('*'):
            if p.is_file() and not any(x in p.parts for x in ['__pycache__','runtime']) and p.suffix.lower() not in ['.sfc','.srm','.mss','.bps']:
                z.write(p,p.relative_to(R))
    for p in R.glob('*.md'):z.write(p,p.name)
    z.write(R/'bugs.tsv','bugs.tsv')
screens = [f'{i:02d}' for i in range(1, 11)]
screensdir=R/'analysis/field_v09_user_report';screensdir.mkdir(exist_ok=True)
for i,s in enumerate(screens,1):shutil.copy2((R/'local-fixtures/v09')/f'{s}.png',screensdir/f'{i:02d}.png')
sys.path.insert(0,str(R/'tools'));from dis65816 import Dis
d=Dis(paths[2].read_bytes())
for name,a,n in [('status',0x82BEE0,1350),('equipment',0x83DF50,450),('cursor',0x82C6B0,160),('clear',0x82E9FB,70),('number',0x8281A1,180),('windows',0x808D28,120)]:
    (out/f'{name}.asm').write_text(d.run(a,n,m8=False,x8=False),'utf8')
print('Protected inputs captured; source archive and ten report screenshots saved.')
