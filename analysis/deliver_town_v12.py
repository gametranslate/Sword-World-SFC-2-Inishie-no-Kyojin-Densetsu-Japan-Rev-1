"""Install the reviewed v0.12 ROM/BPS after the independent ZIP rebuild."""
from pathlib import Path
import hashlib,json,sys,zipfile
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from apply_bps import apply
V='v0.12-town-levelup-humanQA'
SHA='808ad6796e41b1fd011ac094ca996ca0dd77425d'
OLD='6e8889cbd0f1a7fafd501aaf1ec072eb5155adc2'
OLD_ZIP_SHA='6f69006c0f71017675822d007de3f7a6cfe4ee1f983f3544ee0c1bd89074d542'
def sha(b):return hashlib.sha1(b).hexdigest()
def read(p):return json.loads((R/p).read_text('utf8'))

def main():
    b=read('build/binary_validation.json');r=read('reports/runtime_validation.json')
    p=read('reports/package_validation.json');a=read('reports/town_v12_assertions.json')
    perf=read('reports/town_v12_performance.json')
    assert b['version']==V
    assert b['output']['sha1']==r['release_sha1']==a['release_sha1']==perf['release_sha1']==SHA
    assert p['status']==a['status']==perf['status']=='PASS'
    assert p['output']==b['output'] and p['patch']==b['patch']
    assert b['checks']['catalog_block']==0
    assert all(v=='PASS' for k,v in b['checks'].items() if k!='catalog_block')
    assert all(p[k]=='PASS' for k in ['extract_zip_crc','fresh_tool_download','extracted_release_command','rom_identical','bps_identical'])
    assert p['master_unchanged'] and a['protected_inputs_unchanged']
    assert a['movement']['hidden_hud_frames']==651
    assert a['xp_purchase_states']==[[14000,4,16],[17000,4,15],[20000,3,15]]
    assert a['inn_money']==dict(stayyes=2980,stayno=3000,staycancel=3000)
    assert all(g['samples']>0 and g['errors']==0 for g in a['level_cursor_gutter'].values())
    assert all(g['samples']>0 and g['errors']==0 for g in a['confirmation_modals'].values())
    runs=r['current_runs'];assert len(runs)==25
    assert all(x['sha1']==SHA and x['exit_code']==0 and x['metrics']['overflow']==0 and x['observed_screenshots'] for x in runs)
    rom=(R/'build/SwordWorld2-English.sfc').read_bytes()
    patch_name=f'SwordWorld2-English-{V}.bps'
    patch=(R/'build'/patch_name).read_bytes()
    assert sha(rom)==SHA and sha(patch)==b['patch']['sha1']
    ready=R/'SwordWorld2-English.sfc';ready_patch=R/patch_name
    backup=R/'analysis/v12_baseline/SwordWorld2-English-v0.11.sfc'
    assert sha(backup.read_bytes())==OLD and sha(ready.read_bytes()) in {OLD,SHA}
    assert not ready_patch.exists() or ready_patch.read_bytes()==patch
    protected=read('analysis/v12_baseline/protected_inputs.json')
    old_zip=R/'handoff/SwordWorld2-English-v0.11-options-latency-humanQA.zip'
    def unchanged():
        for name,meta in protected.items():
            q=Path(name)
            if q==ready:continue
            data=q.read_bytes();assert len(data)==meta['size'] and sha(data)==meta['sha1'],name
        assert hashlib.sha256(old_zip.read_bytes()).hexdigest()==OLD_ZIP_SHA
    unchanged()
    zpath=R/f'handoff/SwordWorld2-English-{V}.zip'
    assert zpath.stat().st_size<30*1024*1024
    with zipfile.ZipFile(zpath) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('SHA256SUMS.json'))
        assert len(z.namelist())==len(set(z.namelist()))
        assert set(z.namelist())==set(manifest)|{'SHA256SUMS.json'}
        for name,meta in manifest.items():
            q=Path(name);data=z.read(name)
            assert not q.is_absolute() and '..' not in q.parts
            assert q.suffix.lower() not in {'.sfc','.smc','.srm','.mss','.state','.dmp','.dump'}
            assert 'runtime' not in q.parts and '__pycache__' not in q.parts
            assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256']
            assert sha(data) not in {b['clean']['sha1'],SHA,OLD}
            if q.suffix.lower()=='.bin':assert name.startswith('adapter/assets/'),name
        assert [x for x in manifest if x.endswith('.bps')]==['build/'+patch_name]
        assert z.read('build/'+patch_name)==patch
        for rel in ['reports/runtime_validation.json','reports/town_v12_assertions.json','reports/town_v12_performance.json','reports/package_validation.json',f'reports/REPORT_{V}.md','README_VI.md','KNOWN_ISSUES.md','reports/HUMAN_QA.md','docs/REBUILD.md','bugs.tsv','DECISIONS.md','data/master.tsv','audit/field_v12_level_gutter.tsv']:
            assert z.read(rel)==(R/rel).read_bytes(),f'Stale ZIP file: {rel}'
    ziphash=hashlib.sha256(zpath.read_bytes()).hexdigest()
    assert zpath.with_suffix('.zip.sha256').read_text('ascii').split()[0]==ziphash
    clean=(R/'rom/Sword World SFC 2 - Inishie no Kyojin Densetsu (Japan) (Rev 1).sfc').read_bytes()
    assert sha(clean)==b['clean']['sha1']
    replay=apply(clean,patch);assert replay==rom
    for target,data in [(ready_patch,patch),(ready,rom)]:
        pending=target.with_name(target.name+'.v012-pending')
        assert pending.parent.resolve()==R.resolve() and not pending.exists()
        pending.write_bytes(data);assert pending.read_bytes()==data
        pending.replace(target)
    assert ready.read_bytes()==rom==replay and ready_patch.read_bytes()==patch
    unchanged()
    proof=dict(status='PASS',version=V,output=b['output'],patch=b['patch'],ready_rom=str(ready),ready_patch=str(ready_patch),zip=str(zpath),zip_bytes=zpath.stat().st_size,zip_sha256=ziphash,root_rom_equals_build_and_replay=True,manifest_members=len(manifest),prior_root_backup=str(backup),runtime_routes=len(runs),runtime_frames=sum(x['metrics']['frames'] for x in runs),reviewed_screenshots=sum(len(x['observed_screenshots']) for x in runs),protected_inputs_unchanged=True,live_save_preserved_sha1=a['live_save_preserved_sha1'])
    (R/'reports/delivery_validation_v0.12.json').write_text(json.dumps(proof,indent=2),'utf8')
    print(json.dumps(proof,indent=2))
if __name__=='__main__':main()
