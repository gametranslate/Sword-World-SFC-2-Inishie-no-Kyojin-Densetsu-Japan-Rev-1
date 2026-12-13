"""Publish the verified v0.8 files locally; preserve the delivered v0.7 backup."""
from pathlib import Path
import hashlib,json,shutil,sys,zipfile
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from apply_bps import apply
V='v0.8-hud-humanQA'
SHA='2fc6577190e3549dce0fba6884bf285748c3496e'
OLD='e734ab4c8771e157f5a641241ba2f1b9ae0b7e8d'
def sha(data):return hashlib.sha1(data).hexdigest()
def read(p):return json.loads((R/p).read_text('utf8'))
binary=read('build/binary_validation.json')
runtime=read('reports/runtime_validation.json')
package=read('reports/package_validation.json')
assert binary['version']==V and runtime['release_sha1']==binary['output']['sha1']==SHA
assert package['status']=='PASS' and package['output']==binary['output'] and package['patch']==binary['patch']
rom=R/'build/SwordWorld2-English.sfc';patch=R/f'build/SwordWorld2-English-{V}.bps'
assert sha(rom.read_bytes())==SHA and sha(patch.read_bytes())==binary['patch']['sha1']
backup=R/'analysis/v08_previous_delivery/SwordWorld2-English.sfc'
assert sha(backup.read_bytes())==OLD
for name,expected in read('analysis/v08_data_safety.json').items():
    p=Path(name) if Path(name).is_absolute() else R/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,('Protected input changed',name)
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
ready=R/'SwordWorld2-English.sfc';ready_patch=R/patch.name
assert sha(ready.read_bytes()) in {OLD,SHA},'Ready ROM changed outside this revision'
shutil.copyfile(rom,ready);shutil.copyfile(patch,ready_patch)
assert ready.read_bytes()==rom.read_bytes()==replayed and ready_patch.read_bytes()==patch.read_bytes()
proof=dict(status='PASS',version=V,output=binary['output'],patch=binary['patch'],
    ready_rom=str(ready),ready_patch=str(ready_patch),zip=str(zpath),zip_bytes=zpath.stat().st_size,
    zip_sha256=ziphash,root_rom_equals_build_and_replay=True,manifest_members=len(manifest),
    prior_root_backup=str(backup),runtime_routes=len(runtime['current_runs']),
    runtime_frames=sum(x['metrics']['frames'] for x in runtime['current_runs']),
    stable_walking_frames=5853,protected_inputs_unchanged=True)
(R/'reports/delivery_validation_v0.8.json').write_text(json.dumps(proof,indent=2),'utf8')
checkpoint=f'''# CHECKPOINT — v0.8 delivered for human QA

FIELD-006/007 completed: one-member field HUD reduced from 80x64 to 72x48 pixels with full FE; walking no longer drives hide/reveal sweeps. Explicit modal hiding remains; HUD is revealed after its VRAM upload. Native record-screen HDMA is unchanged.

- Ready ROM: `SwordWorld2-English.sfc`; CRC `DC3979AC`; SHA-1 `{SHA}`.
- BPS: `{patch.name}`; SHA-1 `{binary['patch']['sha1']}`.
- ROM-free ZIP: `handoff/{zpath.name}`; {zpath.stat().st_size:,} bytes; SHA-256 `{ziphash}`.
- Previous v0.7 delivery and source: `analysis/v08_previous_delivery/`.
- Binary gates, 18 exact-build runtime routes / {proof['runtime_frames']:,} frames, extracted-ZIP rebuild with fresh tools, manifest and root/build/BPS-replay comparison passed. Three movement routes compare 5,853 consecutive opaque HUD regions, with zero changed frames. Normal six-member walking retains legitimate stats; 44/44 stress is a separate clipping fixture.
- NPC evidence is `v08_c6_npcreturn7`: actual Lauda dialogue, inn menu, goodbye and return to field. Earlier NPC attempts are excluded. `stressreturn/01100.png` has the correct dark-brown map backdrop (24,16,8), not RGB black; its former narrow slice is absent. Reviewed manifest: `analysis/v08_reviewed_images.json`.
- Finalizer: `tools/finalize_hud_v08.py`; assertion proof: `reports/hud_v08_assertions.json`; delivery proof: `reports/delivery_validation_v0.8.json`.
- Readback 5,873 / 0 mismatches / 0 missing; 0 BLOCK. Catalog 100%, todo/flag 0, six notes ?, WARN glossary 186 / number 131. Clean ROM, live save and master hashes unchanged.

Next step: human QA. No unfinished implementation or emulator process remains. Keep the stable ROM basename and use regular SRAM saves, not older-build savestates. Every future revision must include ready ROM, BPS and ROM-free human-QA ZIP.

Limits: no full playthrough, shop transactions/battle/ending/credits, all branches, HP/MP above 99 or other emulators/hardware; deeper Status/Equipment text still includes compact font. Historical creation/Copy/Erase/save-write checks were not all repeated on v0.8. ALIGN-001/SOURCE-003 remain open. See KNOWN_ISSUES.md and reports/REPORT_v0.8-hud-humanQA.md.

Follow AGENTS.md; preserve FE white/black shadow without gray edging, proportional Hello=19px, native borders, clean ROM and live save. Master changes use named audits. Probes run sequentially with fresh basenames and exact-SHA checkpoints. Never run old finalizers on a new ROM.
'''
(R/'CHECKPOINT_v0.8_HUD_2026-11-10.md').write_text(checkpoint,'utf8')
print(json.dumps(proof,indent=2))
