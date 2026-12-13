"""Deliver the validated v0.9 ROM/BPS locally after the reviewed ZIP passes."""
from pathlib import Path
import hashlib,json,shutil,sys,zipfile
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from apply_bps import apply
V='v0.9-menus-humanQA'
SHA='389b3650e2e2ade65ba526f7211d0341eac5deec'
OLD='2fc6577190e3549dce0fba6884bf285748c3496e'

def sha(data):return hashlib.sha1(data).hexdigest()
def read(p):return json.loads((R/p).read_text('utf8'))

binary=read('build/binary_validation.json')
runtime=read('reports/runtime_validation.json')
package=read('reports/package_validation.json')
assert binary['version']==V and runtime['release_sha1']==binary['output']['sha1']==SHA
assert package['status']=='PASS' and package['output']==binary['output'] and package['patch']==binary['patch']
assert read('reports/menus_v09_assertions.json')['equipment_scroll_feedback_bevel_restored']
rom=R/'build/SwordWorld2-English.sfc';patch=R/f'build/SwordWorld2-English-{V}.bps'
assert sha(rom.read_bytes())==SHA and sha(patch.read_bytes())==binary['patch']['sha1']
ready=R/'SwordWorld2-English.sfc';ready_patch=R/patch.name
assert sha(ready.read_bytes()) in {OLD,SHA},'Ready ROM changed outside this revision'
protected=read('analysis/v09_baseline/protected_inputs.json')
for name,meta in protected.items():
    if Path(name)==ready:continue
    data=Path(name).read_bytes()
    assert sha(data)==meta['sha1'] and len(data)==meta['size'],name
zpath=R/f'handoff/SwordWorld2-English-{V}.zip'
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    manifest=json.loads(z.read('SHA256SUMS.json'))
    assert set(z.namelist())==set(manifest)|{'SHA256SUMS.json'}
    for name,meta in manifest.items():
        data=z.read(name)
        assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256']
        assert Path(name).suffix.lower() not in {'.sfc','.smc','.srm','.mss','.state'}
    assert z.read('build/'+patch.name)==patch.read_bytes()
    assert json.loads(z.read('reports/runtime_validation.json'))['release_sha1']==SHA
    assert json.loads(z.read('reports/package_validation.json'))['status']=='PASS'
assert zpath.stat().st_size<30*1024*1024
ziphash=hashlib.sha256(zpath.read_bytes()).hexdigest()
assert zpath.with_suffix('.zip.sha256').read_text().split()[0]==ziphash
clean=R/'rom/Sword World SFC 2 - Inishie no Kyojin Densetsu (Japan) (Rev 1).sfc'
replayed=apply(clean.read_bytes(),patch.read_bytes())
assert replayed==rom.read_bytes()
backup=R/'analysis/v09_baseline/SwordWorld2-English-v0.8-delivered.sfc'
if not backup.exists():
    assert sha(ready.read_bytes())==OLD
    shutil.copyfile(ready,backup)
assert sha(backup.read_bytes())==OLD
shutil.copyfile(rom,ready);shutil.copyfile(patch,ready_patch)
assert ready.read_bytes()==rom.read_bytes()==replayed and ready_patch.read_bytes()==patch.read_bytes()
proof=dict(status='PASS',version=V,output=binary['output'],patch=binary['patch'],
    ready_rom=str(ready),ready_patch=str(ready_patch),zip=str(zpath),zip_bytes=zpath.stat().st_size,
    zip_sha256=ziphash,root_rom_equals_build_and_replay=True,manifest_members=len(manifest),
    prior_root_backup=str(backup),runtime_routes=len(runtime['current_runs']),
    runtime_frames=sum(x['metrics']['frames'] for x in runtime['current_runs']),
    stable_walking_frames=5853,protected_clean_live_save_fixture_prior_patch_unchanged=True)
(R/'reports/delivery_validation_v0.9.json').write_text(json.dumps(proof,indent=2),'utf8')
print(json.dumps(proof,indent=2))
