"""Preserve current delivery and live SRAM before the v18 repair cycle."""
from pathlib import Path
import json, hashlib, shutil, zlib
R=Path(__file__).resolve().parents[1]
B=R/'analysis/v18_baseline'
B.mkdir(exist_ok=True)
def info(p):
 d=p.read_bytes();return dict(source=str(p),bytes=len(d),sha1=hashlib.sha1(d).hexdigest(),sha256=hashlib.sha256(d).hexdigest(),crc32=f'{zlib.crc32(d):08X}')
cfg=json.loads((R/'data/project.json').read_text('utf8'))
clean=info(R/cfg['clean_rom']);assert clean['sha1']==cfg['clean_rom_sha1']
paths={'release.sfc':R/'SwordWorld2-English.sfc','build.sfc':R/cfg['build_rom'],'live.srm':(Path.home()/'Documents/MesenCE/Saves/SwordWorld2-English.srm'),'release.bps':R/'SwordWorld2-English-v0.17-shop-menu-humanQA.bps'}
assert not (B/'protected.json').exists(),'Baseline already exists; do not overwrite'
protected={'clean':clean}
for name,p in paths.items():
 protected[name]=info(p);shutil.copyfile(p,B/name);assert (B/name).read_bytes()==p.read_bytes()
for p in ['reports/runtime_validation.json','reports/package_validation.json','build/binary_validation.json','CHECKPOINT_ACTIVE.md']:
 shutil.copyfile(R/p,B/Path(p).name)
(B/'protected.json').write_text(json.dumps(protected,indent=2),'utf8')
print(json.dumps(protected,indent=2))
