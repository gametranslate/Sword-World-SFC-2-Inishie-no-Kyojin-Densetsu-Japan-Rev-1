"""Install the rebuilt v20 candidate without touching live SRAM or clean ROM."""
from pathlib import Path
import sys,json,hashlib,shutil,zipfile,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'))
from apply_bps import apply
from release import VERSION
assert VERSION=='v0.20-translation-audit-humanQA'
def read(p):return json.loads((R/p).read_text('utf8'))
def info(p):
 d=p.read_bytes();return dict(bytes=len(d),sha1=hashlib.sha1(d).hexdigest(),sha256=hashlib.sha256(d).hexdigest(),crc32=f'{zlib.crc32(d):08X}')
v=read('build/binary_validation.json');p=read('reports/package_validation.json');runtime=read('reports/runtime_validation.json');cfg=read('data/project.json');baseline=read('analysis/v20_baseline/protected.json')
assert p['status']=='PASS' and p['output']==v['output'] and p['patch']==v['patch']
assert runtime['release_sha1']==v['output']['sha1']
clean=R/cfg['clean_rom'];built=R/cfg['build_rom'];patch=R/f'build/SwordWorld2-English-{VERSION}.bps';archive=R/f'handoff/SwordWorld2-English-{VERSION}.zip'
for path,key in [(clean,'clean'),(built,'output'),(patch,'patch')]:assert info(path)['sha1']==v[key]['sha1']
assert apply(clean.read_bytes(),patch.read_bytes())==built.read_bytes()
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,meta in json.loads(z.read('SHA256SUMS.json')).items():
  d=z.read(name);assert len(d)==meta['bytes'] and hashlib.sha256(d).hexdigest()==meta['sha256']
 assert z.read(patch.relative_to(R).as_posix())==patch.read_bytes()
 assert z.read('data/master.tsv')==(R/'data/master.tsv').read_bytes()
root=R/'SwordWorld2-English.sfc';old=info(root);save=Path(baseline['live_save']['path']);before=info(save)
assert old['sha256'] in {baseline['SwordWorld2-English.sfc']['sha256'],info(built)['sha256']}
assert info(R/'analysis/v20_baseline/SwordWorld2-English.sfc')['sha256']==baseline['SwordWorld2-English.sfc']['sha256']
assert info(clean)['sha256']==baseline['clean']['sha256']
pending=R/'SwordWorld2-English.pending.sfc';shutil.copyfile(built,pending);assert pending.read_bytes()==built.read_bytes();pending.replace(root)
rootpatch=R/patch.name;shutil.copyfile(patch,rootpatch)
after=info(save);assert before==after
assert root.read_bytes()==built.read_bytes()==apply(clean.read_bytes(),rootpatch.read_bytes())
proof=dict(status='PASS',version=VERSION,previous_root=old,root=info(root),build=info(built),patch=info(rootpatch),archive=info(archive),root_build_bps_replay_identical=True,clean=info(clean),live_save_before=before,live_save_after=after,live_save_unchanged=True,live_save_matches_session_baseline=before['sha1']==baseline['live_save']['sha1'])
(R/'reports/delivery_validation_v0.20.json').write_text(json.dumps(proof,indent=2),'utf8')
s=runtime['summary']
(R/'CHECKPOINT_ACTIVE.md').write_text(f'''# Trạng thái phát hành — v0.20

Đã hoàn tất audit bốn lượt theo reports/AUDIT_v20.md, sửa101 dòng, build/kiểm/đóng gói/cài root. Không còn bước bàn giao v20 đang chờ.

- ROM: SwordWorld2-English.sfc; SHA-1 {v['output']['sha1']}; CRC32 {v['output']['crc32']}.
- BPS: {rootpatch.name}; SHA-1 {v['patch']['sha1']}.
- ZIP: handoff/{archive.name}; SHA256 {proof['archive']['sha256']}.
- Audit: hai lượt đọc toàn bộ (45+29chunks), hai lượt quét corpus và đối chiếu candidate. 101 sửa qua TSV guard, toàn bộ effective voice/control/pixel kiểm; 0 active Japanese trong catalog. 17 JP hit excluded, logo/bản quyền giữ nguyên.
- Catalog5881: done5471 keep410 todo/flag0. Lean5 note?,6 note chứa dấu?; WARN186glossary/131number/6inconsistent. Source placeholder còn, không bịa thay thế.
- {s['routes']} tuyến/{s['frames']}frame/{s['reviewed_images']}ảnh đã xem trên SHA v20,overflow0; readback5881/0lệch/thiếu,roundtrip5864/0byte,11static scripts,replayPython+Flips,wrongROMreject,deterministic ROM/BPS,extractedZIPrebuild.
- UI v19 giữ: FE nguyên cỡ,targetHUD,combatHUD luôn hiện,wipe toàn UI. Native combat fixture HP24→17; History33commit/30slot; save/reload64KiB. Bốn câu hiệu dụng M01E_029 render qua History, không gọi đó là native story/selector runtime.
- Prayer/funds native CPU fixture hiển thị tên/câu đúng. Live save trước/sau cài không đổi; khớp baseline phiên: {proof['live_save_matches_session_baseline']}.
- NOT_RUN: fullplaythrough,allstorybranches,ending/credits,emulator khác/hardware; Human female Background chưa tái hiện; ALIGN-001/SOURCE-003. Xem REPORT và KNOWN_ISSUES.
- Build bằng tools/release.py. Probe prefix/state đúng SHA,SRAM riêng. Không chạy historicalfinalizers/prepare_v18_sources/implement_v16. Fixes/recovery đã áp, không apply lại trên master mới.
''','utf8')
print(json.dumps(proof,indent=2))
